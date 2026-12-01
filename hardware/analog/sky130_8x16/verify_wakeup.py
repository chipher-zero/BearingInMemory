#!/usr/bin/env python3
"""Historical supply-reconnection experiment for the archived 3.3 V comparator.

Both VDD and VSS disconnect. No latch, sample/hold, bias modification or
output reset is added. Finite off resistance regularizes floating supplies;
rail capacitance, output load and prior state are explicit fixture parameters.
Run in the existing local IIC-OSIC image using run_eda.sh.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re
import numpy as np
import verify_operations as ops

HERE=Path(__file__).resolve().parent
OUT=HERE.parents[2]/'build/sky130_operations/drive16_ref20mV/wakeup'
OUT.mkdir(parents=True,exist_ok=True)
ops.OUT=OUT
HIST=HERE.parents[2]/'verification/spice/readout_low_voltage/historical_3v3'
AMP=(HIST/'opamp5v.spice').read_text()
PDK=(HIST/'pdk_models.spice').read_text()
ops.NATIVE=(HIST/'tb_read.spice').read_text()
ops.BLOCKS=re.findall(r'^\.subckt\b.*?^\.ends[^\n]*',ops.NATIVE,re.M|re.S|re.I)
ops.AUDIT=json.loads((HIST/'source_audit.json').read_text())
ops.MODEL=HIST/'behavioural_models.spice'
_original_vectors=ops.array_vectors
ops.array_vectors=lambda *a,**k:[v for v in _original_vectors(*a,**k) if v!='i(VREAD)']
HRS=.001901631
LRS=.110008
REF=.020


def valid_time(t,out,vp,vn,start,end,supply,bit):
    """First rail-qualified valid logic level that remains valid to end.

    Return a conservative saved-sample bound, never a threshold interpolation
    that could understate the measured delay. At least 5 us of validation.
    """
    ii=np.flatnonzero((t>=start)&(t<=end))
    good=(abs(vp[ii]-supply)<=.01*supply)&(abs(vn[ii])<=.01*supply)
    good &= (out[ii]>=.9*supply) if bit else (out[ii]<=.1*supply)
    # Also reject outputs beyond the opposite supply by >1%.
    good &= (out[ii]>=-.01*supply)&(out[ii]<=1.01*supply)
    bad=np.flatnonzero(~good)
    pos=bad[-1]+1 if len(bad) else 0
    if pos>=len(ii) or end-t[ii[pos]]<5e-6:return None
    return float(t[ii[pos]]-start)


def fixture(history='cold',off_us=100,cap_pf=0,load_pf=0,ron=1,roff=1e12,
            corner='tt',temperature=26.85,supply=3.3,gmin=1e-12,step_ns=10,
            stagger_ns=0):
    # Initial fully discharged case uses UIC with explicit physical node ICs.
    # Retained cases first establish an actual powered operating point.
    cold=history=='cold'
    initial_end=5e-6;off_start=initial_end+50e-9
    on_start=initial_end+off_us*1e-6
    rise=100e-9;on_time=on_start
    stop=on_time+30e-6
    suffix=f'{history}_off{off_us:g}_cap{cap_pf:g}_load{load_pf:g}_ron{ron:g}_roff{roff:.0e}_{corner}_{temperature:g}_{supply:g}_gmin{gmin:.0e}_step{step_ns:g}_skew{stagger_ns:g}'
    name='wake_smooth_'+suffix.replace('-','n').replace('.','p').replace('+','')
    body=PDK.replace('__tt.corner','__'+corner+'.corner').replace('.temp 26.85',f'.temp {temperature}')
    body+=f'\n.option gmin={gmin:g}\n'+AMP+'\n'
    # Smooth finite conductance edge avoids the ill-conditioned discontinuity
    # of closing two ideal SW elements into retained MOS capacitor charge.
    # 0->1 enable has zero first/second derivative at either endpoint.
    body+=f'.func plug(u) {{1/{roff:g}+(1/{ron:g}-1/{roff:g})*u*u*u*(10-15*u+6*u*u)}}\n'
    if cold:controls=[(0,0),(on_start,0),(on_start+rise,1)]
    else:controls=[(0,1),(initial_end,1),(initial_end+rise,0),(on_start,0),(on_start+rise,1)]
    body+='VCONNECT CONNECT 0 '+ops.pwl(controls)+'\n'
    lower=[(max(0,t+stagger_ns*1e-9),v) for t,v in controls]
    if lower[0][0]>0:lower.insert(0,(0,controls[0][1]))
    body+='VCONNECTN CONNECTN 0 '+ops.pwl(lower)+'\n'
    vectors=['v(CONNECT)','v(CONNECTN)'];channels=[]
    for bit,vin in [(0,HRS),(1,LRS)]:
        tag=f'C{bit}'
        body+=f'VDD{tag} SUP{tag} 0 {supply:g}\n'
        body+=f'BHI{tag} SUP{tag} VP{tag} I=V(SUP{tag},VP{tag})*plug(V(CONNECT))\n'
        body+=f'BLO{tag} VN{tag} 0 I=V(VN{tag})*plug(V(CONNECTN))\n'
        body+=f'VR{tag} REF{tag} 0 {REF:g}\n'
        initial=vin if history in ['cold','same'] else (LRS if bit==0 else HRS)
        # A wrong prior decision must be reversed after reconnection.
        body+=f'VI{tag} IN{tag} 0 '+ops.pwl([(0,initial),(off_start+1e-6,initial),(off_start+1.1e-6,vin)])+'\n'
        body+=f'X{tag} IN{tag} REF{tag} OUT{tag} VP{tag} VN{tag} opamp5v\n'
        if cap_pf:
            # Extra local supply decoupling, across the two floating rails.
            body+=f'CRAIL{tag} VP{tag} VN{tag} {cap_pf:g}p IC=0\n'
        if load_pf:body+=f'CLOAD{tag} OUT{tag} 0 {load_pf:g}p IC=0\n'
        if cold:
            nodes=[f'VP{tag}',f'VN{tag}',f'OUT{tag}']+[f'X{tag}.{n}' for n in ['N1','N2','TAIL','BIAS']]
            body+='.ic '+' '.join(f'V({n})=0' for n in nodes)+'\n'
        keys=[f'v(VP{tag})',f'v(VN{tag})',f'v(OUT{tag})',f'v(IN{tag})',
              f'v(X{tag}.BIAS)',f'v(X{tag}.N2)',f'i(VDD{tag})']
        vectors+=keys;channels.append((bit,tag,keys))
    command=f'tran {step_ns*1e-9:.12g} {stop:.12g} 0 {step_ns*1e-9:.12g}'+(' uic' if cold else '')
    x=ops.execute(name,body,vectors,stop,step_ns*1e-9,analysis=command)
    assert x['time'][-1]>=stop-1e-14
    results=[]
    for bit,tag,keys in channels:
        vp,vn,out,iv,bias,n2,current=[x[k] for k in keys]
        ready=valid_time(x['time'],out,vp,vn,on_time,stop,supply,bit)
        rail_ready=valid_time(x['time'],np.zeros_like(out),vp,vn,on_time,stop,supply,0)
        last=np.flatnonzero(x['time']<on_time)[-1]
        ii=(x['time']>=on_time)&(x['time']<=stop)
        power=-supply*current
        e=float(np.trapezoid(power[ii],x['time'][ii]))
        results.append(dict(bit=bit,input_V=HRS if bit==0 else LRS,
            reference_V=REF,ready_s=ready,rail_ready_s=rail_ready,
            rail_before_V=[float(vp[last]),float(vn[last])],
            output_before_V=float(out[last]),final_output_V=float(out[-1]),
            max_output_V=float(out[ii].max()),min_output_V=float(out[ii].min()),
            energy_first_30us_J=e,final_supply_current_A=float(-np.mean(current[x['time']>stop-5e-6])),
            passed=ready is not None))
    result=dict(name=name,history=history,off_us=off_us,extra_rail_cap_pF=cap_pf,
        output_load_pF=load_pf,ron_ohm=ron,roff_ohm=roff,corner=corner,
        temperature_C=temperature,supply_V=supply,gmin_S=gmin,step_ns=step_ns,
        vss_skew_ns=stagger_ns,on_time_s=on_time,connection_edge_s=rise,stop_s=stop,channels=results,
        passed=all(r['passed'] for r in results))
    (OUT/(name+'.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({'name':name,'ready_us':[None if r['ready_s'] is None else r['ready_s']*1e6 for r in results],
        'pre_rails_V':[r['rail_before_V'] for r in results]}),flush=True)
    return result


def main():
    parser=argparse.ArgumentParser();parser.add_argument('suite',choices=['nominal','corners','sensitivity','array'])
    args=parser.parse_args();results=[]
    if args.suite=='nominal':
        for history in ['cold','same','opposite']:
            for cap in [0,10]:results.append(fixture(history=history,cap_pf=cap))
    elif args.suite=='corners':
        for corner in ['tt','ff','ss','fs','sf']:
            for temperature in [-40,26.85,85,125]:
                for cap in [0,10]:
                    results.append(fixture(history='opposite',cap_pf=cap,corner=corner,temperature=temperature))
    elif args.suite=='sensitivity':
        for history in ['cold','opposite']:
            for kwargs in [dict(step_ns=5),dict(roff=1e15,gmin=1e-14),dict(off_us=1000),
                           dict(load_pf=1),dict(cap_pf=100),dict(ron=100),dict(stagger_ns=100),dict(stagger_ns=-100)]:
                results.append(fixture(history=history,**kwargs))
    else:
        results.append(array_fixture())
    data=dict(suite=args.suite,source_opamp_sha256=hashlib.sha256(AMP.encode()).hexdigest(),
        boundary=results[0]['boundary'] if args.suite=='array' else 'Unchanged opamp; both supplies connected via smooth conductance edge (100 ns), finite off leakage; no latch/reset. Fixed read-level inputs, no array settling included.',
        passed=all(r['passed'] for r in results),observations=results)
    (OUT/(args.suite+'_results.json')).write_text(json.dumps(data,indent=2)+'\n')
    print(json.dumps({'suite':args.suite,'passed':data['passed'],'fixtures':len(results)}),flush=True)


def array_fixture():
    """All 16 comparators reconnect to the actual array/load/shared reference.

    Only their supply connections in a TEST COPY are redirected to two global
    floating rails. A different row is selected while they are off, so every
    channel must make the opposite decision on reconnect. No latch exists.
    """
    states=np.array([[4.9 if (r+c)%2==0 else 3.3 for c in range(16)] for r in range(8)])
    body=ops.library(states)
    body,count=re.subn(r'^(XAMP\s+BL\s+REF\s+SENSE)\s+VDD\s+VSS(\s+opamp5v)',
        r'\1 AMPP AMPN\2',body,flags=re.M|re.I)
    assert count==1
    body+='.global AMPP AMPN\nVAMPSUP AMPSUP 0 3.3\n'
    body+='.func plug(u) {1e-12+(1-1e-12)*u*u*u*(10-15*u+6*u*u)}\n'
    body+='BHI AMPSUP AMPP I=V(AMPSUP,AMPP)*plug(V(CONNECT))\n'
    body+='BLO AMPN 0 I=V(AMPN)*plug(V(CONNECT))\n'
    body+='CRAIL AMPP AMPN 160p\n'
    body+='VCONNECT CONNECT 0 '+ops.pwl([(0,1),(5e-6,1),(5.1e-6,0),(25e-6,0),(25.1e-6,1)])+'\n'
    body+=ops.stimulus('0.5',row=0)
    body=body.replace('VSL0 SL0 0 1','VSL0 SL0 0 '+ops.pwl([(0,1),(6e-6,1),(6.1e-6,0)]))
    body=body.replace('VSL1 SL1 0 0','VSL1 SL1 0 '+ops.pwl([(0,0),(6e-6,0),(6.1e-6,1)]))
    vectors=['v(CONNECT)','v(AMPP)','v(AMPN)','v(XDUT.REF)','i(VAMPSUP)','i(VDD)',
             'v(XDUT.WORD1)','v(XDUT.GATE1)']
    for c in range(16):vectors += [f'v(SENSE{c})',f'v(XDUT.BL{c})',f'v(READ{c})']
    x=ops.execute('wake_array_16_comparators',body,vectors,45e-6,20e-9)
    channels=[]
    for c in range(16):
        bit=int((1+c)%2==0)
        ready=valid_time(x['time'],x[f'v(SENSE{c})'],x['v(AMPP)'],x['v(AMPN)'],25e-6,45e-6,3.3,bit)
        channels.append(dict(column=c,bit=bit,ready_s=ready,final_output_V=float(x[f'v(SENSE{c})'][-1]),
            input_V=float(x[f'v(XDUT.BL{c})'][-1]),passed=ready is not None))
    physical=[v for k,v in x.items() if k.startswith('v(')]
    result=dict(name='wake_array_16_comparators',history='opposite',off_us=20,
        extra_rail_cap_pF=160,output_load_pF=0,ron_ohm=1,roff_ohm=1e12,corner='tt',
        temperature_C=26.85,supply_V=3.3,step_ns=20,on_time_s=25e-6,connection_edge_s=100e-9,
        stop_s=45e-6,channels=channels,passed=all(c['passed'] for c in channels),
        max_observed_V=float(max(v.max() for v in physical)),min_observed_V=float(min(v.min() for v in physical)),
        boundary='Actual 8x16 array, 16 unchanged comparators, real 240k/10k common reference and column loads; test-only smooth supply connections. Row 0->1 during off interval.')
    (OUT/'wake_array_16_comparators.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({'array_ready_us':[c['ready_s']*1e6 if c['ready_s'] is not None else None for c in channels]}),flush=True)
    return result


if __name__=='__main__':main()
