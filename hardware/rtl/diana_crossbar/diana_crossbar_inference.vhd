-- End-to-end digital READ_ROW path. The physical crossbar, voltage drivers
-- and comparator-to-digital interface remain external to this synthesizable RTL.
library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity diana_crossbar_inference is
    generic (
        ROUTE_SETUP_CYCLES : positive := 200;
        READ_WINDOW_CYCLES : positive := 200;
        READ_SETTLE_CYCLES : positive := 100;
        MIN_HOLD_CYCLES : positive := 5;
        ROW_BREAK_CYCLES : positive := 200;
        BIAS_SETUP_CYCLES : positive := 200;
        RESET_RECOVERY_CYCLES : positive := 200;
        QUEUE_ADDR_BITS : positive range 1 to 12 := 8;
        LEAK_PERIOD_CYCLES : positive := 31200;
        LEAK_PHASE_CYCLES : natural := 0;
        RESULT_DELAY_CYCLES : positive := 3;
        LFSR_BITS : positive range 8 to 16 := 8;
        BASE_SEED : positive range 1 to 65535 := 44257
    );
    port (
        clk, rst : in std_logic;
        auditory_valid : in std_logic_vector(1 downto 0);
        service_enable : in std_logic := '1';
        -- Live E/I levels must meet the receiving clock's setup/hold.
        -- sense_valid is a synchronous interface qualifier, not a detector
        -- which infers analogue settling from binary comparator outputs.
        sense_exc, sense_inh : in std_logic_vector(7 downto 0);
        sense_valid : in std_logic := '1';
        bias_read_enable, forward_select : out std_logic;
        array_row_select : out std_logic_vector(7 downto 0);
        array_column_enable : out std_logic_vector(15 downto 0);
        column_valid, dispatch_valid, read_window_valid, read_done : out std_logic;
        active_row : out unsigned(2 downto 0);
        spike, event_done : out std_logic_vector(9 downto 0);
        membranes : out std_logic_vector(59 downto 0);
        lfsr_states : out std_logic_vector(10*LFSR_BITS-1 downto 0);
        leak_tick : out std_logic;
        accepted_events, rejected_events : out std_logic_vector(7 downto 0);
        pending_events, peak_pending : out unsigned(QUEUE_ADDR_BITS downto 0);
        busy, overflow, sense_error, read_fault : out std_logic
    );
end entity;

architecture rtl of diana_crossbar_inference is
    signal request, ready, window_valid, consumed, completed : std_logic;
    signal executor_busy, executor_fault, inference_busy : std_logic;
    signal row : unsigned(2 downto 0);
begin
    -- Retain the previous pipeline/feedback hold requirement. Electrical
    -- receiver hold is separately enforced by the sequencer's row-selection budget.
    assert MIN_HOLD_CYCLES>=RESULT_DELAY_CYCLES
        report "Receiver hold must cover neuron result and feedback capture" severity failure;
    inference : entity work.diana_localisation_inference
        generic map(EXTERNAL_READ_TIMING=>true,QUEUE_ADDR_BITS=>QUEUE_ADDR_BITS,
            LEAK_PERIOD_CYCLES=>LEAK_PERIOD_CYCLES,LEAK_PHASE_CYCLES=>LEAK_PHASE_CYCLES,
            RESULT_DELAY_CYCLES=>RESULT_DELAY_CYCLES,LFSR_BITS=>LFSR_BITS,BASE_SEED=>BASE_SEED)
        port map(clk=>clk,rst=>rst,auditory_valid=>auditory_valid,
            service_enable=>service_enable,sense_exc=>sense_exc,sense_inh=>sense_inh,
            sense_valid=>sense_valid,row_address=>row,row_enable=>open,row_select=>open,
            column_valid=>column_valid,dispatch_valid=>dispatch_valid,spike=>spike,
            event_done=>event_done,membranes=>membranes,lfsr_states=>lfsr_states,
            leak_tick=>leak_tick,accepted_events=>accepted_events,rejected_events=>rejected_events,
            pending_events=>pending_events,peak_pending=>peak_pending,busy=>inference_busy,
            overflow=>overflow,sense_error=>sense_error,read_request=>request,
            read_request_ready=>ready,read_window_valid=>window_valid,
            read_complete=>completed,read_fault=>executor_fault,read_consume=>consumed);
    reader : entity work.crossbar_read_sequencer
        generic map(ROUTE_SETUP_CYCLES=>ROUTE_SETUP_CYCLES,READ_WINDOW_CYCLES=>READ_WINDOW_CYCLES,
            READ_SETTLE_CYCLES=>READ_SETTLE_CYCLES,MIN_HOLD_CYCLES=>MIN_HOLD_CYCLES,
            ROW_BREAK_CYCLES=>ROW_BREAK_CYCLES,BIAS_SETUP_CYCLES=>BIAS_SETUP_CYCLES,
            RESET_RECOVERY_CYCLES=>RESET_RECOVERY_CYCLES)
        port map(clk=>clk,rst=>rst,request_valid=>request,request_ready=>ready,
            request_row=>row,read_window_valid=>window_valid,
            read_consume=>consumed,operation_done=>completed,busy=>executor_busy,
            fault=>executor_fault,bias_read_enable=>bias_read_enable,
            forward_select=>forward_select,row_select=>array_row_select,
            column_enable=>array_column_enable);
    active_row<=row;
    read_window_valid<=window_valid;
    read_done<=completed;
    read_fault<=executor_fault;
    busy<=inference_busy or executor_busy;
end architecture;
