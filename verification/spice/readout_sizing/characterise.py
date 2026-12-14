#!/usr/bin/env python3
"""Match the original unloaded-receiver isolated and 48 us scan boundaries at m=1."""
from pathlib import Path
import argparse,json,re
import numpy as np
import run as sizing
ops=sizing.ops;ROOT=sizing.ROOT;HW=sizing.HW

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('mode',choices=['isolated','scan']);p.add_argument('--out',type=Path,required=True);p.add_argument('--step-ns',type=float,default=5)
 a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True);ops.OUT=a.out
 if a.mode=='isolated':
  body=sizing.pdk('tt',26.85)+sizing.sized((HW/'opamp1v8.spice').read_text(),1)
  body+='VDD VDD 0 1.8\nVREF REF 0 .020\nVIN IN 0 PULSE(.002 .038 2u 1n 1n 2u 4u)\nXA IN REF OUT VDD 0 opamp1v8\nCL OUT 0 50f\n'
  x=ops.execute('isolated',body,['v(OUT)','i(VDD)'],9e-6,a.step_ns*1e-9)
  rise=sizing.crossing(x['time'],x['v(OUT)'],2.0005e-6,3.99e-6,1.62,True)
  fall=sizing.crossing(x['time'],x['v(OUT)'],4.0015e-6,5.99e-6,.18,False)
  result=dict(rise_ns=rise*1e9,fall_ns=fall*1e9,mean_power_uW=sizing.integral(x['time'],-1.8*x['i(VDD)'],2e-6,6e-6)/4e-6*1e6,passed=rise is not None and fall is not None)
 else:
  from verify_rtl_read import edge_wave
  matrix=np.array(json.loads((ROOT/'models/simscape/sky130_localisation_matrix.json').read_text())['binary_columns'])
  body=ops.library(np.where(matrix,4.9,3.3))
  amp=re.search(r'^\.subckt opamp1v8\b.*?^\.ends[^\n]*',body,re.M|re.S|re.I)[0]
  body=body.replace(amp,sizing.sized(amp,1))
  starts=np.array([4e-6+r*6e-6 for r in range(8)])
  times=np.r_[0,1e-6,np.column_stack([starts,starts+4e-6]).ravel(),54e-6]
  masks=np.r_[0,0,np.column_stack([1<<np.arange(8),np.zeros(8,dtype=int)]).ravel(),0].astype(int)
  body+='VDD VDD 0 3.3\nVREAD VREAD 0 1.8\nVFORWARD FORWARD 0 1\nVWL WL 0 '+edge_wave(np.array([0,1e-6]),np.array([0,.5]))+'\n'
  for r in range(8):body+=f'VSL{r} SL{r} 0 '+edge_wave(times,(masks>>r)&1)+'\n'
  for c in range(16):body+=f'VEN{c} EN{c} 0 '+edge_wave(np.array([0,1e-6]),np.array([0,1]))+'\n'
  body+='XDUT '+' '.join('0' if q=='VSS' else q for q in ops.AUDIT['units']['SKY130_8x16']['ports'])+' SKY130_8x16\n'
  vectors=['i(VDD)','i(VREAD)','v(XDUT.REF)']+[f'v(SENSE{c})' for c in range(16)]
  x=ops.execute('scan',body,vectors,54e-6,a.step_ns*1e-9);t=x['time'];rows=[]
  for r,start in enumerate(starts):
   idx=(t>=start)&(t<start+4e-6);vv=np.array([x[f'v(SENSE{c})'][idx] for c in range(16)]).T
   good=np.where(matrix[r],vv>=1.62,vv<=.18).all(axis=1);bad=np.flatnonzero(~good);first=int(bad[-1])+1 if len(bad) else 0
   checks=np.r_[start+3e-6-5e-9,start+3e-6,start+3e-6+5e-9]
   sampled=np.array([np.interp(checks,t,x[f'v(SENSE{c})']) for c in range(16)]).T
   rows.append(dict(row=r,ready_ns=float(t[idx][first]-start)*1e9 if first<len(good) else None,passed=bool(first<len(good) and np.where(matrix[r],sampled>=1.62,sampled<=.18).all())))
  ampE=sizing.integral(t,-1.8*x['i(VREAD)'],4e-6,52e-6)*1e9
  railE=ampE+sizing.integral(t,-3.3*x['i(VDD)'],4e-6,52e-6)*1e9
  result=dict(rows=rows,passed=all(q['passed'] for q in rows),worst_ready_ns=max(q['ready_ns'] for q in rows),amplifier_energy_nJ=ampE,amplifier_mean_power_mW=ampE/48,analogue_rail_energy_nJ=railE,analogue_rail_mean_power_mW=railE/48,decisions=128,aperture_checks=384)
 result.update(m=1,step_ns=a.step_ns,mode=a.mode,scope='Same historical characterisation stimulus and accounting boundary; current m=1 comparator. No physical output receiver on this boundary; separate loaded validation is retained.',sources={str(q.relative_to(ROOT)):sizing.sha(q) for q in [Path(__file__),Path(sizing.__file__),HW/'opamp1v8.spice',HW/'netlist/tb_read.spice']})
 (a.out/'results.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
