#!/usr/bin/env python3
"""Instrument historical 3.3 V accepted test DECK COPIES; leave schematic/model sources untouched.

Run with run_eda.sh. The ideal driver output work is a separate electrical
boundary, not a prediction of a physical driver's supply consumption.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re
import numpy as np
import verify_operations as verify

EVIDENCE=verify.HERE.parents[2]/'build/sky130_operations/drive16_ref20mV'
OUT=EVIDENCE/'energy'
OUT.mkdir(exist_ok=True)
verify.OUT=OUT


def instrument(case):
    original=(EVIDENCE/(case+'.spice')).read_text()
    body=original.split('\n.control')[0].split('\n',1)[1]
    match=re.search(r'^\.subckt opamp5v\b.*?^\.ends[^\n]*',body,re.M|re.S|re.I)
    block=match[0];lines=block.splitlines()
    # Zero-volt ammeter, only in this disposable test subcircuit.
    probe=lines[0]+'\nVPOWER VDD VAMP 0\n'
    probe+='\n'.join(re.sub(r'\bVDD\b','VAMP',line) for line in lines[1:])
    body=body[:match.start()]+probe+body[match.end():]
    drivers=[]
    top=re.search(r'^\.subckt SKY130_8x16\b.*?^\.ends[^\n]*',body,re.M|re.S|re.I)[0]
    for line in top.splitlines():
        words=line.split()
        if len(words)>4 and words[4].lower()=='driver_filter':
            drivers.append({'instance':words[0],'output':words[2],
                'voltage':f'v(XDUT.{words[2]})',
                'current':f'i(e.xdut.{words[0].lower()}.ebuf)'})
    assert len(drivers)==34
    vectors=[v for v in verify.array_vectors() if v!='i(VREAD)']
    for d in drivers:
        for key in [d['voltage'],d['current']]:
            if key not in vectors:vectors.append(key)
    amp_probes=[f'i(v.xdut.xcol{c}.xamp.vpower)' for c in range(16)]
    vectors+=amp_probes
    # Save physical load current nodes for an independent ReRAM energy check.
    vectors += [f'v(XDUT.XCOL{c}.LOAD)' for c in range(16)]
    return body.rstrip()+'\n',vectors,drivers,amp_probes,hashlib.sha256(original.encode()).hexdigest()


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--cases',nargs='+',default=[
        'array_requested_pulses','parallel_16column_write','array_50us_read_scan'])
    parser.add_argument('--step-ns',type=float,default=100)
    parser.add_argument('--reuse',action='store_true',help='Analyse a completed, warning-free trace without re-running')
    args=parser.parse_args()
    for case in args.cases:
        body,vectors,drivers,amps,digest=instrument(case)
        stop={'array_requested_pulses':460e-6,'parallel_16column_write':200e-6,
              'array_50us_read_scan':640e-6}[case]
        name=f'{case}_{args.step_ns:g}ns'
        if args.reuse and (OUT/(name+'.csv')).exists():
            log=(OUT/(name+'.log')).read_text()
            assert not re.search(r'warning|error|failed|timestep too small',log,re.I)
            a=np.loadtxt(OUT/(name+'.csv'),skiprows=1)
            assert a[-1,0]>=stop-1e-14 and np.isfinite(a).all()
            x={k:a[:,i+1] for i,k in enumerate(vectors)}|{'time':a[:,0]}
        else:x=verify.execute(name,body,vectors,stop,args.step_ns*1e-9)
        # Electrical probes must preserve all accepted decisions and state paths.
        with (EVIDENCE/(case+'.csv')).open() as f:keys=f.readline().lower().split()
        original=np.loadtxt(EVIDENCE/(case+'.csv'),skiprows=1)
        largest={}
        for family in ['state','sense','word']:
            chosen=[k for k in verify.array_vectors() if
                (family=='state' and '.xmem.lf)' in k.lower()) or
                (family=='sense' and k.lower().startswith('v(sense')) or
                (family=='word' and k.lower().startswith('v(xdut.word'))]
            largest[family]=max(float(np.max(abs(x[k]-np.interp(x['time'],original[:,0],
                      original[:,keys.index(k.lower())])))) for k in chosen)
        # Original parallel evidence used 500 ns max step. Pointwise linear
        # interpolation across its abrupt SET transition can differ greatly
        # from a 100 ns trace. Compare states and decisions at valid READ times.
        read_times={'array_requested_pulses':[69e-6,259e-6,449e-6],
            'parallel_16column_write':[189e-6],
            'array_50us_read_scan':[r*80e-6+69e-6 for r in range(8)]}[case]
        state_keys=[k for k in verify.array_vectors() if '.xmem.lf)' in k.lower()]
        settled_state_error=max(abs(float(np.interp(t,x['time'],x[k]))-
            float(np.interp(t,original[:,0],original[:,keys.index(k.lower())])))
            for t in read_times for k in state_keys)
        bits_match=all(round(float(np.interp(t,x['time'],x[f'v(READ{c})'])))==
            round(float(np.interp(t,original[:,0],original[:,keys.index(f'v(read{c})')])))
            for t in read_times for c in range(16))
        assert settled_state_error<.002 and bits_match,(settled_state_error,bits_match)
        (OUT/(name+'.meta.json')).write_text(json.dumps(dict(case=case,step_ns=args.step_ns,
            stop_s=stop,drivers=drivers,amp_probes=amps,source_deck_sha256=digest,
            max_interpolated_trace_difference=largest,
            max_read_window_filament_difference_nm=settled_state_error,
            read_window_bits_preserved=bits_match),indent=2)+'\n')
        print(json.dumps({'case':name,'probe_trace_difference':largest}),flush=True)


if __name__=='__main__':main()
