-- Event controller + selected neuron bank. The 8x16 matrix remains external.
library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity diana_localisation_inference is
    generic (
        SETTLE_CYCLES : positive := 600;
        HOLD_CYCLES : positive := 5;
        QUEUE_ADDR_BITS : positive range 1 to 12 := 8;
        LEAK_PERIOD_CYCLES : positive := 31200;
        LEAK_PHASE_CYCLES : natural := 0;
        RESULT_DELAY_CYCLES : positive := 3;
        LFSR_BITS : positive range 8 to 16 := 8;
        BASE_SEED : positive range 1 to 65535 := 44257;
        EXTERNAL_READ_TIMING : boolean := false
    );
    port (
        clk, rst : in std_logic;
        auditory_valid : in std_logic_vector(1 downto 0);
        service_enable : in std_logic := '1';
        sense_exc, sense_inh : in std_logic_vector(7 downto 0);
        sense_valid : in std_logic := '1';
        row_address : out unsigned(2 downto 0);
        row_enable : out std_logic;
        row_select : out std_logic_vector(7 downto 0);
        column_valid, dispatch_valid : out std_logic;
        spike, event_done : out std_logic_vector(9 downto 0);
        membranes : out std_logic_vector(59 downto 0);
        lfsr_states : out std_logic_vector(10*LFSR_BITS-1 downto 0);
        leak_tick : out std_logic;
        accepted_events, rejected_events : out std_logic_vector(7 downto 0);
        pending_events, peak_pending : out unsigned(QUEUE_ADDR_BITS downto 0);
        busy, overflow, sense_error : out std_logic;
        read_request : out std_logic := '0';
        read_request_ready : in std_logic := '0';
        read_window_valid : in std_logic := '0';
        read_complete : in std_logic := '0';
        read_fault : in std_logic := '0';
        read_consume : out std_logic := '0'
    );
end entity;

architecture rtl of diana_localisation_inference is
    signal bank_spikes, bank_done : std_logic_vector(9 downto 0);
    signal sources : std_logic_vector(7 downto 0);
    signal valid_columns : std_logic;
begin
    assert EXTERNAL_READ_TIMING or HOLD_CYCLES>=RESULT_DELAY_CYCLES
        report "Hold must cover the neuron result and feedback capture" severity failure;
    -- Logical neuron IDs -> physical source rows. OL/OR do not feed back.
    sources(0)<=bank_spikes(0); sources(1)<=bank_spikes(2);
    sources(2)<=bank_spikes(3); sources(3)<=bank_spikes(4);
    sources(4)<=bank_spikes(7); sources(5)<=bank_spikes(6);
    sources(6)<=bank_spikes(5); sources(7)<=bank_spikes(1);
    controller : entity work.diana_inference_controller
        generic map(SETTLE_CYCLES=>SETTLE_CYCLES,HOLD_CYCLES=>HOLD_CYCLES,
                    QUEUE_ADDR_BITS=>QUEUE_ADDR_BITS,EXTERNAL_READ_TIMING=>EXTERNAL_READ_TIMING)
        port map(clk=>clk,rst=>rst,source_events=>sources,service_enable=>service_enable,
            sense_valid=>sense_valid,row_address=>row_address,row_enable=>row_enable,
            row_select=>row_select,column_valid=>valid_columns,dispatch_valid=>dispatch_valid,
            accepted_events=>accepted_events,rejected_events=>rejected_events,
            pending_events=>pending_events,peak_pending=>peak_pending,
            busy=>busy,overflow=>overflow,sense_error=>sense_error,
            read_request=>read_request,read_request_ready=>read_request_ready,
            read_window_valid=>read_window_valid,read_complete=>read_complete,
            read_fault=>read_fault,read_consume=>read_consume);
    bank : entity work.diana_localisation_bank
        generic map(LEAK_PERIOD_CYCLES=>LEAK_PERIOD_CYCLES,LEAK_PHASE_CYCLES=>LEAK_PHASE_CYCLES,
            -- Reserve one result-latency cycle for the receiving registers.
            -- Capture and public spike flags therefore occur on the same edge,
            -- exactly RESULT_DELAY_CYCLES after neuronal event integration.
            RESULT_DELAY_CYCLES=>RESULT_DELAY_CYCLES-1,LFSR_BITS=>LFSR_BITS,BASE_SEED=>BASE_SEED)
        port map(clk=>clk,rst=>rst,auditory_valid=>auditory_valid,column_valid=>valid_columns,
            column_exc=>sense_exc,column_inh=>sense_inh,spike=>bank_spikes,event_done=>bank_done,
            membranes=>membranes,lfsr_states=>lfsr_states,leak_tick=>leak_tick);
    column_valid<=valid_columns;
    process(clk)
    begin
        if rising_edge(clk) then
            if rst='1' then spike<=(others=>'0'); event_done<=(others=>'0');
            else spike<=bank_spikes; event_done<=bank_done; end if;
        end if;
    end process;
end architecture;
