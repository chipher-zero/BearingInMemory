#!/usr/bin/env python3
"""Actual RTL plus delayed fixed-weight fixture; audit with Python arithmetic.

This is a functional fallback, not analogue co-simulation. Real production
read timing and feedback execute in GHDL. No weights enter production RTL.
"""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time
import numpy as np

ROOT = Path(__file__).resolve().parents[4]
sys.path[:0] = [str(ROOT), str(ROOT/'studies/diana/ternary_six')]
from noise_twin import prepare, events
from studies.diana.miniaturised.engine import consume, decay, advance_lfsr, _simulate


def audit(path, matrix, phase, seed, final_cycle):
    trace = np.genfromtxt(path, delimiter=',', names=True, dtype=np.int64)
    mem = [0]*10
    words = [((seed+7919*j-1)%255)+1 for j in range(10)]
    thresholds = [3,3]+[7]*6+[2,2]
    destinations = matrix['destination_logical_nodes']
    rows = matrix['row_logical_nodes']
    binary = matrix['binary_columns']
    expected_done, expected_spikes = defaultdict(int), defaultdict(int)
    counts = [0]*10
    deliveries = 0
    previous_rows = 0
    selected_at = off_at = None
    for item in trace:
        c = int(item['cycle'])
        assert item['leak'] == int(c >= phase and (c-phase)%31200 == 0)
        inputs = {}
        for ear in range(2):
            if item['auditory']>>ear&1: inputs[ear] = (1,0)
        if item['valid']:
            row = int(item['row'])
            assert item['pre_rows'] == 1<<row and item['columns'] == 65535 and item['bias'] == 1
            assert selected_at is not None and c-selected_at == 300
            expected_e = sum(binary[row][2*j]<<j for j in range(8))
            expected_i = sum(binary[row][2*j+1]<<j for j in range(8))
            assert item['exc'] == expected_e and item['inh'] == expected_i
            for pair,node in enumerate(destinations):
                inputs[node] = (binary[row][2*pair],binary[row][2*pair+1])
            deliveries += 1
        for node,(e,i) in inputs.items():
            mem[node], fired = consume.py_func(mem[node],e,i,thresholds[node],-16,2)
            expected_done[c+3] |= 1<<node
            if fired: expected_spikes[c+3] |= 1<<node
        if item['leak']:
            for node in range(10):
                if words[node] < 224: mem[node] = decay.py_func(mem[node],1)
                words[node] = advance_lfsr.py_func(words[node])
        assert [int(item[f'mem{j}']) for j in range(10)] == mem, ('membrane',c)
        assert [int(item[f'lfsr{j}']) for j in range(10)] == words, ('LFSR',c)
        assert item['event_done'] == expected_done.pop(c,0), ('integration count/latency',c)
        spike = expected_spikes.pop(c,0)
        assert item['spikes'] == spike, ('spikes',c)
        expected_accepted = sum(((spike>>node)&1)<<r for r,node in enumerate(rows))
        assert item['accepted'] == expected_accepted, ('feedback capture',c)
        for node in range(10): counts[node] += (spike>>node)&1
        current = int(item['rows'])
        if current != previous_rows:
            if current:
                assert current & (current-1) == 0
                assert previous_rows == 0
                if off_at is not None: assert c-off_at >= 200
                selected_at = c
            else:
                assert selected_at is not None and c-selected_at == 400
                off_at = c
            previous_rows = current
    assert not expected_done and not expected_spikes
    assert trace[-1]['cycle'] == final_cycle and trace[-1]['pending'] == 0 and trace[-1]['busy'] == 0
    assert deliveries and sum(counts[2:8]) and sum(counts[8:])
    return dict(passed=True, delivered_reads=deliveries, read_bits=deliveries*16,
                spike_counts_logical_order=counts, peak_pending=int(max(trace['peak'])),
                final_membranes=list(map(int,mem)), final_lfsrs=words,
                trace_sha256=hashlib.sha256(path.read_bytes()).hexdigest())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stimulus-ms',type=float,default=3.)
    parser.add_argument('--duration-ms',type=float,default=6.)
    parser.add_argument('--output',type=Path,default=ROOT/'build/verification/logical_inference')
    args = parser.parse_args()
    assert 0 < args.stimulus_ms < args.duration_ms
    work = args.output.resolve();work.mkdir(parents=True,exist_ok=True)
    matrix = json.loads((ROOT/'models/simscape/sky130_localisation_matrix.json').read_text())
    masks = [(sum(row[2*j]<<j for j in range(8)),sum(row[2*j+1]<<j for j in range(8)))
             for row in matrix['binary_columns']]
    package = 'library ieee; use ieee.std_logic_1164.all; package test_matrix_pkg is\n'
    package += 'type rows_t is array(0 to 7) of std_logic_vector(7 downto 0);\n'
    for i,name in enumerate(('MATRIX_EXC','MATRIX_INH')):
        package += f'constant {name}:rows_t:=('+','.join(f'x"{v[i]:02X}"' for v in masks)+');\n'
    (work/'test_matrix_pkg.vhd').write_text(package+'end package;\n')
    sources = [ROOT/'hardware/rtl/diana_event'/f for f in ('diana_event_neuron.vhd','diana_leak_timer.vhd','diana_localisation_bank.vhd')]
    sources += [ROOT/'hardware/rtl/diana_inference'/f for f in ('diana_inference_controller.vhd','diana_localisation_inference.vhd')]
    sources += [ROOT/'hardware/rtl/diana_crossbar'/f for f in ('crossbar_read_sequencer.vhd','diana_crossbar_inference.vhd')]
    sources += [work/'test_matrix_pkg.vhd',Path(__file__).with_name('logical_inference_tb.vhd')]
    def run(*cmd): subprocess.run(cmd,cwd=work,check=True)
    run('ghdl','-a','--std=08',*map(str,sources))
    started = time.monotonic();cases=[]
    for index,(case,angle,phase,seed) in enumerate([
            ('low_white',0.,0,44257),('full_white',30.,17,47947),('snr0',-60.,31199,19984)]):
        t,_,s = events(prepare(1105622+index,case),case,angle)
        t = np.rint(t/10).astype(np.int64)
        keep = t < round(args.stimulus_ms*100000)
        t,s = t[keep],s[keep]
        stimuli = defaultdict(int)
        assert len(set(zip(t.tolist(),s.tolist()))) == len(t)
        for c,node in zip(t,s): stimuli[int(c)] |= 1<<int(node)
        stim = work/f'stimulus_{index}.txt'
        stim.write_text(''.join(f'{c} {m}\n' for c,m in sorted(stimuli.items())))
        trace = work/f'network_{index}.csv'
        end = round(args.duration_ms*100000)
        run('ghdl','-r','--std=08','logical_inference_tb',f'-gSTIMULUS_FILE={stim}',
            f'-gTRACE_FILE={trace}',f'-gFINAL_CYCLE={end}',f'-gPHASE_CYCLES={phase}',
            f'-gBASE_SEED={seed}','--assert-level=error')
        result = dict(case=case,angle_deg=angle,raw_auditory_events=len(t),**audit(trace,matrix,phase,seed,end))
        # Dispatch precedes physical row acceptance by one 10 ns clock.
        # Therefore this event engine's dispatch-to-consume delay is 3010 ns;
        # another 3010 ns covers hold, break and the next dispatch handshake.
        raw = _simulate(t*10,np.ones(len(t),dtype=np.int64),s,
            np.array(matrix['binary_columns'],dtype=np.int64),np.array([3,3]+[7]*6+[2,2],dtype=np.int64),
            2,3010,3010,30,312000,phase*10,224,1,-16,seed,True,0,
            0,end*10,256,10,True,50000,
            np.array(matrix['row_logical_nodes'],dtype=np.int64),
            np.array(matrix['destination_logical_nodes'],dtype=np.int64))
        actual = np.genfromtxt(trace,delimiter=',',names=True,dtype=np.int64)
        for kind,field in ((1,'dispatch'),(2,'valid')):
            oracle = [(int(v[0]//10),int(v[2])) for v in raw[8] if v[1]==kind]
            observed = [(int(v['cycle']),int(v['row'])) for v in actual if v[field]]
            assert observed == oracle, (kind,'Python dispatch/consume schedule')
        oracle_spikes = sorted((int(v[0]//10),int(v[2])) for v in raw[8] if v[1]==4)
        observed_spikes = sorted((int(v['cycle']),j) for v in actual for j in range(10) if v['spikes']>>j&1)
        assert observed_spikes == oracle_spikes
        assert np.array_equal(raw[3],raw[4])
        assert list(map(int,raw[0])) == result['spike_counts_logical_order']
        assert list(map(int,raw[6])) == result['final_membranes']
        assert list(map(int,raw[7])) == result['final_lfsrs']
        assert int(raw[5][1]) == result['peak_pending']
        result['python_next_event_schedule_matches_rtl'] = True
        cases.append(result);print(json.dumps(result),flush=True)
    report = dict(passed=True,scope='Actual production RTL with delayed fixed-weight digital test fixture; Python arithmetic/state/feedback audit. No electrical plant or bearing-accuracy claim.',
        state_mode='fixed binary weights; dynamic six-bit neuronal state and stochastic leakage',
        comparator_assumption_s=1e-6,row_active_s=4e-6,consume_after_select_s=3e-6,minimum_all_rows_off_s=2e-6,
        stimulus_ms=args.stimulus_ms,duration_ms=args.duration_ms,wall_s=time.monotonic()-started,cases=cases)
    (work/'results.json').write_text(json.dumps(report,indent=2)+'\n')
    print('PASS logical inference, actual read timing and Python neuron-state audit',flush=True)

if __name__ == '__main__': main()
