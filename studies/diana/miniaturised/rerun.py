"""Final physical-order rerun with explicit 6-bit membrane and 8-bit LFSR."""
from __future__ import annotations
import argparse
from concurrent.futures import ProcessPoolExecutor
import csv
import hashlib
import json
from pathlib import Path
import sys
import time
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / 'studies/diana/ternary_six'
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(SOURCE))
from model import _simulate as engine16, bank_columns
from optimise_activity import FIXED, threshold_vector, run_one
from noise_twin import CASES, prepare, events
from optimise_multifrequency import fit_slope, score
from studies.diana.miniaturised.engine import _simulate as engine8, advance_lfsr

OUT = Path(__file__).resolve().parent
PRIOR = SOURCE / 'stochastic_noise/symmetric_order'
SETUP = json.loads((PRIOR/'selected_setup.json').read_text())
PROTOCOL = json.loads((PRIOR/'protocol.json').read_text())
P = SETUP['parameters']
BANK = bank_columns(SETUP['weights'])
ROWS = np.asarray(SETUP['row_logical_nodes'], dtype=np.int64)
DESTS = np.asarray(SETUP['destination_logical_nodes'], dtype=np.int64)


def run(bits, stimulus, seed, phase):
    engine = engine16 if bits == 16 else engine8
    raw = engine(*stimulus, BANK, threshold_vector(P), P['synaptic_gain'],
        FIXED.settle_ns, FIXED.hold_ns, FIXED.spike_latency_ns,
        P['leak_period_ns'], int(phase*P['leak_period_ns']),
        57344 if bits == 16 else 224, P['leak_step'], FIXED.floor,
        seed, True, 0, FIXED.measurement_start_ns, FIXED.measurement_end_ns,
        FIXED.queue_capacity, FIXED.raw_pulse_width_ns, False,
        FIXED.max_row_events, ROWS, DESTS)
    if not np.array_equal(raw[3], raw[4]):
        raise RuntimeError('Captured event was not serviced')
    if np.any(raw[6] < -16) or np.any(raw[6] >= threshold_vector(P)):
        raise RuntimeError('Stored membrane invariant failed')
    return raw


def task(job):
    case, angles, schedule = job
    counts = np.zeros((2, len(schedule['seeds']), len(angles), 10), dtype=np.int64)
    traffic = [dict(max_pending=0, max_wait_us=0., busy=0., source_events=0) for _ in range(2)]
    for i, seed in enumerate(schedule['seeds']):
        prepared = prepare(schedule['wave_seeds'][i], case)
        for j, angle in enumerate(angles):
            stimulus = events(prepared, case, angle)
            for b,bits in enumerate((16,8)):
                raw = run(bits, stimulus, seed, schedule['leak_fractions'][i])
                counts[b,i,j] = raw[0]
                s,t = raw[5],traffic[b]
                t['max_pending'] = max(t['max_pending'], int(s[1]))
                t['max_wait_us'] = max(t['max_wait_us'], float(s[3]/1000))
                t['busy'] += float(s[4]/200_000_000)
                t['source_events'] += int(raw[4].sum())
    return case, counts, traffic


def evaluate(angles, schedule, cases, workers, label):
    jobs = [(case,angles,{k:v[i:i+4] for k,v in schedule.items()})
            for case in cases for i in range(0,len(schedule['seeds']),4)]
    collected = {case:[] for case in cases}
    traffic = [dict(max_pending=0,max_wait_us=0.,busy=0.,source_events=0,all_serviced=True) for _ in range(2)]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for n,(case,counts,ts) in enumerate(pool.map(task,jobs),1):
            collected[case].append(counts)
            for b in range(2):
                for k in ('max_pending','max_wait_us'):
                    traffic[b][k] = max(traffic[b][k],ts[b][k])
                for k in ('busy','source_events'):
                    traffic[b][k] += ts[b][k]
            if n%16 == 0 or n == len(jobs):
                print(f'{label}: {n}/{len(jobs)} paired batches',flush=True)
    data = np.stack([np.concatenate(collected[case],axis=1) for case in cases],axis=1)
    for t in traffic:
        t['mean_busy'] = t.pop('busy')/(len(cases)*len(schedule['seeds'])*len(angles))
    return data,traffic


