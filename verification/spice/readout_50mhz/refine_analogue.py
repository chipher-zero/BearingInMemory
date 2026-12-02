"""Independent 10 ns native-SPICE replay of the verified control schedule."""
from pathlib import Path
import json
import sys
import numpy as np

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
sys.path.insert(0,str(ROOT/'hardware/analog/sky130_8x16'))
import verify_operations as ops
from verify_rtl_read import edge_wave


def main():
    dest=OUT/'refined';dest.mkdir(exist_ok=True);ops.OUT=dest
    trace=np.genfromtxt(OUT/'active/trace.csv',delimiter=',',names=True,usecols=(0,2,3,4),dtype=np.int64,encoding='utf8')
    times=(trace['time_ns'].astype(float)-1)*1e-9+1e-12
    # Include startup values and only use transitions of recorded controls.
    times=np.r_[0,times]
    def values(field):return np.r_[0,trace[field].astype(int)]
    body=(OUT/'analogue.inc').read_text().split('ASENSE ')[0]
    body+='VWL WL 0 '+edge_wave(times,.5*values('bias'))+'\n'
    body+='VFORWARD FORWARD 0 '+ops.pwl([(0,0),(1e-12,0),(100e-9+1e-12,1)])+'\n'
    for r in range(8):body+=f'VSL{r} SL{r} 0 '+edge_wave(times,(values('rows')>>r)&1)+'\n'
    for c in range(16):body+=f'VEN{c} EN{c} 0 '+edge_wave(times,(values('columns')>>c)&1)+'\n'
    probes=json.loads((OUT/'probes.json').read_text())
    vectors=['v(WL)','i(VDD)','i(VREAD)']
    for d in probes['drivers']:vectors += [d['voltage'],d['current']]
    vectors += [f'v(SENSE{c})' for c in range(16)]
    x=ops.execute('read_energy_step10',body,vectors,130e-6,10e-9)
    (dest/'vectors.json').write_text(json.dumps(vectors,indent=2)+'\n')
    print('Completed independent native-SPICE refinement.',flush=True)


if __name__=='__main__':main()
