#!/usr/bin/env python3
"""Replay the nominal scan and isolated comparator fixtures into a new build folder."""
from pathlib import Path
import argparse,hashlib,json,re,subprocess
import numpy as np
ROOT=Path(__file__).resolve().parents[3]
DATA=ROOT/'results/spice/sky130_8x16/readout_characterisation'

def integrate(t,y,a,b):
 m=(t>a)&(t<b)
 return float(np.trapezoid(np.r_[np.interp(a,t,y),y[m],np.interp(b,t,y)],np.r_[a,t[m],b]))

def crossing(t,v,at,end,level,rising):
 m=(t>=at)&(t<=end);tt=t[m];vv=v[m]
 good=vv>=level if rising else vv<=level
 if not good[-1]:return None
 bad=np.flatnonzero(~good)
 if not len(bad):return float(tt[0]-at)
 i=int(bad[-1])+1
 return float(tt[i-1]+(level-vv[i-1])*(tt[i]-tt[i-1])/(vv[i]-vv[i-1])-at)

def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--name',default='readout_characterisation')
 p.add_argument('--only',choices=['all','isolated','array'],default='all')
 a=p.parse_args()
 assert a.name and Path(a.name).name==a.name and a.name not in ['.','..']
 out=ROOT/'build'/a.name;out.mkdir(parents=True,exist_ok=False)
 jobs=[]
 if a.only in ['all','isolated']:
  jobs.extend((f'isolated_{c}',DATA/c/'isolated.spice') for c in ['tt','ss','ff'])
 if a.only in ['all','array']:
  jobs.extend((f'array_step{s}',DATA/'array'/f'array_step{s}.spice') for s in ['5','2.5'])
 matrix=np.array(json.loads((ROOT/'models/simscape/sky130_localisation_matrix.json').read_text())['binary_columns'])
 results={}
 for name,src in jobs:
  text=src.read_text()
  # Only machine paths change; components, sources and solver settings stay fixed.
  text=re.sub(r'^\.include .*model_2cd0341aadddd2e2.spice$',f'.include {DATA}/array/model_2cd0341aadddd2e2.spice',text,flags=re.M)
  text=re.sub(r'^(wrdata) \S+',lambda m:m[1]+' '+str(out/(name+'.csv')),text,flags=re.M)
  deck=out/(name+'.spice');deck.write_text(text)
  subprocess.run(['ngspice','-b','-o',str(out/(name+'.log')),str(deck)],check=True,cwd=out)
  csv=out/(name+'.csv');names=csv.open().readline().split();values=np.loadtxt(csv,skiprows=1)
  x={n.lower():values[:,i] for i,n in enumerate(names)};t=values[:,0]
  if name.startswith('isolated'):
   rows=[];corner=name.split('_')[-1]
   for input_name in ['margin18m','cell250m']:
    for load in [5,50]:
     ident=f'{input_name}_{load}_lv18_cc50'
     v=x[f'v(out_{ident})'];i=x[f'i(vdd_{ident})']
     rise=crossing(t,v,2e-6+.5e-9,3.9e-6,1.62,True)
     fall=crossing(t,v,4e-6+1.5e-9,5.9e-6,.18,False)
     assert rise is not None and fall is not None,(name,ident)
     rows.append(dict(input=input_name,load_fF=load,rise_valid_ns=rise*1e9,fall_valid_ns=fall*1e9,
                      mean_power_uW=integrate(t,-1.8*i,2e-6,6e-6)/4e-6*1e6))
   results[name]=rows
  else:
   sense=np.column_stack([x[f'v(sense{c})'] for c in range(16)]);rows=[]
   for r in range(8):
    start=4e-6+r*6e-6;end=start+4e-6;m=(t>=start)&(t<=end-1e-12)
    good=np.where(matrix[r],sense[m]>=1.62,sense[m]<=.18).all(axis=1)
    bad=np.flatnonzero(~good);j=int(bad[-1])+1 if len(bad) else 0
    assert j<len(good) and good[-1]
    ready=(t[m][j]-start)*1e9
    for at in [start+3e-6-5e-9,start+3e-6,start+3e-6+5e-9]:
     v=np.array([np.interp(at,t,sense[:,c]) for c in range(16)])
     assert np.where(matrix[r],v>=1.62,v<=.18).all()
    rows.append(dict(row=r,ready_ns=ready))
   results[name]=dict(rows=rows,decisions=128,aperture_checks=384,
      amplifier_energy_nJ=integrate(t,-1.8*x['i(vamp)'],4e-6,52e-6)*1e9,
      analogue_rail_energy_nJ=integrate(t,-3.3*x['i(vdd)']-1.8*x['i(vamp)'],4e-6,52e-6)*1e9)
  (out/'results.json').write_text(json.dumps(results,indent=2)+'\n')
 manifest={str(src.relative_to(ROOT)):hashlib.sha256(src.read_bytes()).hexdigest() for _,src in jobs}
 manifest['model_sha256']=hashlib.sha256((DATA/'array/model_2cd0341aadddd2e2.spice').read_bytes()).hexdigest()
 (out/'source_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
 print(json.dumps(results,indent=2))
if __name__=='__main__':main()
