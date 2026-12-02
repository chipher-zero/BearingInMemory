library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;
use std.textio.all;
use std.env.all;

entity read_path_tb is
    generic (
        CASE_ID : natural := 0;
        ROUTE_CYCLES : positive := 3;
        WINDOW_CYCLES : positive := 20;
        SETTLE_CYCLES : positive := 6;
        HOLD_CYCLES : positive := 5;
        BREAK_CYCLES : positive := 4;
        TRACE_FILE : string := "read_trace.csv"
    );
end entity;
architecture test of read_path_tb is
    signal clk : std_logic := '0';
    signal rst : std_logic := '1';
    signal sources, accepted, rejected, selected : std_logic_vector(7 downto 0) := x"00";
    signal columns : std_logic_vector(15 downto 0);
    signal row : unsigned(2 downto 0);
    signal request, ready, window_valid, visible_window, consume, completed : std_logic;
    signal valid, dispatch, controller_busy, overflow, sense_error : std_logic;
    signal executor_busy, fault, bias, forward_select, sense, service : std_logic := '1';
    signal allow_request, allow_window : std_logic := '1';
    signal pending, peak : unsigned(2 downto 0);
    signal exc, inh : std_logic_vector(7 downto 0);
    signal spikes, done : std_logic_vector(9 downto 0);
    signal membranes : std_logic_vector(59 downto 0);
    signal lfsrs : std_logic_vector(79 downto 0);
    signal leak : std_logic;
    -- Test-only response fixture: row 0 excites N1, row 1 inhibits N1.
    -- Production RTL has no matrix emulator or comparator-output register.
    function as_int(b : std_logic) return integer is
    begin if b='1' then return 1; else return 0; end if; end function;
