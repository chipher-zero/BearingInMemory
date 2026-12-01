-- Scalar/packed ports for HDL Verifier. The production inference top is
-- instantiated unchanged; no matrix emulator or synaptic data is stored here.
library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;
entity diana_simscape_cosim is
    port (
        clk, rst, auditory_left, auditory_right : in std_logic;
        sense_exc, sense_inh : in std_logic_vector(7 downto 0);
        bias_read, column_valid, read_done : out std_logic;
        rows : out std_logic_vector(7 downto 0);
        columns : out std_logic_vector(15 downto 0);
        row_address : out std_logic_vector(2 downto 0);
        spikes, event_done : out std_logic_vector(9 downto 0);
        accepted, rejected : out std_logic_vector(7 downto 0);
        pending, peak : out std_logic_vector(8 downto 0);
        busy, overflow, sense_error, read_fault : out std_logic;
        membrane_ol, membrane_or : out std_logic_vector(5 downto 0)
    );
end entity;
architecture rtl of diana_simscape_cosim is
    signal auditory : std_logic_vector(1 downto 0);
    signal row : unsigned(2 downto 0);
    signal queued, peak_queued : unsigned(8 downto 0);
    signal membranes : std_logic_vector(59 downto 0);
begin
    auditory(0)<=auditory_left; auditory(1)<=auditory_right;
    dut : entity work.diana_crossbar_inference
        port map(clk=>clk,rst=>rst,auditory_valid=>auditory,
            sense_exc=>sense_exc,sense_inh=>sense_inh,sense_valid=>'1',
            bias_read_enable=>bias_read,forward_select=>open,array_row_select=>rows,
            array_column_enable=>columns,column_valid=>column_valid,
            dispatch_valid=>open,read_window_valid=>open,read_done=>read_done,
            active_row=>row,spike=>spikes,event_done=>event_done,membranes=>membranes,
            lfsr_states=>open,leak_tick=>open,accepted_events=>accepted,
            rejected_events=>rejected,pending_events=>queued,peak_pending=>peak_queued,
            busy=>busy,overflow=>overflow,sense_error=>sense_error,read_fault=>read_fault);
    row_address<=std_logic_vector(row);
    pending<=std_logic_vector(queued); peak<=std_logic_vector(peak_queued);
    membrane_ol<=membranes(53 downto 48); membrane_or<=membranes(59 downto 54);
end architecture;