def verify_compact_results():
    def read(path,selector):
        with path.open(newline='') as f:
            return {(r['case'],float(r['angle_deg'])):r for r in csv.DictReader(f) if selector(r)}
    prior=read(PRIOR/'angular_summary.csv',lambda r:r['configuration']=='stochastic')
    previous8=read(SOURCE.parent/'lfsr_width/angular_summary.csv',lambda r:r['lfsr_bits']=='8')
    rerun16=read(OUT/'angular_summary.csv',lambda r:r['lfsr_bits']=='16')
    rerun8=read(OUT/'angular_summary.csv',lambda r:r['lfsr_bits']=='8')
    assert prior.keys()==rerun16.keys()==rerun8.keys()==previous8.keys()
    fields=['left_mean','right_mean','balance_mean','balance_sd']
    for key in prior:
        for field in fields+['left_sd','right_sd']:
            assert float(prior[key][field])==float(rerun16[key][field]),(key,field)
        for field in fields:
            assert float(previous8[key][field])==float(rerun8[key][field]),(key,field)
    return dict(baseline_all_angular_means_and_sds_match_saved_report=True,
        miniature_all_angular_means_and_balance_sds_match_previous_8bit_check=True,
        comparison_case_angle_points=len(prior))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers',type=int,default=6)
    args = parser.parse_args()
    started = time.perf_counter()
    frozen = {p:p.read_bytes() for p in (PRIOR/'selected_setup.json',PRIOR/'protocol.json',PRIOR/'summary.json')}
    reference = engine16.py_func.__code__.co_filename
    # Only state-container widths, seed modulus and imported state operations
    # differ; verify the controller/event engine has no unrelated changes.
    import inspect
    expected_source = inspect.getsource(engine16.py_func).replace('%65535','%255')
    expected_source = expected_source.replace('v = np.zeros(nnode,dtype=np.int64)', 'v = np.zeros(nnode,dtype=np.int8)')
    expected_source = expected_source.replace('lfsr = np.empty(nnode,dtype=np.int64)', 'lfsr = np.empty(nnode,dtype=np.uint8)')
    assert inspect.getsource(engine8.py_func) == expected_source
    advance = advance_lfsr.py_func
    periods = []
    for seed in range(1,256):
        value,seen,accepted = seed,set(),0
        while value not in seen:
            seen.add(value)
            accepted += value < 224
            value = advance(value)
        assert value == seed and len(seen) == 255 and 0 not in seen
        assert accepted == 223
        periods.append(len(seen))
    stimulus = events(prepare(PROTOCOL['test']['wave_seeds'][0],'low_white'),'low_white',30.)
    original = run_one(P,BANK,stimulus,PROTOCOL['test']['seeds'][0],
                       PROTOCOL['test']['leak_fractions'][0],row_nodes=ROWS,dest_nodes=DESTS)
    assert all(np.array_equal(a,b) for a,b in zip(original,run(16,stimulus,
        PROTOCOL['test']['seeds'][0],PROTOCOL['test']['leak_fractions'][0])))
    print('PASS: all 255 seeds have period 255; 223/255 draws accept leak. '
          'Baseline call matches the original run_one.',flush=True)
    calibration_angles = np.arange(-90,91,5,dtype=float)
    angles = np.arange(-90,91,dtype=float)
    cases = [c[0] for c in CASES]
    calibration,_ = evaluate(calibration_angles,PROTOCOL['calibration'],cases[:4],args.workers,'calibration')
    slopes = [fit_slope(a,calibration_angles) for a in calibration]
    old_summary = json.loads(frozen[PRIOR/'summary.json'])
    assert abs(slopes[0]-old_summary['results']['stochastic']['slope']) < 1e-10
    data,traffic = evaluate(angles,PROTOCOL['test'],cases,args.workers,'test')
    metrics = [score(a,angles,k_fixed=k) for a,k in zip(data,slopes)]
    assert abs(metrics[0]['global_mae_deg']-old_summary['results']['stochastic']['global_mae_deg']) < 1e-10
    mask = abs(angles)>=5
    errors = [np.abs((a[:,:,:,-1]-a[:,:,:,-2])/k-angles[None,None,:])[:,:,mask]
              for a,k in zip(data,slopes)]
    # Resample entire matched waveform/schedule identities: cases and angles
    # within a waveform are correlated and must not be treated as independent.
    paired = (errors[1]-errors[0]).mean(axis=(0,2))
    indices = np.random.default_rng(20261029).integers(0,len(paired),(20000,len(paired)))
    ci = np.quantile(paired[indices].mean(1),[.025,.975])
    per_case_delta = np.asarray(metrics[1]['per_frequency_mae_deg'])-metrics[0]['per_frequency_mae_deg']
    dominance_delta = np.asarray(metrics[1]['trial_dominance_fraction'])-metrics[0]['trial_dominance_fraction']
    # Explicit engineering screening margins; these are not previously agreed
    # application acceptance criteria or proof of statistical equivalence.
    screen = bool(ci[1] <= 1. and per_case_delta.max() <= 1. and dominance_delta.min() >= -.005)
    summary = dict(widths=[16,8],parameters=P,comparator_thresholds=[57344,224],
        exact_leak_fractions=[57343/65535,223/255],period_ticks=[65535,255],
        period_ms=[65535*.312,255*.312],slopes=slopes,results=metrics,traffic=traffic,
        paired_mae_delta_deg=float(paired.mean()),paired_waveform_bootstrap_95pct_ci_deg=ci.tolist(),
        per_condition_mae_delta_deg=per_case_delta.tolist(),
        per_condition_dominance_delta=dominance_delta.tolist(),
        engineering_screen=dict(max_mae_increase_deg=1.,max_dominance_loss=.005,passes=screen),
        samples_per_clean_calibration_band=32,test_samples_per_condition=64,
        angles_deg=angles.tolist(),cases=cases,
        seed_mapping_8bit='((base_seed + 7919*logical_id - 1) % 255) + 1',
        distinct_8bit_test_base_seeds=len({((v-1)%255)+1 for v in PROTOCOL['test']['seeds']}),
        parameters_retuned=False,previous_schedules_reused=True,raw_trials_retained=False,
        membrane_bits=[16,6],lfsr_bits=[16,8],intermediate_bits=7,
        explicit_six_bit_storage=True,overflow_on_every_membrane_write=True,
        reference_sha256=hashlib.sha256(Path(reference).read_bytes()).hexdigest(),
        candidate_sha256=hashlib.sha256((OUT/'engine.py').read_bytes()).hexdigest(),
        protocol_sha256=hashlib.sha256(frozen[PRIOR/'protocol.json']).hexdigest(),
        elapsed_s=time.perf_counter()-started)
    previous_width = json.loads((SOURCE.parent/'lfsr_width/summary.json').read_text())
    assert abs(metrics[1]['global_mae_deg']-previous_width['results'][1]['global_mae_deg']) < 1e-10
    summary['matches_previous_8bit_mae_exactly'] = True
    summary['setup'] = SETUP
    summary['previous_width_study_sha256'] = hashlib.sha256((SOURCE.parent/'lfsr_width/summary.json').read_bytes()).hexdigest()
    (OUT/'protocol.json').write_text(json.dumps(PROTOCOL,indent=2)+'\n')
    with (OUT/'angular_summary.csv').open('w',newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['lfsr_bits','case','angle_deg','left_mean','right_mean','balance_mean','balance_sd','left_sd','right_sd'])
        for b,bits in enumerate((16,8)):
            for c,case in enumerate(cases):
                for j,angle in enumerate(angles):
                    balance = data[b,c,:,j,-1]-data[b,c,:,j,-2]
                    writer.writerow([bits,case,angle,*data[b,c,:,j,-2:].mean(0),balance.mean(),balance.std(ddof=1),*data[b,c,:,j,-2:].std(0,ddof=1)])
    summary.update(verify_compact_results())
    (OUT/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    assert all(p.read_bytes() == content for p,content in frozen.items())
    print('COMPLETE '+json.dumps(dict(slopes=slopes,mae_deg=[m['global_mae_deg'] for m in metrics],
        paired_delta_deg=float(paired.mean()),ci=ci.tolist(),screen_passes=screen,
        elapsed_s=summary['elapsed_s'])),flush=True)


if __name__ == '__main__':
    main()
