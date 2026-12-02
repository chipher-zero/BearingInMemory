"""Prepare disposable native-analogue/live-RTL energy and ASIC mapping fixtures."""
from pathlib import Path
import hashlib
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
ANALOG = ROOT/'hardware/analog/sky130_8x16'
SOURCES = [ROOT/'hardware/rtl'/p for p in [
    'diana_event/diana_event_neuron.vhd', 'diana_event/diana_leak_timer.vhd',
    'diana_event/diana_localisation_bank.vhd', 'diana_inference/diana_inference_controller.vhd',
    'diana_inference/diana_localisation_inference.vhd',
    'diana_crossbar/crossbar_read_sequencer.vhd', 'diana_crossbar/diana_crossbar_inference.vhd']]


def main():
    assert str(ROOT).startswith('/foss/designs'), 'Run using hardware/analog/sky130_8x16/run_eda.sh'
    sys.path.insert(0,str(ANALOG))
    import verify_operations as ops
    matrix_path=ROOT/'models/simscape/sky130_localisation_matrix.json'
    matrix=json.loads(matrix_path.read_text())
    states=[[4.9 if bit else 3.3 for bit in row] for row in matrix['binary_columns']]
    import numpy as np
    body=ops.library(np.array(states))
    # Snapshot all non-PDK analogue source used by the disposable decks.
    model=OUT/'model.spice';model.write_bytes(ops.MODEL.read_bytes())
    body=body.replace(str(ops.MODEL),str(model))
    pdk=(ANALOG/'pdk_models.spice').read_text()
    body=body.replace(f'.include {ANALOG}/pdk_models.spice',pdk)
    # Measure output-port work of every retained ideal analogue/control buffer.
    top=re.search(r'^\.subckt SKY130_8x16\b.*?^\.ends[^\n]*',body,re.M|re.S|re.I)[0]
    drivers=[]
    for line in top.splitlines():
        parts=line.split()
        if len(parts)>4 and parts[4].lower()=='driver_filter':
            drivers.append(dict(instance=parts[0],node=parts[2],voltage=f'v(XDUT.{parts[2]})',
                                current=f'i(e.xdut.{parts[0].lower()}.ebuf)'))
    assert len(drivers)==34
    # Separate comparator supply current, without changing its voltage.
    amp=re.search(r'^\.subckt opamp1v8\b.*?^\.ends[^\n]*',body,re.M|re.S|re.I)
    lines=amp[0].splitlines()
    replacement=lines[0]+'\nVPOWER VDD VAMP 0\n'+'\n'.join(re.sub(r'\bVDD\b','VAMP',line) for line in lines[1:])
    body=body[:amp.start()]+replacement+body[amp.end():]
    ports=ops.AUDIT['units']['SKY130_8x16']['ports']
    body+='VDD VDD 0 3.3\nVREAD VREAD 0 1.8\n'
    body+='XDUT '+' '.join('0' if p=='VSS' else p for p in ports)+' SKY130_8x16\n'
    vectors=[v for v in ops.array_vectors() if v != "i(VWL)"]
    for d in drivers:
        vectors.extend([d['voltage'],d['current']])
    vectors += [f'i(v.xdut.xcol{c}.xamp.vpower)' for c in range(16)]
    vectors += [f'v(XDUT.XCOL{c}.LOAD)' for c in range(16)]
    # Actual SENSE outputs feed digital ports, with the 1.8 V receiving aperture: 0.18/1.62 V.
    body+='ASENSE [ '+' '.join(f'SENSE{c}' for c in range(16))+' ] [ '+' '.join(f'ds{c}' for c in range(16))+' ] adc_sense\n'
    body+='.model adc_sense adc_bridge(in_low=.18 in_high=1.62 rise_delay=1p fall_delay=1p)\n'
    outputs=[f'dr{i}' for i in range(8)]+[f'dc{i}' for i in range(16)]+['dbias','dforward']
    body+='ALIVE [ '+' '.join(f'ds{c}' for c in range(16))+' ] [ '+' '.join(outputs)+' ] NULL digital_core\n'
    body+='AROWS [ '+' '.join(f'dr{i}' for i in range(8))+' ] [ '+' '.join(f'SL{i}' for i in range(8))+' ] dac_control\n'
    body+='ACOLUMNS [ '+' '.join(f'dc{i}' for i in range(16))+' ] [ '+' '.join(f'EN{i}' for i in range(16))+' ] dac_control\n'
    body+='AFORWARD [dforward] [FORWARD] dac_control\nABIAS [dbias] [WL] dac_bias\n'
    body+='.model dac_control dac_bridge(out_low=0 out_high=1 out_undef=.5 t_rise=100n t_fall=100n input_load=0)\n'
    body+='.model dac_bias dac_bridge(out_low=0 out_high=.5 out_undef=.25 t_rise=100n t_fall=100n input_load=0)\n'
    (OUT/'analogue.inc').write_text(body)
    (OUT/'probes.json').write_text(json.dumps(dict(vectors=vectors,drivers=drivers),indent=2)+'\n')
    (OUT/'sources.txt').write_text('\n'.join(map(str,SOURCES))+'\n')
    for family,voltage in [('hd','1v80'),('hvl','3v30')]:
        lib=Path(f'/headless/pdk/share/pdk/sky130B/libs.ref/sky130_fd_sc_{family}/lib/sky130_fd_sc_{family}__tt_025C_{voltage}.lib')
        script=f'''ghdl --std=08 {' '.join(map(str,SOURCES))} -e diana_crossbar_inference
hierarchy -check -top diana_crossbar_inference
synth -top diana_crossbar_inference -flatten -noabc
read_liberty -lib {lib}
dfflibmap -liberty {lib}
abc -liberty {lib} -D 10000
hilomap -hicell sky130_fd_sc_{family}__conb_1 HI -locell sky130_fd_sc_{family}__conb_1 LO
clean
check -assert
stat -liberty {lib}
write_verilog -noattr -noexpr {OUT}/{family}_mapped.v
write_json {OUT}/{family}_mapped.json
'''
        (OUT/f'synth_{family}.ys').write_text(script)
    # Scalar ports make the ngspice/HDL ordering unambiguous.
    names=[f'input s{i}' for i in range(16)]+[f'output r{i}' for i in range(8)]+[f'output c{i}' for i in range(16)]+['output bias','output forward']
    verilog='`timescale 1ns/1ps\nmodule cosim_top('+', '.join(names)+');\n'
    verilog+='''reg clk=0, rst=1;
reg [1:0] auditory=0;
always #10 clk=~clk;
initial #100 rst=0;
wire [7:0] exc, inh, rows, accepted, rejected;
wire [15:0] columns;
wire valid, dispatch, window_valid, read_done, tick, busy, overflow, sense_error, fault;
wire [2:0] row;
wire [9:0] spikes, event_done;
wire [59:0] membranes;
wire [79:0] lfsrs;
wire [8:0] pending, peak;
'''
    verilog+='assign exc={'+','.join(f's{i}' for i in range(14,-1,-2))+'};\n'
    verilog+='assign inh={'+','.join(f's{i}' for i in range(15,0,-2))+'};\n'
    for i in range(8):verilog+=f'assign r{i}=rows[{i}];\n'
    for i in range(16):verilog+=f'assign c{i}=columns[{i}];\n'
    verilog+='''diana_crossbar_inference dut(.clk(clk), .rst(rst), .auditory_valid(auditory),
 .service_enable(1'b1), .sense_exc(exc), .sense_inh(inh), .sense_valid(1'b1),
 .bias_read_enable(bias), .forward_select(forward), .array_row_select(rows),
 .array_column_enable(columns), .column_valid(valid), .dispatch_valid(dispatch),
 .read_window_valid(window_valid), .read_done(read_done), .active_row(row),
 .spike(spikes), .event_done(event_done), .membranes(membranes), .lfsr_states(lfsrs),
 .leak_tick(tick), .accepted_events(accepted), .rejected_events(rejected),
 .pending_events(pending), .peak_pending(peak), .busy(busy), .overflow(overflow),
 .sense_error(sense_error), .read_fault(fault));
`ifndef IDLE
integer left_n, right_n;
initial begin #10000; for(left_n=0;left_n<6;left_n=left_n+1) begin auditory[0]=1; #20; auditory[0]=0; #12480; end end
initial begin #15000; for(right_n=0;right_n<6;right_n=right_n+1) begin auditory[1]=1; #20; auditory[1]=0; #12480; end end
`endif
integer trace, reads=0, clock_index=0;
reg sampled;
reg [7:0] sampled_exc, sampled_inh;
reg [7:0] expected_exc, expected_inh;
reg [7:0] previous_rows=0;
reg [7:0] matrix_exc[0:7],matrix_inh[0:7];
initial begin
'''
    for row,bits in enumerate(matrix['binary_columns']):
        e=sum(bits[2*j]<<j for j in range(8));i=sum(bits[2*j+1]<<j for j in range(8))
        verilog+=f"matrix_exc[{row}]=8'h{e:02x}; matrix_inh[{row}]=8'h{i:02x};\n"
    verilog+='''trace=$fopen("trace.csv","w");
$fwrite(trace,"time_ns,valid,rows,columns,bias,row,spikes,event_done,accepted,rejected,pending,peak,busy,leak,exc,inh,membranes,lfsrs\\n");
$dumpfile("activity.vcd"); $dumpvars(0,dut);
end
always @(posedge clk) begin
 sampled=valid; sampled_exc=exc; sampled_inh=inh;
 if(!rst && valid) begin
   expected_exc=matrix_exc[row]; expected_inh=matrix_inh[row];
   if(exc !== expected_exc || inh !== expected_inh) begin $display("ERROR electrical decision mismatch at %t row %d: %h/%h expected %h/%h",$realtime,row,exc,inh,expected_exc,expected_inh); $fatal; end
   reads=reads+1;
 end
 #1;
 if(!rst && (overflow || sense_error || fault || rejected!=0)) begin $display("ERROR controller fault at %t",$realtime); $fatal; end
 if(sampled || rows!=previous_rows || spikes!=0 || event_done!=0 || dispatch || read_done || tick || (clock_index%100)==0) begin
  $fwrite(trace,"%0t,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%h,%h\\n", $time/1000,sampled,rows,columns,bias,row,spikes,event_done,accepted,rejected,pending,peak,busy,tick,sampled_exc,sampled_inh,membranes,lfsrs);
  $fflush(trace);
 end
 previous_rows=rows; clock_index=clock_index+1;
end
initial begin
 #199999;
 if(pending!==0 || busy!==0) begin $display("ERROR final queue not drained");$fatal;end
`ifndef IDLE
 if(reads!=16) begin $display("ERROR expected 16 reads, got %d",reads);$fatal;end
`else
 if(reads!=0) begin $display("ERROR idle run performed reads");$fatal;end
`endif
 $display("PASS live native-array feedback, reads=%0d OL_mem=%d OR_mem=%d",reads,$signed(membranes[53:48]),$signed(membranes[59:54]));
 $fflush(trace);
end
endmodule
'''
    # $time/1000 is integer ns after formatting %t (ps); explicit integer format avoids ambiguity.
    verilog=verilog.replace('"%0t,%0d,','"%0d,%0d,').replace('$time/1000,sampled','$time,sampled')
    (OUT/'cosim_top.v').write_text(verilog)
    for mode in ['active','idle']:
        case=OUT/mode;case.mkdir(exist_ok=True)
        deck=f'''* Live HDL/native SKY130B array, {mode}, 200 us
.include {OUT}/analogue.inc
.model digital_core d_cosim simulation="{case}/cosim.so" delay=1p
.control
save {' '.join(vectors)}
tran 20n 200u 0 20n
set wr_singlescale
set wr_vecnames
set numdgt=12
wrdata {case}/analogue.csv {' '.join(vectors)}
quit
.endc
.end
'''
        (case/'cosim.spice').write_text(deck)
    paths=SOURCES+[matrix_path,ANALOG/'netlist/tb_read.spice',ops.MODEL,ANALOG/'pdk_models.spice',Path(__file__)]
    (OUT/'prepared_manifest.json').write_text(json.dumps({str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},indent=2)+'\n')
    print('Prepared live closed-loop SPICE/RTL fixture and HD/HVL ASIC mapping scripts.',flush=True)


if __name__=='__main__':main()
