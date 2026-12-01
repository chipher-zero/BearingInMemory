"""Build a local Verilator bridge against the installed ngspice ABI."""
from pathlib import Path
import hashlib
import json
import re
import subprocess
import sys

OUT=Path(__file__).resolve().parent
SHARE=Path('/foss/tools/ngspice/share/ngspice/scripts/src')


def main():
    mode=sys.argv[1] if len(sys.argv)>1 else 'active'
    case=OUT/mode;obj=case/'verilator_obj';obj.mkdir(exist_ok=True)
    wrapper=(OUT/'cosim_top.v').read_text()
    wrapper=wrapper.replace('$dumpfile("activity.vcd"); $dumpvars(0,dut);','')
    (case/'cosim_top.v').write_text(wrapper)
    shim=(SHARE/'verilator_shim.cpp').read_text()
    # Keep the simulation context alive for the lifetime of the loaded model.
    shim=shim.replace('#include "Vlng.h"','#include "Vlng.h"\n#include "verilated_vcd_c.h"\nstatic VerilatedVcdC* energy_trace;\nstatic uint64_t last_dump=~uint64_t(0);\nstatic void record_trace(Vlng* top) { auto now=top->contextp()->time(); if(last_dump==~uint64_t(0) || now>last_dump) {energy_trace->dump(now); last_dump=now;} }\nstatic void finish_trace(struct co_info*) {if(energy_trace){energy_trace->close();delete energy_trace;energy_trace=nullptr;}}')
    shim=shim.replace('const std::unique_ptr<VerilatedContext> contextp{new VerilatedContext};','VerilatedContext* contextp=new VerilatedContext;\n    contextp->traceEverOn(true);')
    shim=shim.replace('contextp.get()','contextp')
    shim=shim.replace('topp->eval();','topp->eval();\n      record_trace(topp);')
    shim=shim.replace('pinfo->handle = topp;','energy_trace=new VerilatedVcdC;\n    topp->trace(energy_trace,99);\n    energy_trace->open("activity.vcd");\n    pinfo->cleanup=finish_trace;\n    pinfo->handle = topp;')
    shimpath=case/'verilator_shim.cpp';shimpath.write_text(shim)
    files=[case/'cosim_top.v',OUT/'hd_mapped.v',Path('/headless/pdk/share/pdk/sky130B/libs.ref/sky130_fd_sc_hd/verilog/primitives.v'),Path('/headless/pdk/share/pdk/sky130B/libs.ref/sky130_fd_sc_hd/verilog/sky130_fd_sc_hd.v')]
    args=['verilator','--Mdir',str(obj),'--prefix','Vlng','--cc','--timing','--trace','-Wno-fatal','--top-module','cosim_top','-DFUNCTIONAL','-DUNIT_DELAY=',
          '--CFLAGS',f'-fPIC -DWITH_TIMING -I{SHARE} -I{obj}']
    if mode=='idle':args.append('-DIDLE')
    args+=list(map(str,files))
    subprocess.run(args,cwd=case,check=True)
    header=(obj/'Vlng.h').read_text()
    for kind,name in [('IN','inputs'),('OUT','outputs'),('INOUT','inouts')]:
        entries=re.findall(r'VL_'+kind+r'(\d*)\(&([^;]+)\);',header)
        (obj/f'{name}.h').write_text(''.join(f'VL_DATA({size},{rest})\n' for size,rest in entries))
    subprocess.run(args+['--build','-j','4','--exe',str(SHARE/'verilator_main.cpp'),str(shimpath)],cwd=case,check=True)
    runtime=[obj/f'{x}.o' for x in ['verilator_shim','verilated','verilated_threads','verilated_timing','verilated_vcd_c']]
    subprocess.run(['g++','-shared',*map(str,runtime),str(obj/'Vlng__ALL.a'),'-pthread','-o',str(case/'cosim.so')],check=True)
    source={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in [SHARE/'verilator_shim.cpp',SHARE/'verilator_main.cpp',SHARE/'ngspice/cosim.h',Path(__file__),shimpath]}
    (case/'bridge_manifest.json').write_text(json.dumps(source,indent=2)+'\n')
    print('Built local bridge:',case/'cosim.so',flush=True)


if __name__=='__main__':main()
