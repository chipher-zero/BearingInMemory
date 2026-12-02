library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;
use std.textio.all;
use std.env.all;
use work.test_matrix_pkg.all;

entity inference_tb is
    generic(STIMULUS_FILE : string := "stimulus.txt";
            EXPECTED_FILE : string := "expected.txt";
            FINAL_CYCLE : natural := 600000;
            PHASE_CYCLES : natural := 0;
            BASE_SEED : positive := 44257;
            EXPECTED_PEAK : natural := 0);
end entity;
architecture test of inference_tb is
    signal clk : std_logic := '0';
    signal rst : std_logic := '1';
    signal auditory : std_logic_vector(1 downto 0) := "00";
    signal exc,inh,selected,accepted,rejected : std_logic_vector(7 downto 0);
    signal row : unsigned(2 downto 0);
    signal enabled,valid,dispatch,tick,busy,overflow,sense_error : std_logic;
    signal spikes,done : std_logic_vector(9 downto 0);
    signal membranes : std_logic_vector(59 downto 0);
    signal lfsrs : std_logic_vector(79 downto 0);
    signal pending,peak : unsigned(8 downto 0);
begin
    clk<=not clk after 10 ns;
    exc<=MATRIX_EXC(to_integer(row)) when enabled='1' else x"00";
    inh<=MATRIX_INH(to_integer(row)) when enabled='1' else x"00";
    dut : entity work.diana_localisation_inference
        generic map(LEAK_PHASE_CYCLES=>PHASE_CYCLES,BASE_SEED=>BASE_SEED)
        port map(clk=>clk,rst=>rst,auditory_valid=>auditory,service_enable=>'1',
            sense_exc=>exc,sense_inh=>inh,sense_valid=>'1',row_address=>row,
            row_enable=>enabled,row_select=>selected,column_valid=>valid,
            dispatch_valid=>dispatch,spike=>spikes,event_done=>done,
            membranes=>membranes,lfsr_states=>lfsrs,leak_tick=>tick,
            accepted_events=>accepted,rejected_events=>rejected,pending_events=>pending,
            peak_pending=>peak,busy=>busy,overflow=>overflow,sense_error=>sense_error);
    process
        file stimulus : text open read_mode is STIMULUS_FILE;
        file expected : text open read_mode is EXPECTED_FILE;
        variable stim_line, expect_line : line;
        variable next_stim, next_expect : integer := integer'high;
        variable stim_mask, edispatch, evalid, espikes, eaccepted, edone, check_state : integer;
        variable x, actual_sample, expected_tick : integer;
        variable seen_samples,seen_dispatches,seen_spikes : natural := 0;
        procedure read_stim is
        begin
            if endfile(stimulus) then next_stim:=integer'high;
            else readline(stimulus,stim_line);read(stim_line,next_stim);read(stim_line,stim_mask);end if;
        end procedure;
        procedure read_expected is
        begin
            if endfile(expected) then next_expect:=integer'high;
            else readline(expected,expect_line);read(expect_line,next_expect);end if;
        end procedure;
    begin
        wait until rising_edge(clk); -- Reset all state before reference t=0.
        read_stim;read_expected;
        for cycle in 0 to FINAL_CYCLE loop
            wait until falling_edge(clk);
            rst<='0';auditory<="00";
            if next_stim=cycle then
                auditory<=std_logic_vector(to_unsigned(stim_mask,2));read_stim;
            end if;
            edispatch:=0;evalid:=0;espikes:=0;eaccepted:=0;edone:=0;check_state:=0;
            if next_expect=cycle then
                read(expect_line,edispatch);read(expect_line,evalid);
                read(expect_line,espikes);read(expect_line,eaccepted);
                read(expect_line,edone);read(expect_line,check_state);
            end if;
            wait until rising_edge(clk);
            actual_sample:=0;
            if valid='1' then actual_sample:=to_integer(row)+1;seen_samples:=seen_samples+1;end if;
            assert actual_sample=evalid
                report "Python sample/row mismatch at cycle " & integer'image(cycle) severity failure;
            expected_tick:=0;
            if cycle>=PHASE_CYCLES and (cycle-PHASE_CYCLES) mod 15600=0 then expected_tick:=1;end if;
            assert (tick='1')=(expected_tick=1)
                report "Leak grid mismatch at cycle " & integer'image(cycle) severity failure;
            wait for 1 ns;
            assert (dispatch='1')=(edispatch/=0)
                report "Python dispatch timing mismatch at cycle " & integer'image(cycle) severity failure;
            if edispatch/=0 then
                assert to_integer(row)+1=edispatch report "Python RR/row mismatch" severity failure;
                seen_dispatches:=seen_dispatches+1;
            end if;
            assert to_integer(unsigned(spikes))=espikes and to_integer(unsigned(done))=edone
                report "Python neuron result mismatch at cycle " & integer'image(cycle) severity failure;
            assert to_integer(unsigned(accepted))=eaccepted and rejected=x"00"
                report "Python capture/feedback mismatch at cycle " & integer'image(cycle) severity failure;
            assert overflow='0' and sense_error='0' report "Unexpected inference fault" severity failure;
            if enabled='1' then
                assert unsigned(selected)=shift_left(to_unsigned(1,8),to_integer(row))
                    report "Multiple/wrong rows selected" severity failure;
            else assert selected=x"00" report "Idle row still selected" severity failure;
            end if;
            if espikes/=0 then seen_spikes:=seen_spikes+1;end if;
            if check_state=1 then
                for j in 0 to 9 loop
                    read(expect_line,x);
                    assert to_integer(signed(membranes(6*j+5 downto 6*j)))=x
                        report "Python membrane mismatch cycle " & integer'image(cycle) &
                               " node " & integer'image(j) severity failure;
                end loop;
                for j in 0 to 9 loop
                    read(expect_line,x);
                    assert to_integer(unsigned(lfsrs(8*j+7 downto 8*j)))=x
                        report "Python LFSR mismatch cycle " & integer'image(cycle) severity failure;
                end loop;
            end if;
            if next_expect=cycle then read_expected;end if;
        end loop;
        assert next_expect=integer'high and next_stim=integer'high
            report "Fixture extends beyond test horizon" severity failure;
        assert seen_dispatches=seen_samples and pending=0 and busy='0'
            report "Accepted source traffic failed to drain" severity failure;
        assert to_integer(peak)=EXPECTED_PEAK report "Python peak queue mismatch" severity failure;
        report "PASS Python inference trace: dispatches=" & integer'image(seen_dispatches) &
               " samples=" & integer'image(seen_samples) & " spike groups=" & integer'image(seen_spikes) &
               " peak queue=" & integer'image(to_integer(peak));
        stop;wait;
    end process;
end architecture;
