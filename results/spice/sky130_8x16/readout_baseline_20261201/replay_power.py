"""Replay measured mixed-signal input transitions to annotate all ASIC cell pins."""
from pathlib import Path
import json
import re
import subprocess
import sys

OUT=Path(__file__).resolve().parent


def stimuli(mode):
    codes={};stack=[];mask=0;last=0;previous=None;events=[]
    with (OUT/mode/'activity.vcd').open() as f:
        for line in f:
            parts=line.split()
            if parts and parts[0]=='$scope':stack.append(parts[2])
            elif parts and parts[0]=='$upscope':stack.pop()
            elif parts and parts[0]=='$var' and stack==['TOP'] and re.fullmatch(r's\d+',parts[4]):
                codes[parts[3]]=int(parts[4][1:])
            elif '$enddefinitions' in line:break
        assert len(codes)==16
        for line in f:
            line=line.strip()
            if not line:continue
            if line.startswith('#'):
                if mask!=previous:events.append((last,mask));previous=mask
                last=int(line[1:])
            elif line[0] in '01xz' and line[1:] in codes:
                bit=codes[line[1:]]
                assert line[0] in '01'
                if line[0]=='1':mask|=1<<bit
                else:mask&=~(1<<bit)
        if mask!=previous:events.append((last,mask))
    return events


def main():
    family=sys.argv[1] if len(sys.argv)>1 else 'hd'
    mode=sys.argv[2] if len(sys.argv)>2 else 'active'
    netname=sys.argv[3] if len(sys.argv)>3 else 'buffered'
    case=OUT/f'power_{family}_{mode}_{netname}';case.mkdir(exist_ok=True)
    ev=stimuli(mode)
    (case/'sense.txt').write_text(''.join(f'{t} {m}\n' for t,m in ev))
    tb='''`timescale 1ps/1ps
module replay_tb;
 reg [15:0] sensebits=0;
 cosim_top device('''+','.join(f'.s{i}(sensebits[{i}])' for i in range(16))+''');
 integer f,rc,mask;
 reg [63:0] next_time,previous_time=0;
 initial begin
  f=$fopen("sense.txt","r");
  while(!$feof(f)) begin
   rc=$fscanf(f,"%d %d\\n",next_time,mask);
   if(rc==2) begin #(next_time-previous_time);sensebits=mask;previous_time=next_time;end
  end
 end
 initial begin #200000000;$finish;end
endmodule
'''
    (case/'replay_tb.v').write_text(tb)
    library=Path(f'/headless/pdk/share/pdk/sky130B/libs.ref/sky130_fd_sc_{family}')
    net=OUT/f'{family}_{netname}.v'
    args=['verilator','--binary','--timing','--trace','--trace-underscore','-Wno-fatal',
          '--top-module','replay_tb','--Mdir',str(case/'obj'),'--prefix','Vreplay',
          '-DFUNCTIONAL','-DUNIT_DELAY=','-j','4']
    if mode=='idle':args.append('-DIDLE')
    args += [str(case/'replay_tb.v'),str(OUT/'cosim_top.v'),str(net),str(library/'verilog/primitives.v'),str(library/f'verilog/sky130_fd_sc_{family}.v')]
    with (case/'compile.log').open('w') as log:
        subprocess.run(args,cwd=case,stdout=log,stderr=subprocess.STDOUT,check=True)
    with (case/'replay.log').open('w') as log:
        subprocess.run([str(case/'obj/Vreplay')],cwd=case,stdout=log,stderr=subprocess.STDOUT,check=True)
    v='1v80' if family=='hd' else '3v30'
    tcl=f'''read_liberty {library}/lib/sky130_fd_sc_{family}__tt_025C_{v}.lib
read_verilog {net}
link_design diana_crossbar_inference
create_clock -name core -period 10 [get_ports clk]
set_input_transition 0.1 [all_inputs]
set_input_delay 0 -clock core [get_ports {{auditory_valid* rst sense_exc* sense_inh* sense_valid service_enable}}]
set_output_delay 0 -clock core [all_outputs]
read_vcd -scope replay_tb/device/dut {case}/activity.vcd
report_activity_annotation
report_power -digits 10
report_checks -path_delay min -group_path_count 1 -digits 4
exit
'''
    (case/'power.tcl').write_text(tcl)
    with (case/'power.log').open('w') as log:
        subprocess.run(['sta','-no_init','-exit',str(case/'power.tcl')],cwd=case,stdout=log,stderr=subprocess.STDOUT,check=True)
    print('Completed full-pin activity replay:',case,flush=True)


if __name__=='__main__':main()
