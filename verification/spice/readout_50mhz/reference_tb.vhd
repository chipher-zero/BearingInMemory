library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;
use std.textio.all;
use std.env.all;
use work.test_matrix_pkg.all;
entity reference_tb is end;
architecture test of reference_tb is
 signal clk:std_logic:='0'; signal rst:std_logic:='1';
 signal auditory:std_logic_vector(1 downto 0):="00";
 signal exc,inh,rows,accepted,rejected:std_logic_vector(7 downto 0);
 signal columns:std_logic_vector(15 downto 0);
 signal bias,forward,valid,dispatch,window_valid,read_done,tick,busy,overflow,sense_error,fault:std_logic;
 signal row:unsigned(2 downto 0); signal spikes,event_done:std_logic_vector(9 downto 0);
 signal membranes:std_logic_vector(59 downto 0); signal lfsrs:std_logic_vector(79 downto 0);
 signal pending,peak:unsigned(8 downto 0);
 function bit(s:std_logic) return integer is begin if s='1' then return 1;else return 0;end if;end;
begin
 clk<=not clk after 10 ns; rst<='0' after 100 ns;
 process begin wait for 10 us;for i in 0 to 5 loop auditory(0)<='1';wait for 20 ns;auditory(0)<='0';wait for 12480 ns;end loop;wait;end process;
 process begin wait for 15 us;for i in 0 to 5 loop auditory(1)<='1';wait for 20 ns;auditory(1)<='0';wait for 12480 ns;end loop;wait;end process;
 exc<=MATRIX_EXC(to_integer(row)) after 1 us when bias='1' and rows/=x"00" else x"00" after 1 us;
 inh<=MATRIX_INH(to_integer(row)) after 1 us when bias='1' and rows/=x"00" else x"00" after 1 us;
 dut:entity work.diana_crossbar_inference
 port map(clk=>clk,rst=>rst,auditory_valid=>auditory,service_enable=>'1',sense_exc=>exc,sense_inh=>inh,sense_valid=>'1',
 bias_read_enable=>bias,forward_select=>forward,array_row_select=>rows,array_column_enable=>columns,
 column_valid=>valid,dispatch_valid=>dispatch,read_window_valid=>window_valid,read_done=>read_done,active_row=>row,
 spike=>spikes,event_done=>event_done,membranes=>membranes,lfsr_states=>lfsrs,leak_tick=>tick,
 accepted_events=>accepted,rejected_events=>rejected,pending_events=>pending,peak_pending=>peak,
 busy=>busy,overflow=>overflow,sense_error=>sense_error,read_fault=>fault);
 process
  file trace:text open write_mode is "reference.csv";variable ln:line;
  variable sample,pre_e,pre_i:integer;variable reads:integer:=0;
  procedure put(v:integer) is begin write(ln,string'(","));write(ln,v);end;
 begin
  write(ln,string'("time_ns,valid,rows,columns,bias,row,spikes,event_done,accepted,rejected,pending,peak,busy,leak,exc,inh,membranes,lfsrs"));writeline(trace,ln);
  loop
   wait until rising_edge(clk);sample:=bit(valid);pre_e:=0;pre_i:=0;
   if not is_x(exc) then pre_e:=to_integer(unsigned(exc));end if;
   if not is_x(inh) then pre_i:=to_integer(unsigned(inh));end if;
   if sample=1 then reads:=reads+1;end if;
   wait for 1 ns;
   assert rst='1' or (overflow='0' and sense_error='0' and fault='0' and rejected=x"00") severity failure;
   write(ln,integer(now/1 ns));put(sample);put(to_integer(unsigned(rows)));put(to_integer(unsigned(columns)));put(bit(bias));put(to_integer(row));
   put(to_integer(unsigned(spikes)));put(to_integer(unsigned(event_done)));put(to_integer(unsigned(accepted)));put(to_integer(unsigned(rejected)));
   put(to_integer(pending));put(to_integer(peak));put(bit(busy));put(bit(tick));put(pre_e);put(pre_i);
   write(ln,string'(","));write(ln,to_hstring(membranes));write(ln,string'(","));write(ln,to_hstring(lfsrs));writeline(trace,ln);
   if now>=199990 ns then assert reads=16 and pending=0 and busy='0' severity failure;report "PASS VHDL reference: 16 reads, clean drain";stop;wait;end if;
  end loop;
 end process;
end;
