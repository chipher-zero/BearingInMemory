library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;
use std.env.all;
entity input_capture_50_tb is end;
architecture test of input_capture_50_tb is
 signal clk: std_logic:='0'; signal rst: std_logic:='1';
 signal valid, done, spike: std_logic:='0'; signal count: natural:=0;
begin
 clk<=not clk after 10 ns;
 dut: entity work.diana_event_neuron
 generic map(THRESHOLD=>3,SYNAPTIC_GAIN=>2,LFSR_BITS=>8,RESULT_DELAY_CYCLES=>3)
 port map(clk=>clk,rst=>rst,event_valid=>valid,exc=>'1',inh=>'0',leak_tick=>'0',
 event_done=>done,spike=>spike,v_mem=>open,lfsr_state=>open);
 process(clk) begin
 if rising_edge(clk) then if rst='1' then count<=0;
 elsif done='1' then count<=count+1;end if;end if;end process;
 process
 variable before_count:natural;
 begin
 wait for 40 ns; rst<='0';wait for 100 ns;
 -- A 20 ns assertion must be accepted exactly once for each phase offset.
 -- Fractional offset avoids zero-delay testbench races at clock edges.
 for phase in 0 to 19 loop
  wait until falling_edge(clk);wait for phase*1 ns+100 ps;
  before_count:=count; valid<='1';wait for 20 ns;valid<='0';wait for 120 ns;
  assert count=before_count+1 report "20 ns pulse lost or counted twice" severity failure;
 end loop;
 -- Negative control: a pulse entirely between two accepting edges is missed.
 wait until falling_edge(clk);wait for 11 ns;
 before_count:=count;valid<='1';wait for 10 ns;valid<='0';wait for 120 ns;
 assert count=before_count report "Between-edge negative control unexpectedly sampled" severity failure;
 report "PASS 20 phase offsets: one 20 ns event accepted exactly once; short-pulse miss demonstrated";
 stop;wait;
 end process;
end;
