#!/usr/bin/env python3
"""Exploratory M6/M7-only sizing; accepted schematics/evidence stay unchanged."""
from pathlib import Path
import argparse, hashlib, json, re, sys
import numpy as np
ROOT=Path(__file__).resolve().parents[3]
HW=ROOT/'hardware/analog/sky130_8x16'
sys.path.insert(0,str(HW))
import verify_operations as ops
sys.path.insert(0,str(ROOT/'verification/spice/readout_low_voltage'))
from compare import crossing
# compare imports historical fixtures: restore the current source explicitly.
ops.NATIVE=(HW/'netlist/tb_read.spice').read_text()
ops.AUDIT=json.loads((HW/'source_audit.json').read_text())
ops.BLOCKS=re.findall(r'^\.subckt\b.*?^\.ends[^\n]*',ops.NATIVE,re.M|re.S|re.I)
ops.MODEL=HW/'behavioural_models.spice'
PDK=Path('/headless/pdk/share/pdk/sky130B/libs.ref')
FIX=ROOT/'results/spice/sky130_8x16/readout_50mhz_20261202/read_fixtures'

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def sized(amp,m):
    for name in ['XM6','XM7']:
        amp,n=re.subn(rf'(^\s*{name}\s+[^\n]*?\bm=)\d+\b',lambda q:q[1]+str(m),amp,flags=re.M|re.I)
        assert n==1,(name,n)
    return amp

def pdk(corner,temp):
    s=(HW/'pdk_models.spice').read_text().replace('__tt.corner',f'__{corner}.corner').replace('.temp 26.85',f'.temp {temp}')
    s+='.param sky130_fd_pr__pfet_01v8_hvt__dlc_rotweak=0\n'
    for suf in [f'{corner}.corner','mismatch.corner']:
        s+=f'.include {PDK}/sky130_fd_pr/spice/sky130_fd_pr__pfet_01v8_hvt__{suf}.spice\n'
    lib=PDK/'sky130_fd_sc_hd/spice/sky130_fd_sc_hd.spice'
    inv=re.search(r'^\.subckt sky130_fd_sc_hd__inv_1\s.*?^\.ends[^\n]*',lib.read_text(),re.M|re.S|re.I)[0]
    return s+'\n'+inv+'\n'

def load(ident,node,rail,cap):
    # One physical standard-cell inverter input plus stated extra wiring/load C.
    return f'XRX{ident} {node} 0 0 {rail} {rail} RX{ident} sky130_fd_sc_hd__inv_1\nCL{ident} {node} 0 {cap}f\nCRX{ident} RX{ident} 0 5f\n'

def integral(t,v,a,b):
    tt=np.r_[a,t[(t>a)&(t<b)],b]
    return float(np.trapezoid(np.interp(tt,t,v),tt))

def isolated(a):
    body=pdk(a.corner,a.temperature)
    amp=(HW/'opamp1v8.spice').read_text()
    vectors=[]; cases=[]
    for m in a.multiplicities:
        body+=sized(amp,m).replace('opamp1v8',f'amp{m}')
    for margin,lo,hi in [('18m',.002,.038),('cell',.002,.250)]:
        body+=f'VR{margin} REF{margin} 0 .020\nVI{margin} IN{margin} 0 PULSE({lo} {hi} 2u 1n 1n 2u 4u)\n'
        for cap in a.loads:
            for m in a.multiplicities:
                ident=f'{margin}_c{cap}_m{m}'
                body+=f'VD{ident} VD{ident} 0 1.8\nXA{ident} IN{margin} REF{margin} O{ident} VD{ident} 0 amp{m}\n'
                body+=load(ident,'O'+ident,'VD'+ident,cap)
                vv=f'v(O{ident})'; ii=f'i(VD{ident})';rr=f'v(RX{ident})'
                vectors +=[vv,ii,rr];cases.append((ident,margin,cap,m,vv,ii,rr))
    x=ops.execute('isolated',body,vectors,9e-6,a.step_ns*1e-9)
    rows=[];t=x['time']
    for ident,margin,cap,m,v,i,rx in cases:
        rise=crossing(t,x[v],2.0005e-6,3.99e-6,1.62,True)
        fall=crossing(t,x[v],4.0015e-6,5.99e-6,.18,False)
        rxrise=crossing(t,x[rx],4.0015e-6,5.99e-6,1.62,True)
        rxfall=crossing(t,x[rx],2.0005e-6,3.99e-6,.18,False)
        lo=x[v][(t>=5e-6)&(t<=5.9e-6)];hi=x[v][(t>=3e-6)&(t<=3.9e-6)]
        rows.append(dict(m=m,load_fF=cap,input=margin,passed=all(q is not None for q in [rise,fall,rxrise,rxfall]),
          rise_ns=None if rise is None else rise*1e9,fall_ns=None if fall is None else fall*1e9,
          low_max_V=float(lo.max()),high_min_V=float(hi.min()),
          comparator_plus_receiver_uW=integral(t,-1.8*x[i],2e-6,6e-6)/4e-6*1e6))
    return dict(cases=rows,passed=all(r['passed'] for r in rows))

