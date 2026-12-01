"""Eight-row native array replay with separate readout supply; test-only."""
from pathlib import Path
import hashlib
import json
import re
import sys
import numpy as np
from compare import OUT,ROOT,HW,pdk,amplifier,VARIANTS
sys.path.insert(0,str(HW))
import verify_operations as ops
from verify_rtl_read import edge_wave

def main():
    variant=sys.argv[1]
    step=float(sys.argv[2]) if len(sys.argv)>2 else 5.
    cfg={a:(b,c,d) for a,b,c,d in VARIANTS}[variant]
    vdd,scale,cc=cfg
    dest=OUT/f'array_{variant}';dest.mkdir(exist_ok=True);ops.OUT=dest
    matrix=json.loads((ROOT/'models/simscape/sky130_localisation_matrix.json').read_text())['binary_columns']
    text=ops.library(np.where(matrix,4.9,3.3))
    text=text.replace(f'.include {HW}/pdk_models.spice',pdk())
    old=re.search(r'^\.subckt opamp5v\b.*?^\.ends[^\n]*',text,re.M|re.S|re.I)
    text=text[:old.start()]+amplifier(variant,scale,cc)+text[old.end():]
    # A separate global amplifier rail, preserving all other 3.3 V devices.
    text=text.replace('XAMP BL REF SENSE VDD VSS opamp5v',f'XAMP BL REF SENSE VAMP VSS {variant}')
    text+='.global VAMP\nVAMP VAMP 0 '+str(vdd)+'\n'
    # Receiving thresholds are relative to the changed output supply.
    # READ/EXC/INH behavioural bridges retain their old rail; validate raw SENSE.
    starts=np.array([4e-6+r*6e-6 for r in range(8)])
    times=np.r_[0,1e-6,np.column_stack([starts,starts+4e-6]).ravel(),54e-6]
    masks=np.r_[0,0,np.column_stack([1<<np.arange(8),np.zeros(8,dtype=int)]).ravel(),0]
    text+='VDD VDD 0 3.3\nVFORWARD FORWARD 0 1\n'
    text+='VWL WL 0 '+edge_wave(np.array([0,1e-6]),np.array([0,.5]))+'\n'
    for r in range(8):text+=f'VSL{r} SL{r} 0 '+edge_wave(times,(masks.astype(int)>>r)&1)+'\n'
    for c in range(16):text+=f'VEN{c} EN{c} 0 '+edge_wave(np.array([0,1e-6]),np.array([0,1]))+'\n'
    ports=ops.AUDIT['units']['SKY130_8x16']['ports']
    text+='XDUT '+' '.join('0' if p=='VSS' else p for p in ports)+' SKY130_8x16\n'
    vectors=['i(VDD)','i(VAMP)','v(XDUT.REF)']
    vectors += [f'v(SENSE{c})' for c in range(16)]
    vectors += [f'v(XDUT.BL{c})' for c in range(16)]
    vectors += [f'v(XDUT.XARRAY.XR{r}C{c}.XMEM.lf)' for r in range(8) for c in range(16)]
    x=ops.execute(f'array_step{step:g}',text,vectors,54e-6,step*1e-9)
    t=x['time'];rows=[]
    for r,start in enumerate(starts):
        idx=np.flatnonzero((t>=start)&(t<=start+4e-6-1e-12))
        volts=np.array([x[f'v(SENSE{c})'][idx] for c in range(16)]).T
        good=np.where(matrix[r],volts>=.9*vdd,volts<=.1*vdd).all(axis=1)
        bad=np.flatnonzero(~good)
        first=int(bad[-1])+1 if len(bad) else 0
        ready=float(t[idx[first]]-start) if first<len(idx) else None
        checks=np.array([start+3e-6-5e-9,start+3e-6,start+3e-6+5e-9])
        sampled=np.array([np.interp(checks,t,x[f'v(SENSE{c})']) for c in range(16)]).T
        passed=bool(np.where(matrix[r],sampled>=.9*vdd,sampled<=.1*vdd).all() and good[-1])
        margins=[(np.interp(start+3e-6,t,x[f'v(XDUT.BL{c})'])-np.interp(start+3e-6,t,x['v(XDUT.REF)']))*(1 if matrix[r][c] else -1) for c in range(16)]
        rows.append(dict(row=r,ready_ns=None if ready is None else ready*1e9,
                         passed=passed,min_margin_mV=min(margins)*1e3))
    selected=(t>=4e-6)&(t<=52e-6)
    result=dict(variant=variant,amplifier_supply_V=vdd,other_supply_V=3.3,
        corner='tt',temperature_C=26.85,step_ns=step,cc_fF=cc*1e15,geometry_scale=scale,
        passed=all(r['passed'] for r in rows),rows=rows,
        worst_ready_ns=max(r['ready_ns'] for r in rows if r['ready_ns'] is not None),
        mean_ready_ns=float(np.mean([r['ready_ns'] for r in rows if r['ready_ns'] is not None])),
        amp_mean_power_mW=float(np.trapezoid(-vdd*x['i(VAMP)'][selected],t[selected])/(t[selected][-1]-t[selected][0])*1e3),
        supply_rail_mean_power_mW=float(np.trapezoid(-3.3*x['i(VDD)'][selected]-vdd*x['i(VAMP)'][selected],t[selected])/(t[selected][-1]-t[selected][0])*1e3),
        scope='Exploratory native array open-loop replay; existing 1 us driver filters and 0.5 V held bias; raw output decisions at supply-relative 10/90% limits; no changed RTL, no 1.8 V closed-loop validation or extracted layout; power is rails only, not complete system energy.')
    sources=[Path(__file__),Path(__file__).with_name('compare.py'),HW/'netlist/tb_read.spice',HW/'behavioural_models.spice']
    result['source_hashes']={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}
    (dest/f'results_step{step:g}.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2),flush=True)

if __name__=='__main__':main()
