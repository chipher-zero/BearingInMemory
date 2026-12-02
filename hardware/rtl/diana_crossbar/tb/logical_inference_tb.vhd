-- Functional demonstrator only: delayed binary matrix fixture, no electrical plant.
-- Production RTL remains unchanged and continues to expose the external array.
library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;
use std.textio.all;
use std.env.all;
use work.test_matrix_pkg.all;
entity logical_inference_tb is
    generic(STIMULUS_FILE : string := "stimulus.txt";
            TRACE_FILE : string := "network.csv";
            FINAL_CYCLE : natural := 600000;
            PHASE_CYCLES : natural := 0;
            BASE_SEED : positive := 44257);
end entity;
architecture test of logical_inference_tb is
    signal clk : std_logic := '0';
    signal rst : std_logic := '1';
    signal auditory : std_logic_vector(1 downto 0) := "00";
    signal exc,inh,rows,accepted,rejected : std_logic_vector(7 downto 0);
    signal columns : std_logic_vector(15 downto 0);
    signal row : unsigned(2 downto 0);
    signal bias,valid,dispatch,tick,busy,overflow,sense_error,fault,read_done : std_logic;
    signal spikes,done : std_logic_vector(9 downto 0);
    signal membranes : std_logic_vector(59 downto 0);
    signal lfsrs : std_logic_vector(79 downto 0);
    signal pending,peak : unsigned(8 downto 0);
    function bit(b : std_logic) return integer is
    begin if b='1' then return 1; else return 0; end if;end function;
begin
    clk<=not clk after 10 ns;
    -- A nominal 1 us decision delay is a test assumption, qualified separately
    -- by SPICE. This fixture does not establish voltage margins or energy.
    exc<=MATRIX_EXC(to_integer(row)) after 1 us when bias='1' and rows/=x"00"
         else x"00" after 1 us;
    inh<=MATRIX_INH(to_integer(row)) after 1 us when bias='1' and rows/=x"00"
         else x"00" after 1 us;
    dut : entity work.diana_crossbar_inference
        generic map(LEAK_PHASE_CYCLES=>PHASE_CYCLES,BASE_SEED=>BASE_SEED)
        port map(clk=>clk,rst=>rst,auditory_valid=>auditory,
            sense_exc=>exc,sense_inh=>inh,bias_read_enable=>bias,forward_select=>open,
            array_row_select=>rows,array_column_enable=>columns,
            column_valid=>valid,dispatch_valid=>dispatch,read_window_valid=>open,
            read_done=>read_done,active_row=>row,spike=>spikes,event_done=>done,
            membranes=>membranes,lfsr_states=>lfsrs,leak_tick=>tick,
            accepted_events=>accepted,rejected_events=>rejected,pending_events=>pending,
            peak_pending=>peak,busy=>busy,overflow=>overflow,sense_error=>sense_error,read_fault=>fault);
    process
        file stimulus : text open read_mode is STIMULUS_FILE;
        file trace : text open write_mode is TRACE_FILE;
        variable ln,stim : line;
        variable next_stim : integer := integer'high;
        variable stim_mask : integer := 0;
        variable sample,leak,pre_rows,pre_e,pre_i : integer;
        variable old_rows,old_columns,old_bias : integer := -1;
        procedure put(value : integer) is
        begin write(ln,string'(","));write(ln,value);end procedure;
        procedure read_stim is
        begin
            if endfile(stimulus) then next_stim:=integer'high;
            else readline(stimulus,stim);read(stim,next_stim);read(stim,stim_mask);end if;
        end procedure;
    begin
        write(ln,string'("cycle,auditory,valid,row,pre_rows,rows,columns,bias,dispatch,read_done,spikes,event_done,accepted,pending,peak,busy,leak,exc,inh"));
        for j in 0 to 9 loop write(ln,string'(",mem"));write(ln,j);end loop;
        for j in 0 to 9 loop write(ln,string'(",lfsr"));write(ln,j);end loop;
        writeline(trace,ln);
        wait until rising_edge(clk);read_stim;
        for cycle in 0 to FINAL_CYCLE loop
            wait until falling_edge(clk);rst<='0';auditory<="00";
            if next_stim=cycle then auditory<=std_logic_vector(to_unsigned(stim_mask,2));read_stim;end if;
            wait until rising_edge(clk);
            sample:=bit(valid);leak:=bit(tick);pre_rows:=to_integer(unsigned(rows));
            pre_e:=0;pre_i:=0;
            if not is_x(exc) then pre_e:=to_integer(unsigned(exc));end if;
            if not is_x(inh) then pre_i:=to_integer(unsigned(inh));end if;
            assert sample=0 or (not is_x(exc) and not is_x(inh))
                report "Unknown decision at consuming edge" severity failure;
            wait for 1 ns;
            assert overflow='0' and sense_error='0' and fault='0' and rejected=x"00"
                report "Functional network fault" severity failure;
            if auditory/="00" or sample=1 or leak=1 or dispatch='1' or read_done='1'
                or spikes/="0000000000" or done/="0000000000" or cycle=FINAL_CYCLE
                or old_rows/=to_integer(unsigned(rows)) or old_columns/=to_integer(unsigned(columns))
                or old_bias/=bit(bias) then
                write(ln,cycle);put(to_integer(unsigned(auditory)));put(sample);put(to_integer(row));
                put(pre_rows);put(to_integer(unsigned(rows)));put(to_integer(unsigned(columns)));
                put(bit(bias));put(bit(dispatch));put(bit(read_done));
                put(to_integer(unsigned(spikes)));put(to_integer(unsigned(done)));put(to_integer(unsigned(accepted)));
                put(to_integer(pending));put(to_integer(peak));put(bit(busy));put(leak);put(pre_e);put(pre_i);
                for j in 0 to 9 loop put(to_integer(signed(membranes(6*j+5 downto 6*j))));end loop;
                for j in 0 to 9 loop put(to_integer(unsigned(lfsrs(8*j+7 downto 8*j))));end loop;
                writeline(trace,ln);
            end if;
            old_rows:=to_integer(unsigned(rows));old_columns:=to_integer(unsigned(columns));old_bias:=bit(bias);
        end loop;
        assert next_stim=integer'high and pending=0 and busy='0'
            report "Finite auditory packet did not drain" severity failure;
        report "PASS timed logical inference trace; no electrical plant in this test";
        stop;wait;
    end process;
end architecture;