def array(a):
    source=FIX/(a.fixture+'.spice'); ref=json.loads(source.with_suffix('.results.json').read_text())
    body=source.read_text().split('.control')[0]
    # Frozen fixture contributes actual RTL commands and initial cell states.
    # Replace only PDK headers, portable model path and output-device m.
    cut=body.index('.subckt SKY130_8x16')
    body=pdk(a.corner,a.temperature)+f'.include {ops.MODEL}\n'+body[cut:]
    amp=re.search(r'^\.subckt opamp1v8\b.*?^\.ends[^\n]*',body,re.M|re.S|re.I)[0]
    body=body.replace(amp,sized(amp,a.multiplicities[0]))
    for c in range(16):body+=load(str(c),f'SENSE{c}','VREAD',a.loads[0])
    vectors=['i(VREAD)','i(VDD)','v(XDUT.REF)']
    for c in range(16):vectors +=[f'v(SENSE{c})',f'v(RX{c})',f'v(READ{c})',f'v(XDUT.BL{c})']
    vectors +=[f'v(EXC{c})' for c in range(8)]+[f'v(INH{c})' for c in range(8)]
    states=[f'v(XDUT.XARRAY.XR{r}C{c}.XMEM.lf)' for r in range(8) for c in range(16)]
    vectors+=states
    trace=np.genfromtxt(FIX/'array_trace.csv',delimiter=',',names=True)
    stop=float(trace['time_ns'][-1]*1e-9+1e-6)
    x=ops.execute('array',body,vectors,stop,a.step_ns*1e-9);t=x['time'];rows=[]
    for o in ref['observations']:
        consume=o['consume_time_s'];start=o['read_start_s'];end=o['checked_through_row_or_bias_off_s']
        checks=np.r_[consume-10e-9,consume,consume+10e-9,t[(t>consume)&(t<end)]]
        raw=np.array([np.interp(checks,t,x[f'v(SENSE{c})']) for c in range(16)]).T
        rx=np.array([np.interp(checks,t,x[f'v(RX{c})']) for c in range(16)]).T
        expected=np.array(o['expected'],dtype=bool)
        good=np.where(expected,raw>=1.62,raw<=.18)
        rxgood=np.where(expected,rx<=.18,rx>=1.62)
        mapped=all(round(ops.sample(x,consume,f'v(EXC{j})'))==expected[2*j] and round(ops.sample(x,consume,f'v(INH{j})'))==expected[2*j+1] for j in range(8))
        idx=(t>=start)&(t<=consume)
        vv=np.array([x[f'v(SENSE{c})'][idx] for c in range(16)]).T
        valid=np.where(expected,vv>=1.62,vv<=.18).all(axis=1)
        bad=np.flatnonzero(~valid);first=int(bad[-1])+1 if len(bad) else 0
        ready=float(t[idx][first]-start)*1e9 if first<len(valid) else None
        at=np.array([ops.sample(x,consume,f'v(SENSE{c})') for c in range(16)])
        rows.append(dict(row=o['row'],passed=bool(good.all() and rxgood.all() and mapped),ready_ns=ready,
          high_min_V=float(at[expected].min()) if expected.any() else None,
          low_max_V=float(at[~expected].max()) if (~expected).any() else None))
    drift=max(float(abs(x[k]-x[k][0]).max()) for k in states)
    begin=ref['observations'][0]['read_start_s'];end=ref['observations'][-1]['checked_through_row_or_bias_off_s']
    power=integral(t,-1.8*x['i(VREAD)'],begin,end)/(end-begin)*1e3
    return dict(fixture=a.fixture,m=a.multiplicities[0],load_fF=a.loads[0],passed=all(o['passed'] for o in rows) and drift<1e-4,
       decisions=16*len(rows),rows=rows,worst_ready_ns=max((o['ready_ns'] or 1e99) for o in rows),
       comparator_bank_plus_receivers_mW=power,max_filament_drift_nm=drift,fixture_sha256=sha(source))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode',choices=['isolated','array']);p.add_argument('--out',type=Path,required=True)
    p.add_argument('--multiplicities',type=int,nargs='+',default=[1,2,3,5,10]);p.add_argument('--loads',type=int,nargs='+',default=[5,50,200])
    p.add_argument('--corner',default='tt',choices=['tt','ss','ff','sf','fs']);p.add_argument('--temperature',type=float,default=26.85)
    p.add_argument('--step-ns',type=float,default=1);p.add_argument('--fixture',default='rtl_read_localisation_tt_26p85_step20')
    a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True);ops.OUT=a.out
    if a.mode=='array':assert len(a.multiplicities)==len(a.loads)==1
    source_hashes={str(q.relative_to(ROOT)):sha(q) for q in [Path(__file__),HW/'opamp1v8.spice',HW/'netlist/tb_read.spice',HW/'behavioural_models.spice',HW/'pdk_models.spice',HW/'verify_operations.py',ROOT/'verification/spice/readout_low_voltage/compare.py']}
    result=isolated(a) if a.mode=='isolated' else array(a)
    result.update(mode=a.mode,corner=a.corner,temperature_C=a.temperature,step_ns=a.step_ns,
       sources=source_hashes,
       receiver_library_sha256=sha(PDK/'sky130_fd_sc_hd/spice/sky130_fd_sc_hd.spice'),
       scope='Exploratory schematic-level native SPICE. M6/M7 multiplicities only; unchanged 50 fF compensation and bias. One SKY130 HD inv_1 receiver plus extra stated capacitance; receiver output 5 fF. No extracted routing, mismatch/noise yield or production update.')
    (a.out/'results.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result),flush=True)
if __name__=='__main__':main()