begin
    clk<=not clk after 10 ns;
    exc<=x"02" when bias='1' and selected=x"01" else x"00";
    inh<=x"02" when bias='1' and selected=x"02" else x"00";
    visible_window<=window_valid and allow_window;
    controller : entity work.diana_inference_controller
        generic map(EXTERNAL_READ_TIMING=>true,QUEUE_ADDR_BITS=>2)
        port map(clk=>clk,rst=>rst,source_events=>sources,service_enable=>service,
            sense_valid=>sense,row_address=>row,row_enable=>open,row_select=>open,
            column_valid=>valid,dispatch_valid=>dispatch,accepted_events=>accepted,
            rejected_events=>rejected,pending_events=>pending,peak_pending=>peak,
            busy=>controller_busy,overflow=>overflow,sense_error=>sense_error,
            read_request=>request,read_request_ready=>ready and allow_request,
            read_window_valid=>visible_window,read_complete=>completed,read_fault=>fault,
            read_consume=>consume);
    executor : entity work.crossbar_read_sequencer
        generic map(ROUTE_SETUP_CYCLES=>ROUTE_CYCLES,READ_WINDOW_CYCLES=>WINDOW_CYCLES,
            READ_SETTLE_CYCLES=>SETTLE_CYCLES,MIN_HOLD_CYCLES=>HOLD_CYCLES,
            ROW_BREAK_CYCLES=>BREAK_CYCLES,BIAS_SETUP_CYCLES=>BREAK_CYCLES,
            RESET_RECOVERY_CYCLES=>BREAK_CYCLES)
        port map(clk=>clk,rst=>rst,request_valid=>request and allow_request,
            request_ready=>ready,request_row=>row,read_window_valid=>window_valid,
            read_consume=>consume,operation_done=>completed,busy=>executor_busy,fault=>fault,
            bias_read_enable=>bias,forward_select=>forward_select,row_select=>selected,
            column_enable=>columns);
    bank : entity work.diana_localisation_bank
        generic map(LEAK_PERIOD_CYCLES=>1000000,LEAK_PHASE_CYCLES=>999999)
        port map(clk=>clk,rst=>rst,auditory_valid=>"00",column_valid=>valid,
            column_exc=>exc,column_inh=>inh,spike=>spikes,event_done=>done,
            membranes=>membranes,lfsr_states=>lfsrs,leak_tick=>leak);
    process
        file trace : text open write_mode is TRACE_FILE;
        variable line_out : line;
        variable accepted_count, samples, completions : natural := 0;
        variable request_edge, off_edge : integer := -1;
        variable first_window : integer := -1;
        variable previous_bias : std_logic := '0';
        variable previous_rows : std_logic_vector(7 downto 0) := x"00";
        variable consumed_row : natural;
        variable expected_mem : integer := 0;
        variable saw_sample, resetting, did_reset, injected_overflow : boolean := false;
        variable hold_since_sample : integer := -1;
        variable expected_request : natural := 0;
        variable gate_open : boolean := false;
        variable pre_handshake, pre_sample, pre_consume : boolean;
    begin
        write(line_out,string'("time_ns,row_select,column_enable,bias_read,column_valid,row_address,read_done"));
        writeline(trace,line_out);
        wait until falling_edge(clk); -- One full reset clock.
        rst<='0'; sources<=x"03";
        if CASE_ID=2 then allow_window<='0'; end if;
        if CASE_ID=6 then allow_request<='0'; allow_window<='0'; end if;
        for n in 0 to 4*(ROUTE_CYCLES+WINDOW_CYCLES+BREAK_CYCLES)+100 loop
            wait until rising_edge(clk);
            pre_handshake:=request='1' and ready='1' and allow_request='1';
            pre_sample:=valid='1'; pre_consume:=consume='1';
            resetting:=rst='1';
            if pre_handshake then
                request_edge:=n;
                first_window:=-1; hold_since_sample:=-1; saw_sample:=false;
                assert to_integer(row)=(expected_request mod 2)
                    report "FIFO/repeated-source row order wrong" severity failure;
                expected_request:=expected_request+1;
            end if;
            if window_valid='1' and first_window=-1 then first_window:=n; end if;
            if pre_sample then
                assert pre_consume and bias='1' and selected/=x"00" and columns=x"FFFF"
                    report "Invalid physical read delivered" severity failure;
                assert not saw_sample report "Repeated integration in a read" severity failure;
                assert n-request_edge>=ROUTE_CYCLES+SETTLE_CYCLES report "Premature read delivery" severity failure;
                if CASE_ID=6 and samples=0 then
                    assert n-first_window>=3 report "Delayed-ready test did not delay consumption" severity failure;
                end if;
                saw_sample:=true; samples:=samples+1; hold_since_sample:=n;
                consumed_row:=to_integer(row);
                if consumed_row=0 then expected_mem:=expected_mem+2;
                else expected_mem:=expected_mem-2; end if;
            end if;
            wait for 1 ns;
            if accepted/=x"00" then
                for j in 0 to 7 loop
                    if accepted(j)='1' then accepted_count:=accepted_count+1; end if;
                end loop;
            end if;
            if resetting then expected_mem:=0; end if;
            assert to_integer(signed(membranes(17 downto 12)))=expected_mem
                report "Neuron did not integrate live E/I exactly once" severity failure;
            assert forward_select='1' report "Read polarity reversed" severity failure;
            if previous_bias='1' and bias='0' then
                assert resetting report "Shared bias dropped between reads" severity failure;
            end if;
            if selected/=previous_rows then
                if selected=x"00" then
                    off_edge:=n;
                    if not did_reset then
                        assert n-request_edge=ROUTE_CYCLES+WINDOW_CYCLES
                            report "Wrong row active interval" severity failure;
                        if saw_sample then
                            assert n-hold_since_sample>=HOLD_CYCLES report "Hold too short" severity failure;
                        end if;
                    end if;
                else
                    assert previous_rows=x"00" and bias='1'
                        report "Row change without break / ready bias" severity failure;
                    if off_edge>=0 then
                        assert n-off_edge>=BREAK_CYCLES report "Break too short" severity failure;
                    end if;
                end if;
            end if;
            if completed='1' then
                completions:=completions+1;
                assert selected=x"00" and columns=x"FFFF" and bias='1'
                    report "Done before safe release" severity failure;
                assert n-off_edge=BREAK_CYCLES report "Wrong all-off break interval" severity failure;
            end if;
            if CASE_ID=0 or CASE_ID=4 or CASE_ID=6 then
                assert overflow='0' and sense_error='0' and fault='0'
                    report "Unexpected healthy-run fault" severity failure;
            end if;
            write(line_out,integer(now / 1 ns)-1); write(line_out,string'(","));
            write(line_out,to_integer(unsigned(selected))); write(line_out,string'(","));
            write(line_out,to_integer(unsigned(columns))); write(line_out,string'(","));
            write(line_out,as_int(bias)); write(line_out,string'(","));
            write(line_out,boolean'pos(pre_sample)); write(line_out,string'(","));
            write(line_out,to_integer(row)); write(line_out,string'(","));
            write(line_out,as_int(completed)); writeline(trace,line_out);
            previous_bias:=bias; previous_rows:=selected;
            wait until falling_edge(clk);
            sources<=x"00";
            if n=0 then sources<=x"01"; end if; -- Repeat row 0, younger than row 1.
            if CASE_ID=1 then sense<='0'; end if;
            if CASE_ID=9 then sense<='X'; end if;
            if ((CASE_ID=3 and selected/=x"00" and n-request_edge>=ROUTE_CYCLES) or
                (CASE_ID=7 and selected/=x"00" and n-request_edge<ROUTE_CYCLES) or
                (CASE_ID=8 and off_edge>=0)) and not did_reset then
                rst<='1'; did_reset:=true;
            elsif rst='1' then rst<='0'; end if;
            if CASE_ID=4 and request_edge>=0 and completions=0 then service<='0'; end if;
            if CASE_ID=4 and completions=1 then
                if n<request_edge+ROUTE_CYCLES+WINDOW_CYCLES+BREAK_CYCLES+8 then
                    assert request='0' report "Pause launched another read" severity failure;
                else service<='1'; end if;
            end if;
            if CASE_ID=5 and bias='1' and not injected_overflow then
                sources<=x"FF"; injected_overflow:=true;
            end if;
            if CASE_ID=6 then
                if n=10 then allow_request<='1'; end if;
                if first_window>=0 and n-first_window>=3 then allow_window<='1'; gate_open:=true; end if;
            end if;
        end loop;
        if CASE_ID=0 or CASE_ID=4 or CASE_ID=6 then
            assert accepted_count=3 and samples=3 and completions=3 and pending=0
                and controller_busy='0' and executor_busy='0'
                report "Healthy reads did not drain exactly once" severity failure;
            if CASE_ID=6 then assert gate_open report "Delay test never exercised" severity failure; end if;
        elsif CASE_ID=1 or CASE_ID=9 then
            assert samples=0 and completions=1 and sense_error='1' and fault='0' and pending=2
                report "Invalid sense was not suppressed/cleaned up" severity failure;
        elsif CASE_ID=2 then
            assert samples=0 and completions=1 and sense_error='1' and fault='1' and pending=2
                report "Missing consume timeout did not fail safely" severity failure;
        elsif CASE_ID=3 or CASE_ID=7 or CASE_ID=8 then
            assert did_reset and ((CASE_ID=8 and samples=1) or (CASE_ID/=8 and samples=0)) and completions=0 and pending=0 and selected=x"00"
                and bias='1' and sense_error='0' and fault='0'
                report "Reset did not abort safely" severity failure;
        elsif CASE_ID=5 then
            assert samples=1 and completions=1 and overflow='1' and rejected=x"00" and pending=2
                report "Overflow did not finish active read and stop" severity failure;
        end if;
        report "PASS read path case " & integer'image(CASE_ID) &
            ": samples=" & integer'image(samples) & " completed=" & integer'image(completions);
        stop;wait;
    end process;
end architecture;
