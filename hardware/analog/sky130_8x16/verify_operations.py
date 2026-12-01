#!/usr/bin/env python3
"""Measured read/write/erase checks. Run inside run_eda.sh; no design rebuild.

Functional failures are results, not reasons to abort the remaining tests.
Only test fixtures change initial states; the saved schematic is never changed.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re
import subprocess
import time
import numpy as np
import check_netlist

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[2] / 'build/sky130_operations'
OUT.mkdir(parents=True, exist_ok=True)
AUDIT = json.loads((HERE/'source_audit.json').read_text())
NATIVE = (HERE/'netlist/tb_read.spice').read_text()
BLOCKS = re.findall(r'^\.subckt\b.*?^\.ends[^\n]*', NATIVE, re.M | re.S | re.I)
assert len(BLOCKS) == 7
RESULTS = {}
MODEL = HERE/'behavioural_models.spice'


def library(states=None):
    text = '\n'.join(BLOCKS)
    if states is not None:
        for r in range(8):
            for c in range(16):
                pattern = rf'^(XR{r}C{c}\s+[^\n]*?Linit=)[^\s]+'
                text, count = re.subn(pattern, lambda m: m[1]+str(states[r,c]), text, flags=re.M|re.I)
                assert count == 1, (r,c)
    return f'.include {HERE}/pdk_models.spice\n.include {MODEL}\n'+text+'\n'


def execute(name, body, vectors, stop, step=100e-9, analysis=None):
    begin=time.monotonic()
    joined=' '.join(vectors)
    # Pin the ReRAM/logic model used by the deck, so later project edits cannot
    # silently change the meaning of a saved accepted test.
    if f'.include {MODEL}' in body:
        payload=MODEL.read_bytes();digest=hashlib.sha256(payload).hexdigest()
        snapshot=OUT/('model_'+digest[:16]+'.spice')
        if not snapshot.exists():snapshot.write_bytes(payload)
        body=body.replace(f'.include {MODEL}',f'.include {snapshot}')
    deck=f'* {name}: actual xschem-emitted hierarchy\n'+body
    command=analysis or f'tran {step:.12g} {stop:.12g} 0 {step:.12g}'
    deck+=f'''.control
save {joined}
{command}
set wr_singlescale
set wr_vecnames
set numdgt=12
wrdata {OUT}/{name}.csv {joined}
quit
.endc
.end
'''
    (OUT/(name+'.spice')).write_text(deck)
    print('SIMULATING '+name,flush=True)
    p=subprocess.run(['ngspice','-b','-o',str(OUT/(name+'.log')),str(OUT/(name+'.spice'))],
                     cwd=HERE,stdout=subprocess.DEVNULL,stderr=subprocess.STDOUT,timeout=3600)
    log=(OUT/(name+'.log')).read_text()
    problems=re.findall(r'^.*(?:warning|error|failed|timestep too small).*$',log,re.I|re.M)
    path=OUT/(name+'.csv')
    if p.returncode or problems or not path.exists():
        raise RuntimeError((name,p.returncode,problems,log[-700:]))
    data=np.loadtxt(path,skiprows=1)
    assert np.isfinite(data).all() and (analysis is not None or data[-1,0]>=stop-1e-14)
    for i,k in enumerate(vectors):
        if '.xmem.lf)' in k.lower():
            assert data[:,i+1].min()>=3.3-1e-6 and data[:,i+1].max()<=4.9+1e-6, (name,'invalid filament bounds',k,float(data[:,i+1].min()),float(data[:,i+1].max()))
    print(f'COMPLETED {name}: {len(data)} samples, {time.monotonic()-begin:.1f}s',flush=True)
    return {k:data[:,i+1] for i,k in enumerate(vectors)} | {'time':data[:,0]}


def sample(x,t,key): return float(np.interp(t,x['time'],x[key]))
def checkpoint(name,result):
    RESULTS[name]=result
    (OUT/(name+'.results.json')).write_text(json.dumps({name:result},indent=2)+'\n')
    # Cases can run independently. Keep each case's evidence and merge the
    # latest on disk instead of overwriting results from another process.
    merged={}
    for p in sorted(OUT.glob('*.results.json')):merged.update(json.loads(p.read_text()))
    RESULTS.update(merged)
    (OUT/'results.json').write_text(json.dumps(RESULTS,indent=2)+'\n')
    brief={k:v for k,v in result.items() if not isinstance(v,(list,dict))}
    print(json.dumps({name:brief}),flush=True)


def pwl(points):
    cleaned=[]
    for t,v in points:
        if cleaned and t==cleaned[-1][0]:cleaned[-1]=(t,v)
        else:
            assert not cleaned or t>cleaned[-1][0],points
            cleaned.append((t,v))
    return 'PWL('+' '.join(f'{t:.12g} {v:.12g}' for t,v in cleaned)+')'
def pulse(start,width,value):
    return pwl([(0,0),(start,0),(start+100e-9,value),(start+width+100e-9,value),(start+width+200e-9,0)])
def stimulus(commands, row=0, columns=None):
    s='VDD VDD 0 3.3\nVREAD VREAD 0 1.8\nVWL WL 0 '+commands+'\n'
    if 'FORWARD' in AUDIT['units']['SKY130_8x16']['ports']:s+='VFORWARD FORWARD 0 1\n'
    for r in range(8):s+=f'VSL{r} SL{r} 0 {int(r==row)}\n'
    for c in range(16):s+=f'VEN{c} EN{c} 0 {int(columns is None or c in columns)}\n'
    ports=AUDIT['units']['SKY130_8x16']['ports']
    return s+'XDUT '+' '.join('0' if p=='VSS' else p for p in ports)+' SKY130_8x16\n'


def array_vectors(all_states=True):
    park='TEBUS' if 'FORWARD' in AUDIT['units']['SKY130_8x16']['ports'] else 'PARK'
    v=['v(WL)','v(XDUT.BIAS)',f'v(XDUT.{park})','v(XDUT.REF)','i(VWL)','i(VDD)','i(VREAD)']
    v += [f'v(XDUT.WORD{r})' for r in range(8)]+[f'v(XDUT.GATE{r})' for r in range(8)]
    v += [f'v(XDUT.BL{c})' for c in range(16)]
    v += [f'v(SENSE{c})' for c in range(16)]+[f'v(READ{c})' for c in range(16)]
    v += [f'v(EXC{c})' for c in range(8)]+[f'v(INH{c})' for c in range(8)]
    cells=[(r,c) for r in range(8) for c in range(16)] if all_states else [(0,0),(0,1),(1,0),(1,1)]
    for r,c in cells:
        p=f'XDUT.XARRAY.XR{r}C{c}'
        v += [f'v({p}.XMEM.lf)',f'v({p}.D)']
    return v


def basic_operations():
    # Read, requested write, read, requested reverse erase, read.
    command=pwl([(0,0),(20e-6,0),(20.1e-6,.5),(70.1e-6,.5),(70.2e-6,0),
      (90e-6,0),(90.1e-6,2),(190.1e-6,2),(190.2e-6,0),
      (210e-6,0),(210.1e-6,.5),(260.1e-6,.5),(260.2e-6,0),
      (280e-6,0),(280.1e-6,2.5),(380.1e-6,2.5),(380.2e-6,0),
      (400e-6,0),(400.1e-6,.5),(450.1e-6,.5),(450.2e-6,0)])
    s=library()+stimulus(command,columns=[0])
    corrected='FORWARD' in AUDIT['units']['SKY130_8x16']['ports']
    if corrected:s=s.replace('VFORWARD FORWARD 0 1','VFORWARD FORWARD 0 '+pwl([(0,1),(275e-6,1),(275.1e-6,0),(390e-6,0),(390.1e-6,1)]))
    x=execute('array_requested_pulses',s,array_vectors(),460e-6)
    snapshots=[]
    for label,t in [('initial_read',69e-6),('write_end',189e-6),('read_after_write',259e-6),('positive_2p5V_end',379e-6),('final_read',449e-6)]:
        states=np.array([[sample(x,t,f'v(XDUT.XARRAY.XR{r}C{c}.XMEM.lf)') for c in range(16)] for r in range(8)])
        baseline=np.array([[sample(x,19e-6,f'v(XDUT.XARRAY.XR{r}C{c}.XMEM.lf)') for c in range(16)] for r in range(8)])
        delta=states-baseline
        te=sample(x,t,'v(XDUT.WORD0)');be=sample(x,t,'v(XDUT.XARRAY.XR0C0.D)')
        unselected=delta.copy();unselected[0,0]=0
        snapshots.append(dict(phase=label,time_s=t,te_V=te,be_at_memristor_V=be,cell_voltage_V=te-be,
          bl_V=sample(x,t,'v(XDUT.BL0)'),ref_V=sample(x,t,'v(XDUT.REF)'),inhibit_V=sample(x,t,'v(XDUT.TEBUS)' if corrected else 'v(XDUT.PARK)'),
          sense_V=sample(x,t,'v(SENSE0)'),bit=round(sample(x,t,'v(READ0)')),
          selected_filament_nm=float(states[0,0]),selected_change_nm=float(delta[0,0]),
          max_unselected_change_nm=float(abs(unselected).max()),states_nm=states.tolist()))
    checkpoint('array_requested_pulses',dict(snapshots=snapshots,
        write_reads_as_one=snapshots[2]['bit']==1,
        erase_route_present=corrected,
        erase_is_reverse_bias=snapshots[3]['cell_voltage_V']<0,
        erase_reads_as_zero=snapshots[4]['bit']==0,
        note='Native xschem hierarchy. Saved initial states, no forced write/erase state changes.'))


def intended_single_cell():
    # Disposable reference harness for the missing two-mux polarity function.
    # Physical mux/selector/op-amp devices match the array; it is NOT the array.
    body=library()+'''VDD VDD 0 3.3
VREAD VREAD 0 1.8
VSELECT GATE 0 3.3
XTOP DRIVE ZERO TE POL VDD 0 mux2
XBOTTOM LOAD DRIVE BL POL VDD 0 mux2
VZERO ZERO 0 0
RLOAD LOAD 0 10k
XCELL TE GATE BL 0 cell_1t1r Linit=3.3 Tinit=300 Tamb=300
RREF DRIVE REF 1Meg
RREFLOAD REF 0 10k
XAMP BL REF SENSE VREAD 0 opamp1v8
'''
    body+='VDRIVE DRIVE 0 '+pwl([(0,0),(20e-6,0),(20.1e-6,.5),(70.1e-6,.5),(70.2e-6,0),
      (90e-6,0),(90.1e-6,2),(190.1e-6,2),(190.2e-6,0),
      (210e-6,0),(210.1e-6,.5),(260.1e-6,.5),(260.2e-6,0),
      (290e-6,0),(290.1e-6,2.5),(390.1e-6,2.5),(390.2e-6,0),
      (420e-6,0),(420.1e-6,.5),(470.1e-6,.5),(470.2e-6,0)])+'\n'
    body+='VPOL POL 0 '+pwl([(0,3.3),(275e-6,3.3),(275.1e-6,0),(405e-6,0),(405.1e-6,3.3)])+'\n'
    v=['v(DRIVE)','v(POL)','v(TE)','v(XCELL.D)','v(BL)','v(XCELL.XMEM.lf)','v(SENSE)','v(REF)','i(VDRIVE)']
    x=execute('reference_polarity_cell',body,v,480e-6,50e-9)
    snapshots=[]
    for label,t in [('initial_read',69e-6),('write_end',189e-6),('read_after_write',259e-6),('erase_end',389e-6),('read_after_erase',469e-6)]:
        snapshots.append(dict(phase=label,cell_voltage_V=sample(x,t,'v(TE)')-sample(x,t,'v(XCELL.D)'),
          filament_nm=sample(x,t,'v(XCELL.XMEM.lf)'),sense_V=sample(x,t,'v(SENSE)'),
          bl_V=sample(x,t,'v(BL)'),reference_V=sample(x,t,'v(REF)')))
    checkpoint('reference_polarity_cell',dict(snapshots=snapshots,
        write_reads_as_one=snapshots[2]['sense_V']>1.65,
        erase_reads_as_zero=snapshots[4]['sense_V']<1.65,
        note='Diagnostic harness adds missing polarity routing. This is not a pass for the array.'))


def read_scan():
    states=np.array([[4.9 if (r+c)%2==0 else 3.3 for c in range(16)] for r in range(8)])
    s=library(states)+'VDD VDD 0 3.3\nVREAD VREAD 0 1.8\n'
    if 'FORWARD' in AUDIT['units']['SKY130_8x16']['ports']:s+='VFORWARD FORWARD 0 1\n'
    points=[(0,0)]
    for r in range(8):
        t=r*80e-6
        points.extend([(t+20e-6,0),(t+20.1e-6,.5),(t+70.1e-6,.5),(t+70.2e-6,0)])
    s+='VWL WL 0 '+pwl(points)+'\n'
    for r in range(8):
        t=r*80e-6
        s+=f'VSL{r} SL{r} 0 '+pwl([(0,0),(t+1e-6,0),(t+1.1e-6,1),(t+78e-6,1),(t+78.1e-6,0)])+'\n'
    for c in range(16):s+=f'VEN{c} EN{c} 0 1\n'
    s+='XDUT '+' '.join('0' if p=='VSS' else p for p in AUDIT['units']['SKY130_8x16']['ports'])+' SKY130_8x16\n'
    x=execute('array_50us_read_scan',s,array_vectors(),640e-6)
    obs=[]
    for r in range(8):
        t=r*80e-6+69e-6
        bits=[round(sample(x,t,f'v(READ{c})')) for c in range(16)]
        expected=[int((r+c)%2==0) for c in range(16)]
        sense=[sample(x,t,f'v(SENSE{c})') for c in range(16)]
        ref=sample(x,t,'v(XDUT.REF)')
        margins=[(sample(x,t,f'v(XDUT.BL{c})')-ref)*(1 if expected[c] else -1) for c in range(16)]
        mapping=[round(sample(x,t,f'v(EXC{i})'))==expected[2*i] and round(sample(x,t,f'v(INH{i})'))==expected[2*i+1] for i in range(8)]
        obs.append(dict(row=r,expected=expected,observed=bits,sense_V=sense,min_input_margin_V=min(margins),mapping_pass=all(mapping),passed=bits==expected and all(mapping)))
    drift=[[sample(x,639e-6,f'v(XDUT.XARRAY.XR{r}C{c}.XMEM.lf)')-states[r,c] for c in range(16)] for r in range(8)]
    checkpoint('array_50us_read_scan',dict(passed=all(o['passed'] for o in obs),observations=obs,
      max_filament_drift_nm=float(np.max(np.abs(drift))),filament_drift_nm=drift,
      note='Test-only checkerboard initial states. 50 us command pulses; states evolve during read.'))


def mux_selectors():
    observations=[]
    for reverse in [False,True]:
        body=library()+'VDD VDD 0 3.3\nVREAD VREAD 0 1.8\n'
        for k,amplitude in enumerate([.5,2,2.5]):
            body+=f'VD{k} DRIVE{k} 0 {pulse(20e-6,100e-6,amplitude)}\n'
            body+=f'VP{k} POL{k} 0 {0 if reverse else 3.3}\n'
            # Mux IN0 selected high; the two-mux network reverses cell polarity.
            body+=f'XT{k} DRIVE{k} 0 TE{k} POL{k} VDD 0 mux2\nXB{k} LOAD{k} DRIVE{k} BL{k} POL{k} VDD 0 mux2\nRL{k} LOAD{k} 0 10k\n'
            for state,resistance in [('H',3.38e6),('L',1e4)]:
                for enabled in [False,True]:
                    n=f'{k}{state}{int(enabled)}'
                    # Independent path avoids cross-coupling ON and OFF cases.
                    body+=f'XTOP{n} DRIVE{k} 0 TE{n} POL{k} VDD 0 mux2\nXBOT{n} LOAD{n} DRIVE{k} BL{n} POL{k} VDD 0 mux2\nRLOAD{n} LOAD{n} 0 10k\n'
                    body+=f'VG{n} G{n} 0 {3.3 if enabled else 0}\nRM{n} TE{n} D{n} {resistance}\n'
                    body+=f'XS{n} D{n} G{n} BL{n} 0 sky130_fd_pr__nfet_g5v0d10v5 w=10 l=.5 m=1 ad=3 as=3 pd=20.6 ps=20.6 nrd=0 nrs=0\n'
        vectors=[]
        for k in range(3):
            for state in ['H','L']:
                for enabled in [False,True]:
                    n=f'{k}{state}{int(enabled)}'
                    vectors += [f'v(TE{n})',f'v(D{n})',f'v(BL{n})']
        x=execute('selectors_'+('reverse' if reverse else 'forward'),body,vectors,130e-6)
        for k,amplitude in enumerate([.5,2,2.5]):
            for state,resistance in [('H',3.38e6),('L',1e4)]:
                for enabled in [False,True]:
                    n=f'{k}{state}{int(enabled)}'
                    mask=(x['time']>115e-6)&(x['time']<119e-6)
                    voltage=x[f'v(TE{n})'][mask]-x[f'v(D{n})'][mask]
                    current=voltage/resistance
                    correct_sign=np.all(voltage<0) if reverse else np.all(voltage>0)
                    passed=bool(correct_sign and np.min(abs(current))>1e-9 and np.min(abs(voltage))>.1*amplitude) if enabled else bool(np.max(abs(current))<1e-9)
                    observations.append(dict(reverse=reverse,amplitude_V=amplitude,state=state,selector_on=enabled,
                        cell_voltage_V=float(voltage[-1]),cell_current_A=float(current[-1]),passed=passed))
    checkpoint('selectors',dict(passed=all(o['passed'] for o in observations),observations=observations,
      note='PDK muxes/NMOS, fixed resistor fixtures; no programming claim. OFF leakage <1 nA; ON voltage >10% drive and current >1 nA.'))


def programmed_matrix():
    """No state injection: write, inverse overwrite and erase all 128 addresses."""
    assert 'FORWARD' in AUDIT['units']['SKY130_8x16']['ports']
    rng=np.random.default_rng(130)
    target=rng.integers(0,2,size=(8,16))
    # Unique row/column signatures expose more addressing errors than checkerboard.
    assert len({tuple(row) for row in target})==8
    assert len({tuple(col) for col in target.T})==16
    keys=['WL','FORWARD']+[f'SL{r}' for r in range(8)]+[f'EN{c}' for c in range(16)]
    traces={k:[(0,1 if k=='FORWARD' else 0)] for k in keys}
    values={k:v[0][1] for k,v in traces.items()}
    clock=0.;observations=[];pulses=[]
    def segment(duration,row,mask,forward,voltage):
        nonlocal clock
        assert 0<=voltage<=3.3
        desired={'WL':voltage,'FORWARD':int(forward)}
        desired.update({f'SL{r}':int(r==row) for r in range(8)})
        desired.update({f'EN{c}':int(mask[c]) for c in range(16)})
        for k,v in desired.items():
            if values[k]!=v:
                traces[k].extend([(clock,values[k]),(clock+100e-9,v)])
                values[k]=v
        clock+=duration
    def program(row,mask,forward,voltage):
        segment(20e-6,row,mask,forward,0)
        start=clock;segment(100.1e-6,row,mask,forward,voltage)
        pulses.append(dict(row=row,columns=np.flatnonzero(mask).tolist(),forward=forward,voltage_V=voltage,start_s=start,end_s=clock))
        segment(20e-6,row,mask,forward,0)
    def read(row,expected,phase):
        segment(20e-6,row,np.ones(16),True,0)
        start=clock;segment(50.1e-6,row,np.ones(16),True,.5)
        observations.append(dict(row=row,expected=expected.tolist(),phase=phase,time_s=clock-1e-6,read_start_s=start))
        segment(20e-6,row,np.ones(16),True,0)
        segment(10e-6,-1,np.zeros(16),True,0)
    for r in range(8):
        program(r,target[r],True,2.)
        read(r,target[r],'write_pattern')
    for r in range(8):
        program(r,target[r],False,2.5)
        program(r,1-target[r],True,2.)
        read(r,1-target[r],'overwrite_inverse')
    for r in range(8):
        program(r,np.ones(16),False,2.5)
        read(r,np.zeros(16,dtype=int),'erase_all')
    for k in traces:traces[k].append((clock,values[k]))
    (OUT/'matrix_protocol.json').write_text(json.dumps(dict(target=target.tolist(),pulses=pulses,reads=observations,stop_s=clock),indent=2)+'\n')
    s=library(np.full((8,16),3.3))+'VDD VDD 0 3.3\nVREAD VREAD 0 1.8\n'
    s+=''.join(f'V{k} {k} 0 '+pwl(traces[k])+'\n' for k in keys)
    s+='XDUT '+' '.join('0' if p=='VSS' else p for p in AUDIT['units']['SKY130_8x16']['ports'])+' SKY130_8x16\n'
    x=execute('programmed_matrix',s,array_vectors(),clock,1e-6)
    mismatches=[];minimum_margin=1e9;max_drift=0.
    previous=np.full((8,16),3.3)
    for o in observations:
        r,t=o['row'],o['time_s'];expected=o['expected']
        got=[round(sample(x,t,f'v(READ{c})')) for c in range(16)]
        o['observed']=got;o['passed']=got==expected
        if not o['passed']:mismatches.append(o.copy())
        ref=sample(x,t,'v(XDUT.REF)')
        margins=[(sample(x,t,f'v(XDUT.BL{c})')-ref)*(1 if expected[c] else -1) for c in range(16)]
        minimum_margin=min(minimum_margin,min(margins));o['min_input_margin_V']=min(margins)
        state=np.array([[sample(x,t,f'v(XDUT.XARRAY.XR{rr}C{c}.XMEM.lf)') for c in range(16)] for rr in range(8)])
        unselected_rows=np.ones(8,dtype=bool);unselected_rows[r]=False
        max_drift=max(max_drift,float(np.max(abs(state[unselected_rows]-previous[unselected_rows]))))
        previous=state
        o['selected_filaments_nm']=state[r].tolist()
    # Check each programming pulse against immediately preceding state: all
    # cells outside its exact row/column mask must retain their state.
    worst_unselected=0.;worst_selected_voltage=10.;max_physical=-1e9;min_physical=1e9
    for p in pulses:
        t0=p['start_s']-1e-6;t1=p['end_s']-1e-6
        selected={(p['row'],c) for c in p['columns']}
        for rr in range(8):
            for c in range(16):
                key=f'v(XDUT.XARRAY.XR{rr}C{c}.XMEM.lf)'
                if (rr,c) not in selected:worst_unselected=max(worst_unselected,abs(sample(x,t1,key)-sample(x,t0,key)))
                else:
                    dv=sample(x,t1,f'v(XDUT.WORD{rr})')-sample(x,t1,f'v(XDUT.XARRAY.XR{rr}C{c}.D)')
                    worst_selected_voltage=min(worst_selected_voltage,dv if p['forward'] else -dv)
    for key,values in x.items():
        if key.lower().startswith('v(') and '.xmem.' not in key.lower():
            max_physical=max(max_physical,float(values.max()));min_physical=min(min_physical,float(values.min()))
    checkpoint('programmed_matrix',dict(passed=not mismatches,read_decisions=24*16,mismatches=mismatches,
      min_input_margin_V=minimum_margin,max_unselected_filament_change_nm=worst_unselected,
      max_other_row_change_between_reads_nm=max_drift,
      min_selected_program_voltage_magnitude_V=worst_selected_voltage,
      max_observed_physical_voltage_V=max_physical,min_observed_physical_voltage_V=min_physical,
      observations=observations,target=target.tolist(),stop_s=clock,
      note='All cells start HRS; write, inverse overwrite and erase performed by actual pulses. No forced states after initialization.'))


def comparator_corners():
    observations=[]
    base=(HERE/'pdk_models.spice').read_text()
    opamp=next(s for s in BLOCKS if re.match(r'\.subckt opamp1v8\b',s,re.I))
    for corner in ['tt','ff','ss','fs','sf']:
        for temperature in [-40,26.85,85,125]:
            for supply in [1.62,1.8,1.98]:
                name=f'comparator_{corner}_{temperature:g}_{supply:g}'.replace('-','minus').replace('.','p')
                pdk=base.replace('__tt.corner','__'+corner+'.corner').replace('.temp 26.85',f'.temp {temperature}')
                body=pdk+'\n'+opamp+f'\nVDD VDD 0 {supply}\nVR REF 0 .02\nVI IN 0 0\nXAMP IN REF OUT VDD 0 opamp1v8\n'
                x=execute(name,body,['v(IN)','v(OUT)','i(VDD)'],0,analysis='dc VI 0 .05 .00002')
                crossings=np.flatnonzero(np.diff(x['v(OUT)']>supply/2))
                threshold=None
                if len(crossings)==1:
                    i=crossings[0];threshold=float(np.interp(supply/2,x['v(OUT)'][i:i+2],x['v(IN)'][i:i+2]))
                low=sample(x,.003,'v(OUT)');high=sample(x,.05,'v(OUT)')
                observations.append(dict(corner=corner,temperature_C=temperature,supply_V=supply,threshold_V=threshold,
                  output_at_3mV_V=low,output_at_50mV_V=high,
                  passed=bool(threshold is not None and low<.1*supply and high>.9*supply)))
    checkpoint('comparator_corners',dict(passed=all(o['passed'] for o in observations),observations=observations,
      note='Op-amp DC-only corner screen, reference fixed at 20 mV; HRS screen input 3 mV and LRS 50 mV. Not full-array PVT or statistical mismatch qualification.'))


def comparator_mismatch():
    base=(HERE/'pdk_models.spice').read_text().replace('mc_mm_switch=0','mc_mm_switch=1')
    opamp=next(s for s in BLOCKS if re.match(r'\.subckt opamp1v8\b',s,re.I))
    obs=[]
    for seed in range(101,133):
        body=base+'\n'+opamp+'\nVDD VDD 0 1.8\nVR REF 0 .02\nVI IN 0 0\nXAMP IN REF OUT VDD 0 opamp1v8\n'
        x=execute(f'comparator_mm_{seed}',body,['v(IN)','v(OUT)','i(VDD)'],0,
                  analysis=f'setseed {seed}\nreset\ndc VI 0 .15 .0001')
        crossing=np.flatnonzero(np.diff(x['v(OUT)']>.9));threshold=None
        if len(crossing)==1:
            i=crossing[0];threshold=float(np.interp(.9,x['v(OUT)'][i:i+2],x['v(IN)'][i:i+2]))
        low=sample(x,.003,'v(OUT)');high=sample(x,.05,'v(OUT)')
        obs.append(dict(seed=seed,threshold_V=threshold,output_at_3mV_V=low,output_at_50mV_V=high,
                        passed=bool(low<.18 and high>1.62)))
    checkpoint('comparator_mismatch',dict(passed=all(o['passed'] for o in obs),observations=obs,
      note='32-seed preliminary TT mismatch screen, actual PDK local mismatch enabled; fixed 20 mV reference, HRS input 3 mV and test LRS input 50 mV. Not yield qualification.'))


def parallel_write():
    command=pwl([(0,0),(20e-6,0),(20.1e-6,2),(120.1e-6,2),(120.2e-6,0),
                 (140e-6,0),(140.1e-6,.5),(190.1e-6,.5),(190.2e-6,0)])
    x=execute('parallel_16column_write',library(np.full((8,16),3.3))+stimulus(command),array_vectors(),200e-6,500e-9)
    bl=[sample(x,189e-6,f'v(XDUT.BL{c})') for c in range(16)]
    lf=[sample(x,189e-6,f'v(XDUT.XARRAY.XR0C{c}.XMEM.lf)') for c in range(16)]
    bits=[round(sample(x,189e-6,f'v(READ{c})')) for c in range(16)]
    checkpoint('parallel_16column_write',dict(passed=bits==[1]*16,min_read_BL_V=min(bl),read_BL_V=bl,
      final_filaments_nm=lf,observed=bits,write_drive_V=2.,note='Worst fanout: all sixteen columns written simultaneously, no forced state changes.'))


def main():
    global MODEL,OUT
    parser=argparse.ArgumentParser();parser.add_argument('--integrator-candidate',action='store_true')
    parser.add_argument('cases',nargs='*',default=['selectors','operations','reference','read'])
    args=parser.parse_args()
    if 'FORWARD' in AUDIT['units']['SKY130_8x16']['ports']:
        OUT=OUT/AUDIT.get('verification_revision','corrected');OUT.mkdir(exist_ok=True)
    if args.integrator_candidate:
        OUT=OUT/'integrator_candidate';OUT.mkdir(exist_ok=True)
        MODEL=OUT/'behavioural_models_integrator_candidate.spice'
        original=(HERE/'behavioural_models.spice').read_text()
        start=original.index('VLINIT ');end=original.index('VAMB ',start)
        replacement='''* Candidate numerical port: XSPICE bounded integrator with anti-windup.
* Same filament rate equation, 3.3--4.9 nm limits and per-cell initial value.
BLRATE VSS lrate I=1e-9*(time>0 ? (slx_dl(V(TE,BE),V(lf,VSS),max(1,V(th,VSS)))) : 0)
RLRATE lrate VSS 1g
ALSTATE %vd(lrate VSS) %vd(lf VSS) lint
.model lint int(gain=1 out_ic={Linit} out_lower_limit=3.3 out_upper_limit=4.9 limit_range=1e-9)
'''
        MODEL.write_text(original[:start]+replacement+original[end:])
    if (OUT/'results.json').exists():RESULTS.update(json.loads((OUT/'results.json').read_text()))
    checkpoint('provenance',dict(native_netlist_sha256=hashlib.sha256(NATIVE.encode()).hexdigest(),
      native_hierarchy_sha256=hashlib.sha256('\n'.join(check_netlist.lines('\n'.join(BLOCKS))).encode()).hexdigest(),
      behavioural_model_sha256=hashlib.sha256(MODEL.read_bytes()).hexdigest(),
      fixture='Native xschem hierarchy; no rebuild or electrical edits to saved design',
      model_boundary='Continuous SLX ReRAM port omits Simulink delays; nominal TT, 300 K, mismatch disabled.',
      integrator_candidate=args.integrator_candidate))
    failures=[]
    aliases={'selectors':'selectors','operations':'array_requested_pulses','reference':'reference_polarity_cell',
             'read':'array_50us_read_scan','matrix':'programmed_matrix','comparator':'comparator_corners',
             'mismatch':'comparator_mismatch','parallel':'parallel_16column_write'}
    for name in args.cases:
        try:
            {'selectors':mux_selectors,'operations':basic_operations,'reference':intended_single_cell,'read':read_scan,'matrix':programmed_matrix,'comparator':comparator_corners,'mismatch':comparator_mismatch,'parallel':parallel_write}[name]()
            result=RESULTS[aliases[name]]
            passed=result.get('passed',result.get('write_reads_as_one',False) and result.get('erase_reads_as_zero',False))
            if not passed:failures.append(name+' (functional check)')
        except Exception as exc:
            checkpoint(name+'_simulation_error',dict(error=str(exc)))
            failures.append(name)
    if failures:raise SystemExit('Failed/incomplete checks: '+', '.join(failures))


if __name__=='__main__':main()
