"""Tune DIANA parameters at fixed 8x binary drive and a frozen ternary bank.

Only role thresholds and a shared gain/leak law change. Selection minimises
held-schedule angular error, not hemisphere classification or a slope target.
Raw trials stay in RAM; retain only selected settings, summaries and figures.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

import numpy as np

from model import Config, _simulate, bank_columns
from activity_sweep import fast_stimulus
from decoder import cross_validated, decode, errors
from train import ROOT, plt, schedules

PARAMS = ('auditory_threshold', 'hidden_threshold', 'output_threshold',
          'synaptic_gain', 'leak_period_ns', 'leak_prob', 'leak_step')
BASELINE = dict(zip(PARAMS, (12, 6, 3, 1, 1_000_000, 32768, 1)))
ANGLES = np.r_[np.arange(-60, -4, 5), np.arange(5, 61, 5)].astype(float)
FIXED = replace(Config(), input_packet_step_ns=12_500)
OUT = ROOT / 'optimised_8x'


def key(p):
    return tuple(int(p[name]) for name in PARAMS)


def valid(p):
    return (all(int(p[k]) == p[k] for k in PARAMS)
            and 1 <= p['synaptic_gain'] <= min(p[k] for k in PARAMS[:3])
            and max(p[k] for k in PARAMS[:3]) <= 32767
            and 1000 <= p['leak_period_ns']
            and 0 <= p['leak_prob'] <= 65536
            and 1 <= p['leak_step'] <= 32767)


def threshold_vector(p):
    if not valid(p):
        raise ValueError('Invalid neuronal parameters')
    return np.array([p['auditory_threshold']] * 2 +
                    [p['hidden_threshold']] * 6 + [p['output_threshold']] * 2,
                    dtype=np.int64)


def run_one(p, bank, events, seed, phase, trace=False,row_nodes=None,dest_nodes=None):
    """Run selected parameters, optionally mapping physical rows/column pairs."""
    if row_nodes is not None:
        row_nodes=np.asarray(row_nodes,dtype=np.int64)
        if not np.array_equal(np.sort(row_nodes),np.arange(bank.shape[0])):
            raise ValueError('Row mapping must contain each source neurone exactly once')
    if dest_nodes is not None:
        dest_nodes=np.asarray(dest_nodes,dtype=np.int64)
        if not np.array_equal(np.sort(dest_nodes),np.arange(2,bank.shape[1]//2+2)):
            raise ValueError('Column mapping must contain each destination neurone exactly once')
    raw = _simulate(*events, bank, threshold_vector(p), p['synaptic_gain'],
        FIXED.settle_ns, FIXED.hold_ns, FIXED.spike_latency_ns,
        p['leak_period_ns'], int(phase * p['leak_period_ns']), p['leak_prob'],
        p['leak_step'], FIXED.floor, seed, FIXED.independent_seeds, 0,
        FIXED.measurement_start_ns, FIXED.measurement_end_ns,
        FIXED.queue_capacity, FIXED.raw_pulse_width_ns, trace, FIXED.max_row_events,
        row_nodes,dest_nodes)
    if not np.array_equal(raw[3], raw[4]):
        raise RuntimeError('A captured source spike was not serviced')
    return raw


def measure(p, bank, angles, sch, cache=None):
    values = np.zeros((len(sch['seeds']), len(angles), 10), dtype=np.int64)
    pending = 0
    wait = busy = 0.
    sources = 0
    for i, seed in enumerate(sch['seeds']):
        config = replace(FIXED, seed=seed, initial_phase_ns=sch['onsets_ns'][i])
        for j, angle in enumerate(angles):
            token = (i, float(angle))
            if cache is not None and token in cache:
                events = cache[token]
            else:
                events = fast_stimulus(config, angle)
                if cache is not None:
                    cache[token] = events
            raw = run_one(p, bank, events, seed, sch['leak_fractions'][i])
            values[i, j] = raw[0]
            stats = raw[5]
            pending = max(pending, int(stats[1]))
            wait = max(wait, float(stats[3] / 1000))
            busy += stats[4] / (FIXED.measurement_end_ns - FIXED.measurement_start_ns)
            sources += int(raw[4].sum())
    return values, dict(max_pending=pending, max_wait_us=wait,
        mean_busy=float(busy / (len(angles) * len(sch['seeds']))),
        source_events=sources, all_serviced=True,
        mean_node_hz=(values.mean(axis=(0, 1)) / .2).tolist())


_BANK = _SCHEDULE = _GRID = _CACHE = None


def init_worker(weights, sch, angles):
    global _BANK, _SCHEDULE, _GRID, _CACHE
    _BANK = bank_columns(weights)
    _SCHEDULE = sch
    _GRID = np.asarray(angles)
    _CACHE = {}


def worker(p):
    try:
        counts, traffic = measure(p, _BANK, _GRID, _SCHEDULE, _CACHE)
        score = cross_validated(counts[:, :, -2:], _GRID)
        return dict(parameters=p, metrics=score, invalid=False,
                    max_pending=traffic['max_pending'])
    except ValueError as error:
        return dict(parameters=p, metrics={'loss': 1000.}, invalid=True,
                    reason=str(error))


def candidates(n, rng):
    result = {key(BASELINE): BASELINE.copy()}

    def add(p):
        if valid(p):
            result[key(p)] = p

    # Include the exact reference and deterministic one-coordinate neighbours.
    for name, values in [
        ('auditory_threshold', [6, 8, 10, 11, 13, 14, 16, 20, 24]),
        ('hidden_threshold', [2, 3, 4, 5, 7, 8, 10, 12]),
        ('output_threshold', [1, 2, 4, 5, 6, 8, 12]),
        ('synaptic_gain', [2, 3]),
        ('leak_period_ns', [25_000, 50_000, 100_000, 250_000, 500_000, 2_000_000, 4_000_000]),
        ('leak_prob', [0, 8192, 16384, 49152, 65536]),
        ('leak_step', [2, 4, 8])]:
        for value in values:
            add({**BASELINE, name: value})
    while len(result) < n:
        gain = int(rng.choice([1, 1, 1, 2, 2, 3, 4, 6, 8]))
        if rng.random() < .55:
            # Most samples search around the promising 12/6/3 operating regime.
            thresholds = np.maximum(gain, np.rint(np.array([12, 6, 3]) * gain *
                np.exp(rng.normal(0, .42, 3))).astype(int))
        else:
            thresholds = np.maximum(gain, rng.choice([2, 3, 4, 6, 8, 12, 16, 24, 32, 48], 3))
        add(dict(zip(PARAMS, [*map(int, thresholds), gain,
            int(rng.choice([25_000, 50_000, 100_000, 250_000, 500_000,
                            1_000_000, 2_000_000, 4_000_000])),
            int(rng.choice([0, 8192, 16384, 32768, 49152, 65536])),
            int(rng.choice([1, 1, 1, 2, 4, 8]))])))
    return list(result.values())[:n]


def neighbours(p):
    result = {}
    for name in PARAMS:
        if name.endswith('threshold'):
            values = [p[name] + d for d in [-2, -1, 1, 2]]
        elif name == 'synaptic_gain':
            values = [p[name] - 1, p[name] + 1]
        elif name == 'leak_period_ns':
            values = [int(p[name] * f) for f in [.65, .8, 1.25, 1.6]]
        elif name == 'leak_prob':
            values = [p[name] + d for d in [-16384, -8192, 8192, 16384]]
        else:
            values = [p[name] - 1, p[name] + 1]
        for value in values:
            trial = {**p, name: value}
            if valid(trial):
                result[key(trial)] = trial
    return list(result.values())


def search_stage(parameters, weights, sch, angles, workers, name, start):
    records = []
    with ProcessPoolExecutor(max_workers=workers,
            initializer=init_worker, initargs=(weights, sch, angles)) as pool:
        for i, record in enumerate(pool.map(worker, parameters, chunksize=4)):
            records.append(record)
            if (i + 1) % 64 == 0 or i + 1 == len(parameters):
                best = min(r['metrics']['loss'] for r in records)
                print(f'{name}: {i+1}/{len(parameters)}, best loss {best:.3f} deg; '
                      f'{time.perf_counter()-start:.1f}s', flush=True)
    return sorted(records, key=lambda r: r['metrics']['loss'])


def save_json(name, data):
    (OUT / name).write_text(json.dumps(data, indent=2, allow_nan=False) + '\n')


def figures(data, angles, chosen, results):
    plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10,
        'axes.spines.top': False, 'axes.spines.right': False,
        'axes.grid': True, 'grid.alpha': .16})
    profile = '/'.join(str(chosen[k]) for k in PARAMS[:3])
    details = (f'Thresholds {profile}; common gain {chosen["synaptic_gain"]}; '
               f'leak tick {chosen["leak_period_ns"]/1000:g} us, '
               f'p={chosen["leak_prob"]/65536:.3g}, step {chosen["leak_step"]}')
    fig, ax = plt.subplots(figsize=(10, 5.2), layout='constrained')
    for node, name, color in [(-2, 'Left', '#d45e24'), (-1, 'Right', '#1478ad')]:
        x = data['selected'][:, :, node]
        mean, sd = x.mean(0), x.std(0, ddof=1)
        ax.plot(angles, mean, color=color, label=name + ', selected')
        ax.fill_between(angles, np.maximum(0, mean-sd), mean+sd, color=color, alpha=.15)
        ax.plot(angles, data['baseline'][:, :, node].mean(0), color=color,
                ls='--', alpha=.65, label=name + ', original 8x / 12/6/3')
    ax.set(xlabel='Signed source angle (degrees; positive = right leads)',
           ylabel='Output spikes / 200 ms',
           title='Fixed 8x excitation and frozen 8 x 16 memory bank\n' + details)
    ax.legend(fontsize=8, ncol=2)
    fig.suptitle('64 fresh test schedules; shading +/-1 trial SD; 6 us readout', fontsize=11)
    fig.savefig(OUT / '01_output_counts.png', dpi=160, bbox_inches='tight')
    plt.close(fig)

    fig, axes = plt.subplots(2, 1, figsize=(10, 8), layout='constrained')
    valid_angles = np.abs(angles) >= 5
    x = angles[valid_angles]
    for name, color, ls, label in [('baseline', '#7a7a7a', '--', 'Original 8x / 12/6/3'),
                                 ('selected', '#1478ad', '-', 'Selected parameters')]:
        balance = data[name][:, :, -1] - data[name][:, :, -2]
        mean, sd = balance.mean(0), balance.std(0, ddof=1)
        axes[0].plot(angles, mean, color=color, ls=ls, label=label)
        if name == 'selected':
            axes[0].fill_between(angles, mean-sd, mean+sd, color=color, alpha=.15)
        pred = results[name]['predictions']
        for side in [x < 0, x > 0]:
            m, s = pred[:, side].mean(0), pred[:, side].std(0, ddof=1)
            axes[1].plot(x[side], m, color=color, ls=ls,
                label=f'{label}: MAE {results[name]["metrics"]["global_mae_deg"]:.2f} deg'
                if np.all(x[side] < 0) else None)
            if name == 'selected':
                axes[1].fill_between(x[side], m-s, m+s, color=color, alpha=.15)
    axes[0].axhline(0, color='#888', lw=.7)
    axes[0].set(ylabel='R - L spikes / 200 ms', title='Output count difference; no slope constraint')
    axes[1].plot([-60, 60], [-60, 60], color='#555', ls=':', label='Ideal bearing')
    axes[1].set(xlabel='Signed source angle (degrees)', ylabel='Decoded bearing (degrees)',
        title='Two-count bearing decoder; 32 separate calibration schedules\n'
              'Score excludes |angle| < 5 deg; no true-side information supplied')
    for ax in axes:
        ax.axvspan(-5, 5, color='#777', alpha=.08)
        ax.legend(fontsize=8, ncol=2)
    fig.savefig(OUT / '02_bearing.png', dpi=160, bbox_inches='tight')
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--workers', type=int, default=6)
    parser.add_argument('--candidates', type=int, default=2048)
    args = parser.parse_args()
    start = time.perf_counter()
    OUT.mkdir(exist_ok=True)
    frozen = (ROOT / 'selected_map.json').read_bytes()
    weights = np.asarray(json.loads(frozen)['weights'], dtype=np.int8)
    bank = bank_columns(weights)
    old = json.loads((ROOT / 'protocol.json').read_text())
    used = [s for k in ['train', 'development', 'calibration', 'test'] for s in old[k]['seeds']]
    protocol = {}
    for name, seed, n in [('training', 20261028701, 6), ('development', 20261028702, 16),
                           ('calibration', 20261028703, 32), ('test', 20261028704, 64)]:
        protocol[name] = schedules(seed, n, used)
        used += protocol[name]['seeds']
    save_json('protocol.json', dict(**protocol, baseline=BASELINE, parameters=list(PARAMS),
        fixed=dict(excitation_spacing_ns=12500, tone_hz=300, spacing_m=.225,
            readout_ns=6000, hold_ns=50, observation_ms=200, membrane_floor=-16,
            bank_sha256=hashlib.sha256(weights.tobytes()).hexdigest()),
        loss='0.5 global signed-bearing MAE + 0.5 conditional within-side MAE, '
             'on equal-weight angles -60..-5 and +5..+60. '
             'Held-schedule two-count Gaussian template decoder. No slope or sign constraint. '
             'Global decoder receives no true side; conditional term is a training diagnostic.',
        stages='Random/structured coarse search; local refinement; 40 finalists plus baseline '
               'on development schedules; select before separate calibration and 64 test schedules.',
        constraints='Role thresholds tied within each role. All 10 share gain and leakage law. '
                    'Gain <= every threshold. Binary E/I, frozen map, same controller. '
                    'Overflow, non-drain and unserviced spikes are rejected.',
        limitations='Ideal noiseless 300 Hz input. Distinct LFSR states, same recurrence. '
                    'Bounded search, not proof of a global optimum or hardware validation.'))
    # Compile the unchanged engine in the parent before numeric workers fork.
    measure(BASELINE, bank, np.array([30.]), {k: v[:1] for k, v in protocol['training'].items()})
    rng = np.random.default_rng(20261028700)
    coarse = search_stage(candidates(args.candidates, rng), weights, protocol['training'],
                          ANGLES, args.workers, 'Coarse', start)
    visited = {key(r['parameters']) for r in coarse}
    local = {}
    # Refine several different operating regimes, not just a lucky best sample.
    for record in [r for r in coarse if not r['invalid']][:12]:
        for p in neighbours(record['parameters']):
            if key(p) not in visited:
                local[key(p)] = p
    fine = search_stage(list(local.values()), weights, protocol['training'], ANGLES,
                        args.workers, 'Local', start) if local else []
    ranked = sorted(coarse + fine, key=lambda r: r['metrics']['loss'])
    finalists = [r['parameters'] for r in ranked if not r['invalid']][:40]
    if key(BASELINE) not in [key(p) for p in finalists]:
        finalists.append(BASELINE.copy())
    development = search_stage(finalists, weights, protocol['development'], ANGLES,
                               args.workers, 'Development', start)
    selected = development[0]['parameters']
    save_json('selection.json', dict(selected=selected,
        baseline_development=next(r for r in development if key(r['parameters']) == key(BASELINE)),
        selected_development=development[0], candidates_evaluated=len(coarse)+len(fine),
        invalid_candidates=sum(r['invalid'] for r in coarse+fine),
        selected_before_test=True, original_map_unchanged=True))
    print('SELECTED ' + json.dumps(selected), flush=True)
    all_angles = np.arange(-60, 61, dtype=float)
    mask = np.abs(all_angles) >= 5
    data, results = {}, {}
    for name, p in [('baseline', BASELINE), ('selected', selected)]:
        calibration, _ = measure(p, bank, ANGLES, protocol['calibration'])
        observations, traffic = measure(p, bank, all_angles, protocol['test'])
        prediction, conditional = decode(calibration[:, :, -2:], ANGLES,
                                         observations[:, mask, -2:], all_angles[mask])
        metrics = {**errors(prediction, conditional, all_angles[mask]), **traffic}
        data[name] = observations
        results[name] = dict(predictions=prediction, metrics=metrics)
        print(name.upper() + ' ' + json.dumps(metrics), flush=True)
    figures(data, all_angles, selected, results)
    with (OUT / 'angular_summary.csv').open('w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['case', 'angle_deg', 'left_mean', 'right_mean', 'left_sd', 'right_sd',
                         'balance_mean', 'balance_sd'])
        for name, x in data.items():
            for j, angle in enumerate(all_angles):
                balance = x[:, j, -1] - x[:, j, -2]
                writer.writerow([name, angle, *x[:, j, -2:].mean(0),
                                 *x[:, j, -2:].std(0, ddof=1), balance.mean(), balance.std(ddof=1)])
    if (ROOT / 'selected_map.json').read_bytes() != frozen:
        raise RuntimeError('Frozen map changed')
    save_json('summary.json', dict(selected_parameters=selected, baseline_parameters=BASELINE,
        results={k: r['metrics'] for k, r in results.items()},
        elapsed_s=time.perf_counter()-start, test_trials=64,
        map_sha256=hashlib.sha256(weights.tobytes()).hexdigest(), weights_unchanged=True,
        controller_unchanged=True, excitation_multiplier=8,
        optimiser_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        engine_sha256=hashlib.sha256((ROOT / 'model.py').read_bytes()).hexdigest()))
    print('COMPLETE', flush=True)


if __name__ == '__main__':
    main()
