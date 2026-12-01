#!/usr/bin/env python3
"""Controller directed/random checks and full-loop Python event-trace replay.

Run from EDF. GHDL, NumPy and Numba are required. All generated vectors,
test-only matrix ROM and netlists are kept in a temporary directory.
"""
from collections import defaultdict
import json
from pathlib import Path
import random
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[4]
RTL=ROOT/'hardware/rtl'
sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(ROOT/'studies/diana/ternary_six'))
import numpy as np
from noise_twin import prepare,events
from model import bank_columns
from studies.diana.miniaturised.engine import _simulate,advance_lfsr


def controller_vectors(path,addr_bits=4):
    """Independent per-event timestamp reference; no mask-group FIFO logic."""
    capacity=2**addr_bits
    rng=random.Random(2026102905)
    inputs=[(1,0,1,1),(0,255,1,1),(0,1,1,1)]+[(0,0,1,1)]*50
    # Empty-tail forwarding: new group arrives exactly when the last event
    # of the previous head group is dispatched.
    inputs += [(1,0,1,1),(0,3,1,1)]+[(0,0,1,1)]*4+[(0,16,1,1)]+[(0,0,1,1)]*20
    # Move RR start to 4, then check all-source ties while launch is paused.
    inputs += [(1,0,1,1),(0,8,1,1)]+[(0,0,1,1)]*6
    inputs += [(0,255,0,1),(0,0,1,1)]+[(0,0,1,1)]*50
    # Queue one below full, two new events on a potential dispatch edge.
    inputs += [(1,0,0,1)]+[(0,255,0,1)]*(capacity//8-1)
    inputs += [(0,127,0,1),(0,3,1,1)]+[(0,1,1,1)]*4
    # Full capacity can drain successfully; full plus an incoming event faults
    # before a same-edge launch, with no speculative pop credit.
    inputs += [(1,0,0,1)]+[(0,255,0,1)]*(capacity//8)
    inputs += [(0,0,1,1)]*(capacity*5+10)
    inputs += [(1,0,0,1)]+[(0,255,0,1)]*(capacity//8)+[(0,1,1,1)]
    # Invalid sense at sample; then reset in an active read / in hold.
    inputs += [(1,0,1,1),(0,1,1,1),(0,0,1,1),(0,0,1,1),(0,0,1,0)]+[(0,2,1,1)]*5
    inputs += [(1,0,1,1),(0,1,1,1),(1,0,1,1),(0,128,1,1)]+[(0,0,1,1)]*3+[(1,0,1,1)]
    # Continuous stable load: wrap tail storage repeatedly without overflow.
    inputs += [(0,1,0,1),(0,2,0,1),(0,4,0,1)]
    inputs += [(0,(1<<(i%8)) if i%5==0 else 0,1,1) for i in range(max(1200,capacity*15))]
    inputs += [(0,0,1,1)]*30
    # Bursts, repeated same-source events, reset and service stalls.
    inputs += [(int(i%47==0),rng.randrange(256) if rng.random()<.22 else 0,
                int(rng.random()>.15),int(rng.random()>.05)) for i in range(9000)]
    inputs += [(1,0,1,1)]+[(0,0,1,1)]*10
    queue=[];active=None;valid_at=release_at=None;pointer=peak=0;row=0
    overflow=sense_error=0;dispatches=rejects=0
    with path.open('w') as out:
        for cycle,(reset,mask,service,sense) in enumerate(inputs):
            prevalid=int(not reset and active is not None and cycle==valid_at and sense)
            accepted=rejected=dispatch=0
            if reset:
                queue=[];active=None;valid_at=release_at=None;pointer=peak=0;row=0
                overflow=sense_error=0
            else:
                incoming=[i for i in range(8) if mask>>i&1]
                if incoming:
                    if overflow or sense_error:
                        rejected=mask
                    elif len(queue)+len(incoming)>capacity:
                        rejected=mask;overflow=1
                    else:
                        queue.extend((cycle,i) for i in incoming);accepted=mask
                        peak=max(peak,len(queue))
                if active is not None and cycle==valid_at and not sense:
                    sense_error=1
                if active is not None and cycle==release_at:
                    active=None
                if active is None and service and not (overflow or sense_error) and queue:
                    oldest=queue[0][0]
                    choices=[i for i,(t,r) in enumerate(queue) if t==oldest]
                    index=min(choices,key=lambda i:(queue[i][1]-pointer)%8)
                    _,row=queue.pop(index);active=row;pointer=(row+1)%8
                    valid_at=cycle+3;release_at=cycle+5;dispatch=1
                dispatches+=dispatch;rejects+=rejected.bit_count()
            values=[reset,mask,service,sense,prevalid,dispatch,accepted,rejected,
                    len(queue),peak,int(active is not None or bool(queue)),
                    overflow,sense_error,row,int(active is not None)]
            out.write(' '.join(map(str,values))+'\n')
    assert dispatches>200 and rejects>0
    print(f'Controller reference ({capacity}-event capacity): {len(inputs)} cycles, {dispatches} dispatches, '
          f'{rejects} explicitly rejected events across fault tests.',flush=True)


def network_fixture(build,case,angle,phase,seed,index,setup):
    prepared=prepare(1105622+index,case)
    times,kinds,sources=events(prepared,case,angle)
    times=np.rint(times/10).astype(np.int64)*10
    keep=times<3_000_000
    times,kinds,sources=times[keep],kinds[keep],sources[keep]
    assert len(set(zip(times.tolist(),sources.tolist())))==len(times)
    bank=bank_columns(setup['weights'])
    raw=_simulate(times,kinds,sources,bank,np.array([3,3]+[7]*6+[2,2],dtype=np.int64),
        2,6000,50,30,312000,phase*10,224,1,-16,seed,True,0,
        0,6_000_000,256,10,True,50000,
        np.asarray(setup['row_logical_nodes'],dtype=np.int64),
        np.asarray(setup['destination_logical_nodes'],dtype=np.int64))
    assert np.array_equal(raw[3],raw[4])
    assert np.max(raw[8][:,0])<6_000_000
    stimulus=defaultdict(int)
    for t,node in zip(times,sources):stimulus[int(t//10)] |= 1<<int(node)
    stim_file=build/f'stimulus_{index}.txt'
    stim_file.write_text(''.join(f'{c} {m}\n' for c,m in sorted(stimulus.items())))
    # Each expected row: dispatch+1, sampled row+1, spikes, captured rows,
    # event_done mask, state-check flag, then optional ten membranes/LFSRs.
    expected=defaultdict(lambda:[0,0,0,0,0,0])
    for t,node in zip(times,sources):expected[int(t//10)+3][4] |= 1<<int(node)
    state_at={}
    for t,kind,node,data in raw[8]:
        cycle=int(t//10);node=int(node)
        if kind==0:expected[cycle][3] |= 1<<node
        elif kind==1:
            assert expected[cycle][0]==0
            expected[cycle][0]=node+1
        elif kind==2:
            assert expected[cycle][1]==0
            expected[cycle][1]=node+1
            expected[cycle+3][4] |= 1020
        elif kind==4:expected[cycle][2] |= 1<<node
        elif kind==5:
            if cycle not in state_at:state_at[cycle]=[0]*10
            state_at[cycle][node]=int(data)
    words=[((seed+7919*j-1)%255)+1 for j in range(10)]
    advance=advance_lfsr.py_func
    for cycle,membranes in sorted(state_at.items()):
        words=[advance(w) for w in words]
        expected[cycle][5]=1;expected[cycle].extend([*membranes,*words])
    final_cycle=600000
    expected[final_cycle][5]=1
    expected[final_cycle].extend([*map(int,raw[6]),*map(int,raw[7])])
    expected_file=build/f'expected_{index}.txt'
    expected_file.write_text(''.join(' '.join(map(str,[c,*values]))+'\n'
                                   for c,values in sorted(expected.items())))
    print(f'Python reference {case}, {angle:+g} deg: {len(times)} raw encoder events, '
          f'{int(raw[5][0])} row reads, peak queue {int(raw[5][1])}.',flush=True)
    return stim_file,expected_file,final_cycle,int(raw[5][1])


def main():
    setup=json.loads((ROOT/'studies/diana/ternary_six/stochastic_noise/symmetric_order/selected_setup.json').read_text())
    assert setup['row_logical_nodes']==[0,2,3,4,7,6,5,1]
    with tempfile.TemporaryDirectory(prefix='edf_controller_checks_') as temp:
        build=Path(temp)
        def run(*cmd):subprocess.run(cmd,cwd=build,check=True)
        controller_vectors(build/'controller.txt',4)
        controller_vectors(build/'controller_256.txt',8)
        masks=[]
        for row in setup['weights']:
            masks.append((sum((v==1)<<i for i,v in enumerate(row)),
                          sum((v==-1)<<i for i,v in enumerate(row))))
        package='''library ieee;
use ieee.std_logic_1164.all;
package test_matrix_pkg is
    type rows_t is array(0 to 7) of std_logic_vector(7 downto 0);
'''
        for i,name in enumerate(('MATRIX_EXC','MATRIX_INH')):
            package+=f'    constant {name} : rows_t := ('+', '.join(f'x"{v[i]:02X}"' for v in masks)+');\n'
        package+='end package;\n'
        (build/'test_matrix_pkg.vhd').write_text(package)
        sources=[RTL/'diana_event'/f for f in ('diana_event_neuron.vhd','diana_leak_timer.vhd','diana_localisation_bank.vhd')]
        sources += [RTL/'diana_inference'/f for f in ('diana_inference_controller.vhd','diana_localisation_inference.vhd')]
        run('ghdl','-a','--std=08',*map(str,sources),str(build/'test_matrix_pkg.vhd'),
            str(RTL/'diana_inference/tb/controller_tb.vhd'),str(RTL/'diana_inference/tb/inference_tb.vhd'))
        run('ghdl','-e','--std=08','controller_tb')
        run('ghdl','-r','--std=08','controller_tb','--assert-level=error')
        run('ghdl','-r','--std=08','controller_tb','-gVECTOR_FILE=controller_256.txt',
            '-gQUEUE_ADDR_BITS=8','--assert-level=error')
        # Some GHDL backends validate default text-file names at elaboration.
        (build/'stimulus.txt').touch();(build/'expected.txt').touch()
        run('ghdl','-e','--std=08','inference_tb')
        for i,(case,angle,phase,seed) in enumerate([
                ('low_white',0.,0,44257),('full_white',30.,17,47947),('snr0',-60.,31199,19984)]):
            stim,expected,end,peak=network_fixture(build,case,angle,phase,seed,i,setup)
            run('ghdl','-r','--std=08','inference_tb',f'-gSTIMULUS_FILE={stim}',
                f'-gEXPECTED_FILE={expected}',f'-gFINAL_CYCLE={end}',
                f'-gPHASE_CYCLES={phase}',f'-gBASE_SEED={seed}',f'-gEXPECTED_PEAK={peak}',
                '--assert-level=error')
        for name in ('diana_inference_controller','diana_localisation_inference'):
            with (build/f'{name}.netlist.vhd').open('w') as out:
                subprocess.run(['ghdl','--synth','--std=08',name],cwd=build,stdout=out,check=True)
        print('PASS: standalone controller and complete inference wrapper synthesize.',flush=True)


if __name__=='__main__':main()
