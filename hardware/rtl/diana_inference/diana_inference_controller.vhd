-- Synchronous event-driven row inference: FIFO capture groups, exact-time
-- round-robin ties, one selected row, one settled-column delivery per read.
library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity diana_inference_controller is
    generic (
        SETTLE_CYCLES   : positive := 600;
        HOLD_CYCLES     : positive := 5;
        QUEUE_ADDR_BITS : positive range 1 to 12 := 8;
        -- False retains the original fixed-cycle software-reference timing.
        EXTERNAL_READ_TIMING : boolean := false
    );
    port (
        clk, rst       : in std_logic;
        -- One event per asserted bit per cycle, in physical row order:
        -- aL,N1,N2,N3,N6,N5,N4,aR. All inputs must be synchronous.
        source_events  : in std_logic_vector(7 downto 0);
        -- Pauses NEW row launches; capture and an active read continue.
        service_enable : in std_logic := '1';
        -- Qualifies the sensed E/I bits at the scheduled sample edge.
        sense_valid    : in std_logic := '1';
        row_address    : out unsigned(2 downto 0);
        row_enable     : out std_logic;
        row_select     : out std_logic_vector(7 downto 0);
        column_valid   : out std_logic;
        -- Registered accounting flags; each high cycle is a separate event.
        dispatch_valid : out std_logic;
        accepted_events, rejected_events : out std_logic_vector(7 downto 0);
        pending_events, peak_pending : out unsigned(QUEUE_ADDR_BITS downto 0);
        busy, overflow, sense_error : out std_logic;
        -- Synchronous read executor handshake, used only in external mode.
        read_request : out std_logic := '0';
        read_request_ready : in std_logic := '0';
        read_window_valid : in std_logic := '0';
        read_complete : in std_logic := '0';
        read_fault : in std_logic := '0';
        read_consume : out std_logic := '0'
    );
end entity;

architecture rtl of diana_inference_controller is
    constant CAPACITY : positive := 2**QUEUE_ADDR_BITS;
    -- One mask per capture clock preserves ties and repeated source events,
    -- with one RAM write per clock and no per-event timestamp registers.
    type group_memory_t is array(0 to CAPACITY-1) of std_logic_vector(7 downto 0);
    signal group_memory : group_memory_t;
    signal head_mask : std_logic_vector(7 downto 0) := (others => '0');
    signal read_ptr, write_ptr : unsigned(QUEUE_ADDR_BITS-1 downto 0) := (others => '0');
    signal tail_groups : natural range 0 to CAPACITY := 0;
    signal queued, peak : natural range 0 to CAPACITY := 0;
    signal round_robin : natural range 0 to 7 := 0;
    type state_t is (IDLE, SETTLING, HOLDING, REQUESTING, WAIT_READ, WAIT_COMPLETE);
    signal state : state_t := IDLE;
    function max_value(a,b : positive) return positive is
    begin
        if a>b then return a; else return b; end if;
    end function;
    signal remaining : natural range 0 to max_value(SETTLE_CYCLES,HOLD_CYCLES) := 0;
    signal active_row : unsigned(2 downto 0) := (others => '0');
    signal overflow_reg, sense_error_reg : std_logic := '0';
    function count_bits(mask : std_logic_vector(7 downto 0)) return natural is
        variable result : natural range 0 to 8 := 0;
    begin
        for i in 0 to 7 loop
            if mask(i)='1' then result:=result+1; end if;
        end loop;
        return result;
    end function;
    function choose_mask(mask : std_logic_vector(7 downto 0); start : natural)
        return std_logic_vector is
        variable eligible, winner : std_logic_vector(7 downto 0) := (others=>'0');
        variable found : boolean := false;
    begin
        -- Search at/above the round-robin pointer, wrapping only if empty.
        -- Fixed-index priority logic avoids eight variable-index mask reads
        -- and the subsequent encoded-index bit-clear multiplexer cascade.
        for row in 0 to 7 loop
            if row>=start then eligible(row):=mask(row); end if;
        end loop;
        if eligible=x"00" then eligible:=mask; end if;
        for row in 0 to 7 loop
            if eligible(row)='1' and not found then winner(row):='1'; end if;
            found:=found or eligible(row)='1';
        end loop;
        return winner;
    end function;
