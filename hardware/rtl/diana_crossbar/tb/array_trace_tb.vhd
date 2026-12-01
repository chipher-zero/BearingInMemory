-- Export actual controller/sequencer control transitions for SPICE replay.
library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;
use std.textio.all;
use std.env.all;
entity array_trace_tb is
    generic(ROUTE_CYCLES : positive := 200; WINDOW_CYCLES : positive := 200;
        SETTLE_CYCLES : positive := 100; BREAK_CYCLES : positive := 200;
        TRACE_FILE : string := "array_trace.csv");
end entity;
architecture test of array_trace_tb is
    signal clk : std_logic := '0';
    signal rst : std_logic := '1';
    signal sources : std_logic_vector(7 downto 0) := x"00";
    signal row : unsigned(2 downto 0);
    signal rows : std_logic_vector(7 downto 0);
    signal columns : std_logic_vector(15 downto 0);
    signal request, ready, window_valid, consume, completed, bias, valid : std_logic;
    signal fault, overflow, sense_error, busy : std_logic;
    signal pending : unsigned(4 downto 0);
    function as_int(b : std_logic) return integer is
    begin if b='1' then return 1; else return 0; end if; end function;
begin
    clk<=not clk after 5 ns;
    controller : entity work.diana_inference_controller
        generic map(EXTERNAL_READ_TIMING=>true,QUEUE_ADDR_BITS=>4)
        port map(clk=>clk,rst=>rst,source_events=>sources,row_address=>row,
            row_enable=>open,row_select=>open,column_valid=>valid,dispatch_valid=>open,
            accepted_events=>open,rejected_events=>open,pending_events=>pending,peak_pending=>open,
            busy=>busy,overflow=>overflow,sense_error=>sense_error,read_request=>request,
            read_request_ready=>ready,read_window_valid=>window_valid,read_complete=>completed,
            read_fault=>fault,read_consume=>consume);
    reader : entity work.crossbar_read_sequencer
        generic map(ROUTE_SETUP_CYCLES=>ROUTE_CYCLES,READ_WINDOW_CYCLES=>WINDOW_CYCLES,
            READ_SETTLE_CYCLES=>SETTLE_CYCLES,ROW_BREAK_CYCLES=>BREAK_CYCLES,BIAS_SETUP_CYCLES=>BREAK_CYCLES,
            RESET_RECOVERY_CYCLES=>BREAK_CYCLES)
        port map(clk=>clk,rst=>rst,request_valid=>request,request_ready=>ready,
            request_row=>row,read_window_valid=>window_valid,read_consume=>consume,
            operation_done=>completed,busy=>open,fault=>fault,bias_read_enable=>bias,
            forward_select=>open,row_select=>rows,column_enable=>columns);
    process
        file trace : text open write_mode is TRACE_FILE;
        variable ln : line;
        variable samples : natural := 0;
        variable before_valid : std_logic;
        variable old_rows : std_logic_vector(7 downto 0) := x"00";
        variable old_columns : std_logic_vector(15 downto 0) := x"0000";
        variable old_bias : std_logic := '0';
        procedure emit(t : integer; b : std_logic; r : std_logic_vector(7 downto 0);
                       c : std_logic_vector(15 downto 0); v : std_logic) is
        begin
            write(ln,t);write(ln,string'(","));write(ln,to_integer(unsigned(r)));
            write(ln,string'(","));write(ln,to_integer(unsigned(c)));write(ln,string'(","));
            write(ln,as_int(b));write(ln,string'(","));write(ln,as_int(v));
            write(ln,string'(","));
            if is_x(std_logic_vector(row)) then write(ln,0); else write(ln,to_integer(row)); end if;
            writeline(trace,ln);
        end procedure;
    begin
        write(ln,string'("time_ns,row_select,column_enable,bias_read,column_valid,row_address"));
        writeline(trace,ln);emit(0,'0',x"00",x"0000",'0');
        wait until falling_edge(clk);rst<='0';sources<=x"FF";
        for n in 0 to 17*(ROUTE_CYCLES+WINDOW_CYCLES+BREAK_CYCLES)+20 loop
            wait until rising_edge(clk);
            before_valid:=valid;
            if before_valid='1' then
                assert to_integer(row)=samples mod 8 report "Read order wrong" severity failure;
                samples:=samples+1;
            end if;
            wait for 1 ns;
            assert fault='0' and overflow='0' and sense_error='0'
                report "Trace run faulted" severity failure;
            if rows/=old_rows or columns/=old_columns or bias/=old_bias or before_valid='1' then
                emit(integer(now/1 ns)-1,bias,rows,columns,before_valid);
            end if;
            old_rows:=rows;old_columns:=columns;old_bias:=bias;
            wait until falling_edge(clk);
            if n=0 then sources<=x"FF"; else sources<=x"00"; end if;
        end loop;
        assert samples=16 and pending=0 and busy='0' report "Trace did not drain" severity failure;
        emit(integer(now/1 ns),bias,rows,columns,'0');
        report "PASS 16-read control trace (two full row scans)";
        stop;wait;
    end process;
end architecture;
