"""Record final experiment inputs and outputs without changing them."""
from pathlib import Path
import hashlib
import json
import re
import subprocess

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]

def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    return h.hexdigest()

paths={ROOT/p for p in json.loads((OUT/'prepared_manifest.json').read_text())}
paths.update(ROOT/'hardware/rtl'/p for p in [
    'diana_inference/tb/check_controller.py',
    'diana_crossbar/tb/check_read_path.py',
    'diana_crossbar/tb/check_logical_inference.py'])
for pattern in ['*.py','*.tcl','*.ys','*.json','*.csv','*.log','*.vhd','*.v','*.odb','*.spice','*.inc','README.md',
                'active/*.spice','idle/*.spice','active/analogue.csv','idle/analogue.csv',
                'active/activity.vcd','idle/activity.vcd','active/trace.csv','idle/trace.csv',
                'active/bridge_manifest.json','idle/bridge_manifest.json',
                'active/verilator_shim.cpp','idle/verilator_shim.cpp',
                'power_hd_*_placed/*.csv','power_hd_*_placed/*.vcd','power_hd_*_placed/*.log',
                'refined/*.csv','refined/*.json','refined/*.spice','refined/*.log']:
    paths.update(OUT.glob(pattern))
paths.discard(OUT/'final_manifest.json')
libroot=Path('/headless/pdk/share/pdk/sky130B/libs.ref/sky130_fd_sc_hd')
paths.update([libroot/'lib/sky130_fd_sc_hd__tt_025C_1v80.lib',
              libroot/'lef/sky130_fd_sc_hd.lef',libroot/'techlef/sky130_fd_sc_hd__nom.tlef',
              libroot/'verilog/primitives.v',libroot/'verilog/sky130_fd_sc_hd.v'])
pending=[Path(p) for p in re.findall(r'^\.include\s+(\S+)',(OUT/'analogue.inc').read_text(),re.M)]
while pending:
    p=pending.pop()
    if p in paths:continue
    paths.add(p)
    for token in re.findall(r'^\s*\.include\s+[\"\']?([^\s\"\']+)',p.read_text(),re.M|re.I):
        q=Path(token)
        if not q.is_absolute():q=p.parent/q
        pending.append(q)
versions={}
for name,args in {'yosys':['yosys','-V'],'ghdl':['ghdl','--version'],
                  'verilator':['verilator','--version'],'ngspice':['ngspice','--version'],
                  'openroad':['openroad','-version'],'opensta':['sta','-version']}.items():
    r=subprocess.run(args,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    versions[name]={'exit_code':r.returncode,'output':r.stdout.strip()}
def key(p):
    try:return str(p.relative_to(ROOT))
    except ValueError:return str(p)
result=dict(image='sha256:7371bae55da486f492cc270ea6137c4fcf3b11971de7a4506a74f62be143537a',
            tools=versions,sha256={key(p):sha(p) for p in sorted(paths) if p.is_file()})
(OUT/'final_manifest.json').write_text(json.dumps(result,indent=2)+'\n')
print(f'Captured {len(result["sha256"])} hashes and {len(versions)} tool versions.')
