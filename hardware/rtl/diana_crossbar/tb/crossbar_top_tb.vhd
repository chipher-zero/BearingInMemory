library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;
use std.env.all;
entity crossbar_top_tb is end entity;
architecture test of crossbar_top_tb is
    signal clk : std_logic := '0';
    signal rst : std_logic := '1';
    signal auditory : std_logic_vector(1 downto 0) := "00";
    signal exc, inh, rows, accepted, rejected : std_logic_vector(7 downto 0);
    signal columns : std_logic_vector(15 downto 0);
    signal bias, valid, busy, overflow, sense_error, fault : std_logic;
    signal row : unsigned(2 downto 0);
    signal spikes, done : std_logic_vector(9 downto 0);
    signal membranes : std_logic_vector(59 downto 0);
    signal pending : unsigned(4 downto 0);
begin
    clk<=not clk after 10 ns;
    -- Test-only fixture, no digital matrix in the production wrapper.
    exc<=x"01" when bias='1' and rows=x"01" else x"00";
    inh<=x"01" when bias='1' and rows=x"80" else x"00";
    dut : entity work.diana_crossbar_inference
        generic map(ROUTE_SETUP_CYCLES=>3,READ_WINDOW_CYCLES=>20,READ_SETTLE_CYCLES=>6,
            ROW_BREAK_CYCLES=>4,BIAS_SETUP_CYCLES=>4,RESET_RECOVERY_CYCLES=>4,QUEUE_ADDR_BITS=>4,LEAK_PERIOD_CYCLES=>100000,
            LEAK_PHASE_CYCLES=>99999)
        port map(clk=>clk,rst=>rst,auditory_valid=>auditory,sense_exc=>exc,sense_inh=>inh,
            bias_read_enable=>bias,forward_select=>open,array_row_select=>rows,
            array_column_enable=>columns,column_valid=>valid,dispatch_valid=>open,
            read_window_valid=>open,read_done=>open,active_row=>row,
            spike=>spikes,event_done=>done,membranes=>membranes,lfsr_states=>open,
            leak_tick=>open,accepted_events=>accepted,rejected_events=>rejected,
            pending_events=>pending,peak_pending=>open,busy=>busy,overflow=>overflow,
            sense_error=>sense_error,read_fault=>fault);
    process
        variable samples, left_spikes, right_spikes, output_spikes : natural := 0;
        variable expected_ol : integer := 0;
    begin
        wait until falling_edge(clk);rst<='0';auditory<="01";
        for n in 0 to 150 loop
            wait until rising_edge(clk);
            if valid='1' then
                if samples=0 then
                    assert row=0 report "Left source row wrong" severity failure;
                    expected_ol:=0; -- +2 reaches OL threshold 2 and emits a spike.
                else
                    assert samples=1 and row=7 report "Right source row wrong" severity failure;
                    expected_ol:=-2;
                end if;
                samples:=samples+1;
            end if;
            wait for 1 ns;
            if spikes(0)='1' then left_spikes:=left_spikes+1; end if;
            if spikes(1)='1' then right_spikes:=right_spikes+1; end if;
            if spikes(8)='1' then output_spikes:=output_spikes+1; end if;
            assert to_integer(signed(membranes(53 downto 48)))=expected_ol
                report "Top-level neuron integration wrong" severity failure;
            assert overflow='0' and sense_error='0' and fault='0' and rejected=x"00"
                report "Top-level fault" severity failure;
            wait until falling_edge(clk);
            if n=0 then auditory<="01";
            elsif n=1 or n=2 then auditory<="10";
            else auditory<="00"; end if;
        end loop;
        assert samples=2 and left_spikes=1 and right_spikes=1 and output_spikes=1
            and pending=0 and busy='0'
            report "Top-level source/read/neuron path failed" severity failure;
        report "PASS complete wrapper: auditory -> queued read -> live E/I -> neuron spike";
        stop;wait;
    end process;
end architecture;
