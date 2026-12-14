#!/usr/bin/env python3
"""Recheck retained baseline voltages, energy windows and exact input hashes."""
from pathlib import Path
import argparse,csv,gzip,hashlib,json
import numpy as np
ROOT=Path(__file__).resolve().parents[3]
D=ROOT/'results/spice/sky130_8x16/readout_m1_20261214'
def integrate(t,y,a,b):
 mask=(t>a)&(t<b)
 return float(np.trapezoid(np.r_[np.interp(a,t,y),y[mask],np.interp(b,t,y)],np.r_[a,t[mask],b]))
def main():
 global D
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--evidence-dir',type=Path,default=D)
 p.add_argument('--check-current-sources',action='store_true',help='Also require current analogue source hashes to match the saved circuit.')
 args=p.parse_args()
 D=args.evidence_dir.resolve()
 manifest=json.loads((D/'promotion_manifest.json').read_text())
 for rel,digest in manifest['retained_sha256'].items():
  assert hashlib.sha256((D/rel).read_bytes()).hexdigest()==digest,rel
 sm=json.loads((D/'source_manifest.json').read_text())
 for name,digest in sm['source_sha256'].items():
  if args.check_current_sources or name.startswith('hardware/rtl/') or name.startswith('models/'):
   assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,f'Stale source/checkpoint: {name}'
 for name,digest in sm['checkpoint_sha256'].items():
  with gzip.open(D/(name+'.gz'),'rb') as f:assert hashlib.sha256(f.read()).hexdigest()==digest,name
 fixture_data=np.load(D/'read_fixtures/trace_channels.npz')
 prov=json.loads((D/'read_fixtures/sources.json').read_text())
 count=0;worst=0
 for key,case in prov['cases'].items():
  values=fixture_data[key];x={n:values[:,i] for i,n in enumerate(prov['channels'])};t=x['time']
  for o in case['result']['observations']:
   start=o['read_start_s'];at=o['consume_time_s'];end=o['checked_through_row_or_bias_off_s']
   checks=np.r_[at-10e-9,at,at+10e-9,t[(t>at)&(t<end)]]
   for c,b in enumerate(o['expected']):
    v=np.interp(checks,t,x[f'v(SENSE{c})']);assert (v>=1.62).all() if b else (v<=.18).all(),(key,c)
    assert round(np.interp(at,t,x[f'v(READ{c})']))==b
    margin=(np.interp(at,t,x[f'v(XDUT.BL{c})'])-np.interp(at,t,x['v(XDUT.REF)']))*(1 if b else -1)
    assert margin>0
    count+=1
   worst=max(worst,o['latest_all_raw_valid_after_read_start_s'])
 assert count==1280 and worst<3e-6
 result=json.loads((D/'results.json').read_text());probes=json.loads((D/'probes.json').read_text())
 trace=list(csv.DictReader((D/'active/trace.csv').open()));matrix=json.loads((ROOT/'models/simscape/sky130_localisation_matrix.json').read_text())['binary_columns']
 analog={}
 for mode in ['active','idle']:
  a=np.load(D/mode/'energy_channels.npz');t=a['time'];keys=json.loads(str(a['keys'])) if a['keys'].ndim==0 else a['keys'].tolist();values=a['values'];x={k:values[:,i] for i,k in enumerate(keys)}
  power=-3.3*x['i(VDD)']-1.8*x['i(VREAD)']
  for d in probes['drivers']:power-=x[d['voltage']]*x[d['current']]
  energy=integrate(t,power,0,200e-6)*1e9
  np.testing.assert_allclose(energy,result['whole_200us'][mode]['total_nJ'],rtol=1e-12)
  analog[mode]=(t,x,power)
 t,x,power=analog['active'];checks=0
 for row in trace:
  if int(row['valid']):
   at=(int(row['time_ns'])-1)*1e-9
   for c,b in enumerate(matrix[int(row['row'])]):
    v=np.interp([at-10e-9,at,at+10e-9],t,x[f'v(SENSE{c})'])
    assert (v>=1.62).all() if b else (v<=.18).all()
    checks+=3
 assert checks==768
 rows=list(csv.DictReader((D/'row_energy.csv').open()))
 for row in rows:
  start=float(row['start_us'])*1e-6
  for prefix,duration in [('active4us',4e-6),('service6p04us',6.04e-6)]:
   np.testing.assert_allclose(integrate(t,power,start,start+duration)*1e9,float(row[prefix+'_analogue_nJ']),rtol=1e-11)
 print(json.dumps(dict(passed=True,fixture_decisions=count,worst_fixture_ready_ns=worst*1e9,pilot_voltage_checks=checks,combined_pilot_nJ=result['whole_200us']['active']['combined_nJ'],mean_slot_nJ=result['mean_per_read_windows']['service6p04us_combined_nJ']),indent=2))
if __name__=='__main__':main()
