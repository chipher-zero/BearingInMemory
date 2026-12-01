"""Recheck retained readout waveforms and energy without EDA tools."""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np

ROOT=Path(__file__).resolve().parents[3]

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def integrate(t,y,start,end):
    m=(t>start)&(t<end)
    return float(np.trapezoid(np.r_[np.interp(start,t,y),y[m],np.interp(end,t,y)],np.r_[start,t[m],end]))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--evidence',type=Path,default=ROOT/'results/spice/sky130_8x16/readout_1v8_20261201')
    p.add_argument('--output',type=Path,default=ROOT/'build/readout_low_voltage/saved_checks.json')
    args=p.parse_args();folder=args.evidence
    traces=json.loads((folder/'trace_manifest.json').read_text())
    energy=json.loads((folder/'energy_windows.json').read_text())
    matrix=np.array(json.loads((ROOT/'models/simscape/sky130_localisation_matrix.json').read_text())['binary_columns'])
    results={}
    for variant,vdd in [('hv33',3.3),('lv18_cc50',1.8)]:
        record=traces[variant];file=folder/record['retained'];assert sha(file)==record['sha256']
        z=np.load(file,allow_pickle=False);a=z['values'];names=z['columns'].tolist()
        assert names==record['columns'] and np.isfinite(a).all()
        t=a[:,0];assert np.all(np.diff(t)>0)
        x={k:a[:,i] for i,k in enumerate(names)}
        sense=np.column_stack([x[f'v(SENSE{c})'] for c in range(16)])
        saved=json.loads((folder/f'array_{variant}/results_step2.5.json').read_text())
        ready=[];apertures=0
        for r in range(8):
            start=4e-6+r*6e-6;end=start+4e-6
            m=(t>=start)&(t<=end-1e-12);tt=t[m];vv=sense[m]
            good=np.where(matrix[r],vv>=.9*vdd,vv<=.1*vdd).all(axis=1)
            bad=np.flatnonzero(~good);i=int(bad[-1])+1 if len(bad) else 0
            assert i<len(tt)
            elapsed=(tt[i]-start)*1e9
            assert elapsed<2995 and abs(elapsed-saved['rows'][r]['ready_ns'])<1e-6
            ready.append(elapsed)
            for at in [start+3e-6-5e-9,start+3e-6,start+3e-6+5e-9]:
                v=np.array([np.interp(at,t,sense[:,c]) for c in range(16)])
                assert np.where(matrix[r],v>=.9*vdd,v<=.1*vdd).all()
                apertures+=16
        eamp=integrate(t,-vdd*x['i(VAMP)'],4e-6,52e-6)*1e9
        erail=integrate(t,-3.3*x['i(VDD)']-vdd*x['i(VAMP)'],4e-6,52e-6)*1e9
        assert abs(eamp-energy[variant]['amplifier_energy_nJ'])<1e-8
        assert abs(erail-energy[variant]['analogue_rail_energy_nJ'])<1e-8
        results[variant]=dict(decisions=128,voltage_aperture_checks=apertures,worst_ready_ns=max(ready),
                              amplifier_energy_nJ=eamp,analogue_rail_energy_nJ=erail,passed=True)
    for corner in ['tt','ss','ff']:
        r=json.loads((folder/corner/'summary_step0.5.json').read_text())
        for x in r:
            if x['variant']=='lv18_cc50':assert x['rise_valid_ns'] is not None and x['fall_valid_ns'] is not None
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(results,indent=2)+'\n')
    print(json.dumps(results,indent=2))

if __name__=='__main__':main()