begin
    row_address <= active_row;
    row_enable <= '1' when rst='0' and state/=IDLE else '0';
    row_select <= std_logic_vector(shift_left(to_unsigned(1,8),to_integer(active_row)))
                  when rst='0' and state/=IDLE else (others=>'0');
    -- Combinational enable is stable BEFORE the consuming edge; no extra
    -- register between the array and neuron acceptance is hidden here.
    column_valid <= '1' when rst='0' and sense_valid='1' and
        ((state=SETTLING and remaining=1) or
         (state=WAIT_READ and read_window_valid='1' and read_fault='0')) else '0';
    read_request <= '1' when rst='0' and state=REQUESTING and read_fault='0' else '0';
    -- Acknowledge the window even if sense_valid is bad: suppress delivery,
    -- flag the run, and let the executor finish row deselection safely.
    read_consume <= '1' when rst='0' and state=WAIT_READ and
                            read_window_valid='1' and read_fault='0' else '0';
    busy <= '1' when state/=IDLE or queued/=0 else '0';
    pending_events <= to_unsigned(queued,QUEUE_ADDR_BITS+1);
    peak_pending <= to_unsigned(peak,QUEUE_ADDR_BITS+1);
    overflow <= overflow_reg;
    sense_error <= sense_error_reg;

    process(clk)
        variable head : std_logic_vector(7 downto 0);
        variable rd, wr : unsigned(QUEUE_ADDR_BITS-1 downto 0);
        variable groups, events, incoming : natural range 0 to CAPACITY+8;
        variable failed, can_launch : boolean;
        variable selected : natural range 0 to 7;
        variable winner : std_logic_vector(7 downto 0);
        variable selected_bits : unsigned(2 downto 0);
    begin
        if rising_edge(clk) then
            if rst='1' then
                state<=IDLE; remaining<=0; active_row<=(others=>'0');
                head_mask<=(others=>'0'); read_ptr<=(others=>'0'); write_ptr<=(others=>'0');
                tail_groups<=0; queued<=0; peak<=0; round_robin<=0;
                overflow_reg<='0'; sense_error_reg<='0'; dispatch_valid<='0';
                accepted_events<=(others=>'0'); rejected_events<=(others=>'0');
            else
                head:=head_mask; rd:=read_ptr; wr:=write_ptr;
                groups:=tail_groups; events:=queued;
                failed:=overflow_reg='1' or sense_error_reg='1';
                if EXTERNAL_READ_TIMING and read_fault='1' then
                    sense_error_reg<='1'; failed:=true;
                end if;
                accepted_events<=(others=>'0'); rejected_events<=(others=>'0');
                dispatch_valid<='0';
                -- Capture precedes release/selection, as in the event model.
                -- A full queue receives no speculative credit for a same-edge pop.
                incoming:=count_bits(source_events);
                if incoming/=0 then
                    if failed then
                        rejected_events<=source_events;
                    elsif events+incoming>CAPACITY then
                        rejected_events<=source_events;
                        overflow_reg<='1'; failed:=true;
                    else
                        accepted_events<=source_events;
                        events:=events+incoming;
                        if events>peak then peak<=events; end if;
                        if head=x"00" then
                            head:=source_events;
                        else
                            group_memory(to_integer(wr))<=source_events;
                            wr:=wr+1; groups:=groups+1;
                        end if;
                    end if;
                end if;

                can_launch:=state=IDLE;
                case state is
                    when IDLE => null;
                    when SETTLING =>
                        if remaining=1 then
                            state<=HOLDING; remaining<=HOLD_CYCLES;
                            if sense_valid/='1' then
                                sense_error_reg<='1'; failed:=true;
                            end if;
                        else remaining<=remaining-1;
                        end if;
                    when REQUESTING =>
                        if read_fault='1' then
                            state<=IDLE;
                        elsif read_request_ready='1' then
                            state<=WAIT_READ;
                        end if;
                    when WAIT_READ =>
                        if read_fault='1' then
                            state<=WAIT_COMPLETE;
                        elsif read_window_valid='1' then
                            state<=WAIT_COMPLETE;
                            if sense_valid/='1' then
                                sense_error_reg<='1'; failed:=true;
                            end if;
                        end if;
                    when WAIT_COMPLETE =>
                        -- Read readiness is NOT completion: hold and deselection
                        -- and row isolation must finish before another row launches.
                        if read_complete='1' then
                            state<=IDLE; can_launch:=true;
                        end if;
                    when HOLDING =>
                        if remaining=1 then
                            state<=IDLE; remaining<=0; can_launch:=true;
                        else remaining<=remaining-1;
                        end if;
                end case;

                if can_launch and service_enable='1' and not failed and head/=x"00" then
                    winner:=choose_mask(head,round_robin);
                    selected_bits(0):=winner(1) or winner(3) or winner(5) or winner(7);
                    selected_bits(1):=winner(2) or winner(3) or winner(6) or winner(7);
                    selected_bits(2):=winner(4) or winner(5) or winner(6) or winner(7);
                    selected:=to_integer(selected_bits);
                    active_row<=selected_bits;
                    round_robin<=(selected+1) mod 8;
                    head:=head and not winner; events:=events-1;
                    if head=x"00" and groups/=0 then
                        -- Forward a just-written group instead of reading old
                        -- RAM contents when the tail FIFO was previously empty.
                        if tail_groups=0 then head:=source_events;
                        else head:=group_memory(to_integer(rd)); end if;
                        rd:=rd+1; groups:=groups-1;
                    end if;
                    if EXTERNAL_READ_TIMING then
                        state<=REQUESTING; remaining<=0;
                    else
                        state<=SETTLING; remaining<=SETTLE_CYCLES;
                    end if;
                    dispatch_valid<='1';
                end if;
                head_mask<=head; read_ptr<=rd; write_ptr<=wr;
                tail_groups<=groups; queued<=events;
            end if;
        end if;
    end process;
end architecture;
