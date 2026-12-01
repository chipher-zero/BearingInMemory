-- READ_ROW only: shared 0.5 V bias stays applied during inference. Existing
-- row muxes and NMOS selectors isolate rows, with an all-rows-off interval.
library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity crossbar_read_sequencer is
    generic (
        -- All defaults assume 100 MHz. Qualify again if clock/drivers change.
        ROUTE_SETUP_CYCLES : positive := 200;
        READ_WINDOW_CYCLES : positive := 200;
        READ_SETTLE_CYCLES : positive := 100;
        MIN_HOLD_CYCLES : positive := 5;
        ROW_BREAK_CYCLES : positive := 200;
        BIAS_SETUP_CYCLES : positive := 200;
        RESET_RECOVERY_CYCLES : positive := 200
    );
    port (
        clk, rst : in std_logic;
        request_valid : in std_logic;
        request_ready : out std_logic;
        request_row : in unsigned(2 downto 0);
        read_window_valid : out std_logic;
        read_consume : in std_logic;
        operation_done, busy, fault : out std_logic;
        -- External driver selects zero or the 0.5 V READ profile. High during
        -- bias setup, idle and all reads/breaks. This is NOT a voltage supply.
        bias_read_enable, forward_select : out std_logic;
        row_select : out std_logic_vector(7 downto 0);
        column_enable : out std_logic_vector(15 downto 0)
    );
end entity;

architecture rtl of crossbar_read_sequencer is
    type state_t is (RESET_RECOVERY, BIAS_SETUP, IDLE, ROUTE_SETUP, READ_WINDOW, ROW_BREAK);
    signal state : state_t := RESET_RECOVERY;
    function max_count(a, b : positive) return positive is
    begin
        if a>b then return a; else return b; end if;
    end function;
    constant MAX_PHASE_CYCLES : positive := max_count(
        max_count(ROUTE_SETUP_CYCLES,READ_WINDOW_CYCLES),
        max_count(ROW_BREAK_CYCLES,max_count(BIAS_SETUP_CYCLES,RESET_RECOVERY_CYCLES)));
    -- Phases are mutually exclusive: reuse one counter instead of five banks.
    signal phase_count : natural range 0 to MAX_PHASE_CYCLES-1 := 0;
    signal rows : std_logic_vector(7 downto 0) := (others=>'0');
    signal columns : std_logic_vector(15 downto 0) := (others=>'0');
    signal consumed, fault_reg, active, window_valid : std_logic := '0';
begin
    assert READ_SETTLE_CYCLES + MIN_HOLD_CYCLES <= READ_WINDOW_CYCLES
        report "Read window must cover settling and receiver hold" severity failure;
    request_ready <= '1' when rst='0' and state=IDLE and fault_reg='0' else '0';
    bias_read_enable <= '1' when rst='0' and state/=RESET_RECOVERY else '0';
    forward_select <= '1';
    row_select <= rows;
    column_enable <= columns;
    busy <= '1' when state/=IDLE else '0';
    fault <= fault_reg;
    -- First consume: ROUTE_SETUP_CYCLES + READ_SETTLE_CYCLES after selection.
    -- Final permitted edge leaves MIN_HOLD_CYCLES before deselecting the row.
    window_valid <= '1' when rst='0' and state=READ_WINDOW and consumed='0'
        and fault_reg='0' and phase_count>=READ_SETTLE_CYCLES-1
        and phase_count<READ_WINDOW_CYCLES-MIN_HOLD_CYCLES else '0';
    read_window_valid <= window_valid;

    process(clk)
    begin
        if rising_edge(clk) then
            operation_done<='0';
            if rst='1' then
                state<=RESET_RECOVERY; phase_count<=0;
                consumed<='0'; fault_reg<='0'; active<='0';
                -- Retain any routes while reset first removes the shared bias.
            else
                case state is
                    when RESET_RECOVERY =>
                        if phase_count=RESET_RECOVERY_CYCLES-1 then
                            rows<=(others=>'0'); columns<=(others=>'1');
                            state<=BIAS_SETUP; phase_count<=0;
                        else phase_count<=phase_count+1;
                        end if;
                    when BIAS_SETUP =>
                        -- Shared reference/column network starts with all rows off.
                        if phase_count=BIAS_SETUP_CYCLES-1 then state<=IDLE;
                        else phase_count<=phase_count+1;
                        end if;
                    when IDLE =>
                        if request_valid='1' and fault_reg='0' then
                            rows<=std_logic_vector(shift_left(to_unsigned(1,8),to_integer(request_row)));
                            active<='1'; consumed<='0'; phase_count<=0;
                            state<=ROUTE_SETUP;
                        end if;
                    when ROUTE_SETUP =>
                        if phase_count=ROUTE_SETUP_CYCLES-1 then
                            state<=READ_WINDOW; phase_count<=0;
                        else phase_count<=phase_count+1;
                        end if;
                    when READ_WINDOW =>
                        if window_valid='1' and read_consume='1' then consumed<='1'; end if;
                        if phase_count=READ_WINDOW_CYCLES-MIN_HOLD_CYCLES and consumed='0' then
                            fault_reg<='1';
                        end if;
                        if phase_count=READ_WINDOW_CYCLES-1 then
                            -- Break before make: remove ALL row commands, keep
                            -- shared read bias/reference and column routes steady.
                            rows<=(others=>'0'); state<=ROW_BREAK; phase_count<=0;
                        else phase_count<=phase_count+1;
                        end if;
                    when ROW_BREAK =>
                        if phase_count=ROW_BREAK_CYCLES-1 then
                            state<=IDLE; operation_done<=active; active<='0';
                        else phase_count<=phase_count+1;
                        end if;
                end case;
            end if;
        end if;
    end process;
end architecture;
