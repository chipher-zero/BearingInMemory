#!/usr/bin/env python3
"""Replay GHDL controller/sequencer controls through the native SPICE array.

No schematic changes. Reconstruct a test-only initial state from the prior
actual programming results, or use an explicit checkerboard stress fixture.
Run via run_eda.sh after hardware/rtl/diana_crossbar/tb/check_read_path.py.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path
import numpy as np
import verify_operations as ops

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def edge_wave(times, values, rise=100e-9):
    """Finite slew, including commands shorter than a full slew interval."""
    points = [(0., float(values[0]))]
    for t, value in zip(times[1:], values[1:]):
        value = float(value)
        if value == points[-1][1]:
            continue
        if t < points[-1][0]:
            end_t, end_v = points.pop()
            start_t, start_v = points[-1]
            current = start_v+(end_v-start_v)*(t-start_t)/(end_t-start_t)
        else:
            current = points[-1][1]
        if t > points[-1][0]:
            points.append((float(t), current))
        points.append((float(t+rise), value))
    return ops.pwl(points)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--trace', type=Path, default=ROOT/'build/verification/read_path/array_trace.csv')
    p.add_argument('--fixture', choices=['programmed', 'checker', 'localisation'], default='programmed')
    p.add_argument('--corner', choices=['tt', 'ff', 'ss', 'fs', 'sf'], default='tt')
    p.add_argument('--temperature', type=float, default=26.85)
    p.add_argument('--step-ns', type=float, default=20.)
    p.add_argument('--analyse-only', action='store_true', help='Check and analyse an existing matching deck/log/CSV without rerunning SPICE')
    args = p.parse_args()
    trace = np.genfromtxt(args.trace, delimiter=',', names=True)
    times = trace['time_ns']*1e-9
    name = f'rtl_read_{args.fixture}_{args.corner}_{args.temperature:g}_step{args.step_ns:g}'.replace('.', 'p').replace('-', 'n')
    ops.OUT = args.trace.parent/'spice'
    ops.OUT.mkdir(parents=True, exist_ok=True)
    evidence = ROOT/'build/sky130_operations/drive16_ref20mV/programmed_matrix.results.json'
    if not evidence.exists():
        evidence = ROOT/'results/spice/sky130_8x16/programmed_matrix.results.json'
    programmed = json.loads(evidence.read_text())['programmed_matrix']
    states = np.zeros((8, 16))
    expected = np.array(programmed['target'])
    if args.fixture == 'programmed':
        for o in programmed['observations']:
            if o['phase'] == 'write_pattern':
                states[o['row']] = o['selected_filaments_nm']
    elif args.fixture == 'checker':
        expected = np.array([[int((r+c)%2==0) for c in range(16)] for r in range(8)])
        states = np.where(expected, 4.9, 3.3)
    else:
        selected = json.loads((ROOT/'models/simscape/sky130_localisation_matrix.json').read_text())
        expected = np.array(selected['binary_columns'])
        states = np.where(expected, selected['LRS_initial_filament_nm'], selected['HRS_initial_filament_nm'])
    body = ops.library(states)
    # Inline PDK selection so a saved deck records its actual corner/temp.
    pdk = (HERE/'pdk_models.spice').read_text().replace('__tt.corner', '__'+args.corner+'.corner')
    pdk = pdk.replace('.temp 26.85', f'.temp {args.temperature:g}')
    body = body.replace(f'.include {HERE}/pdk_models.spice', pdk)
    body += 'VDD VDD 0 3.3\nVREAD VREAD 0 1.8\nVFORWARD FORWARD 0 1\n'
    body += 'VWL WL 0 '+edge_wave(times, .5*trace['bias_read'])+'\n'
    for r in range(8):
        body += f'VSL{r} SL{r} 0 '+edge_wave(times, (trace['row_select'].astype(int)>>r)&1)+'\n'
    for c in range(16):
        body += f'VEN{c} EN{c} 0 '+edge_wave(times, (trace['column_enable'].astype(int)>>c)&1)+'\n'
    body += 'XDUT '+' '.join('0' if port=='VSS' else port for port in ops.AUDIT['units']['SKY130_8x16']['ports'])+' SKY130_8x16\n'
    vectors = ops.array_vectors()
    stop = float(times[-1]+1e-6)
    if args.analyse_only:
        # Verify that the stored simulation is exactly this requested fixture.
        model_digest = hashlib.sha256(ops.MODEL.read_bytes()).hexdigest()
        snapshot = ops.OUT/('model_'+model_digest[:16]+'.spice')
        saved_body = body.replace(f'.include {ops.MODEL}', f'.include {snapshot}')
        assert (ops.OUT/(name+'.spice')).read_text().startswith(
            f'* {name}: actual xschem-emitted hierarchy\n'+saved_body)
        log = (ops.OUT/(name+'.log')).read_text()
        assert 'ngspice-46 done' in log and not re.search(r'warning|error|failed|timestep too small', log, re.I)
        csv = ops.OUT/(name+'.csv')
        assert csv.open().readline().split()[1:] == vectors
        data = np.loadtxt(csv, skiprows=1)
        assert data.shape[1]==len(vectors)+1 and np.isfinite(data).all() and data[-1,0]>=stop-1e-14
        x = {k:data[:,i+1] for i,k in enumerate(vectors)} | {'time':data[:,0]}
    else:
        x = ops.execute(name, body, vectors, stop, args.step_ns*1e-9)
    observations = []
    for i in np.flatnonzero(trace['column_valid']):
        t = times[i]
        row = int(trace['row_address'][i])
        expected_bits = expected[row]
        # Check a 20 ns receiving aperture around the consuming edge, then
        # every saved sample until row deselection (or a baseline bias fall).
        ending = np.flatnonzero((times>t) & ((trace['row_select']==0) | (trace['bias_read']==0)))[0]
        end = times[ending]
        checks = np.r_[t-10e-9, t, t+10e-9, x['time'][(x['time']>t)&(x['time']<end)]]
        raw = np.array([[ops.sample(x, q, f'v(SENSE{c})') for c in range(16)] for q in checks])
        bridge = np.array([[ops.sample(x, q, f'v(READ{c})') for c in range(16)] for q in checks])
        good = np.where(expected_bits, raw>=1.62, raw<=.18)
        mapped = all(round(ops.sample(x, t, f'v(EXC{j})'))==expected_bits[2*j]
                     and round(ops.sample(x, t, f'v(INH{j})'))==expected_bits[2*j+1] for j in range(8))
        margins = [(ops.sample(x, t, f'v(XDUT.BL{c})')-ops.sample(x, t, 'v(XDUT.REF)'))
                   *(1 if expected_bits[c] else -1) for c in range(16)]
        # Find the latest wrong raw comparator decision preceding this sample.
        # Held bias: read starts at row selection. Pulsed-bias baseline:
        # readiness is measured from that read's bias assertion instead.
        rise_indices = np.flatnonzero((trace['bias_read']==1) & np.r_[True, trace['bias_read'][:-1]==0])
        held_bias = len(rise_indices)==1
        if held_bias:
            row_starts = np.flatnonzero((trace['row_select']!=0) & np.r_[True, trace['row_select'][:-1]==0])
            start = times[row_starts[times[row_starts]<t][-1]]
        else:
            start = times[rise_indices[times[rise_indices]<t][-1]]
        idx = np.flatnonzero((x['time']>=start)&(x['time']<=t))
        raw_all = np.array([x[f'v(SENSE{c})'][idx] for c in range(16)]).T
        correct = np.where(expected_bits, raw_all>=1.62, raw_all<=.18).all(axis=1)
        bad = np.flatnonzero(~correct)
        first = bad[-1]+1 if len(bad) else 0
        ready = float(x['time'][idx[first]]-start) if first<len(idx) else None
        observations.append(dict(row=row,consume_time_s=float(t),read_start_s=float(start),
            expected=expected_bits.tolist(),observed=np.rint(bridge[0]).astype(int).tolist(),
            raw_at_consume_V=[ops.sample(x, t, f'v(SENSE{c})') for c in range(16)],
            latest_all_raw_valid_after_read_start_s=ready,min_input_margin_V=min(margins),
            checked_through_row_or_bias_off_s=float(end),mapping_pass=mapped,
            passed=bool(good.all() and np.array_equal(np.rint(bridge).astype(int),np.tile(expected_bits,(len(checks),1))) and mapped and min(margins)>0)))
    drift = max(abs(ops.sample(x, stop, f'v(XDUT.XARRAY.XR{r}C{c}.XMEM.lf)')-states[r,c]) for r in range(8) for c in range(16))
    expected_reads = int(np.count_nonzero(trace['column_valid']))
    result = dict(passed=bool(all(o['passed'] for o in observations) and len(observations)==expected_reads and expected_reads>0 and drift<1e-4),
        bias_mode="held" if held_bias else "pulsed",
        fixture=args.fixture,corner=args.corner,temperature_C=args.temperature,
        read_decisions=len(observations)*16,observations=observations,
        min_input_margin_V=min(o['min_input_margin_V'] for o in observations),
        max_filament_drift_nm=float(drift),initial_filaments_nm=states.tolist(),
        trace_sha256=hashlib.sha256(args.trace.read_bytes()).hexdigest(),
        programmed_evidence_sha256=hashlib.sha256(evidence.read_bytes()).hexdigest(),
        initial_state_mode=('selected localisation binary endpoints; directly initialized, not pulse programmed' if args.fixture=='localisation'
                            else 'measured programmed states' if args.fixture=='programmed' else 'directly initialized checkerboard'),
        scope='Open-loop replay of actual RTL commands. Programmed fixture reconstructs measured per-row programmed states; checker is explicitly initialized. Native actual MOS hierarchy, behavioural ReRAM/drivers. No closed-loop analogue/neuron co-simulation or full-array signoff.')
    (ops.OUT/(name+'.results.json')).write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ['observations','initial_filaments_nm']}), flush=True)
    if not result['passed']:
        raise SystemExit('FAIL actual array read replay')


if __name__ == '__main__':
    main()
