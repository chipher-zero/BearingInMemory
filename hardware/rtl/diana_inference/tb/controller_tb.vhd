library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;
use std.textio.all;
use std.env.all;

entity controller_tb is
    generic(VECTOR_FILE : string := "controller.txt"; QUEUE_ADDR_BITS : positive := 4);
end entity;
architecture test of controller_tb is
    signal clk : std_logic := '0';
    signal rst, service, sense, enabled, valid, dispatch, busy, overflow, sense_error : std_logic := '0';
    signal sources, selected, accepted, rejected : std_logic_vector(7 downto 0);
    signal row : unsigned(2 downto 0);
    signal pending, peak : unsigned(QUEUE_ADDR_BITS downto 0);
    function bit_value(value : integer) return std_logic is
    begin
        if value=0 then return '0'; else return '1'; end if;
    end function;
begin
    clk<=not clk after 10 ns;
    dut : entity work.diana_inference_controller
        generic map(SETTLE_CYCLES=>3,HOLD_CYCLES=>2,QUEUE_ADDR_BITS=>QUEUE_ADDR_BITS)
        port map(clk,rst,sources,service,sense,row,enabled,selected,valid,dispatch,
                 accepted,rejected,pending,peak,busy,overflow,sense_error);
    process
        file vectors : text open read_mode is VECTOR_FILE;
        variable line_in : line;
        variable x, evalid, edispatch, eaccepted, erejected, epending, epeak,
                 ebusy, eoverflow, eerror, erow, eenabled : integer;
        variable cycle : natural := 0;
    begin
        while not endfile(vectors) loop
            wait until falling_edge(clk);
            readline(vectors,line_in);
            read(line_in,x);rst<=bit_value(x);
            read(line_in,x);sources<=std_logic_vector(to_unsigned(x,8));
            read(line_in,x);service<=bit_value(x);
            read(line_in,x);sense<=bit_value(x);
            read(line_in,evalid);read(line_in,edispatch);read(line_in,eaccepted);
            read(line_in,erejected);read(line_in,epending);read(line_in,epeak);
            read(line_in,ebusy);read(line_in,eoverflow);read(line_in,eerror);
            read(line_in,erow);read(line_in,eenabled);
            wait until rising_edge(clk);
            assert valid=bit_value(evalid)
                report "Sample timing mismatch cycle " & integer'image(cycle) severity failure;
            wait for 1 ns;
            assert dispatch=bit_value(edispatch) and to_integer(row)=erow
                report "Dispatch/RR mismatch cycle " & integer'image(cycle) severity failure;
            assert to_integer(unsigned(accepted))=eaccepted and to_integer(unsigned(rejected))=erejected
                report "Capture accounting mismatch cycle " & integer'image(cycle) severity failure;
            assert to_integer(pending)=epending and to_integer(peak)=epeak
                report "Queue occupancy mismatch cycle " & integer'image(cycle) severity failure;
            assert busy=bit_value(ebusy) and overflow=bit_value(eoverflow) and sense_error=bit_value(eerror)
                report "Status mismatch cycle " & integer'image(cycle) severity failure;
            assert enabled=bit_value(eenabled) and
                   ((eenabled=0 and selected=x"00") or
                    (eenabled=1 and unsigned(selected)=shift_left(to_unsigned(1,8),erow)))
                report "Row selection invariant failed cycle " & integer'image(cycle) severity failure;
            cycle:=cycle+1;
        end loop;
        report "PASS controller vectors: " & integer'image(cycle);
        stop;wait;
    end process;
end architecture;
