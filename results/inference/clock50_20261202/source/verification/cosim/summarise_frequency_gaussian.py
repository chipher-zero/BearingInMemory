#!/usr/bin/env python3
"""Descriptive frequency-response statistics from checkpoints; no angle decoder."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np


def fit_trials(balance, angles, limit):
    mask = np.abs(angles) <= limit
    x = angles[mask]
    x = x - x.mean()
    y = balance[..., mask]
    slopes = np.sum(y * x, axis=-1) / np.sum(x*x)
    mean = balance.mean(axis=1)[..., mask]
    predicted = slopes.mean(axis=1)[:, None] * x + mean.mean(axis=-1)[:, None]
    total = np.sum((mean - mean.mean(axis=-1)[:, None])**2, axis=-1)
    r2 = 1 - np.sum((mean - predicted)**2, axis=-1) / total
    return slopes, r2


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    args = parser.parse_args()
    config = json.loads((args.directory/'protocol.json').read_text())
    angles = np.array(config['angles_deg'])
    n = config['trials']
    weights = np.random.default_rng(20261130).multinomial(n, np.full(n, 1/n), size=10000) / n
    results = []
    baseline = None
    global_reads = 0
    max_pending = 0
    max_wait_ns = 0
    hashes = {}
    expected_meta = None
    for frequency in config['frequencies_hz']:
        path = args.directory / f'frequency_{frequency:g}Hz.npz'
        if not path.exists():
            continue
        hashes[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
        with np.load(path) as data:
            counts = data['counts']
            traffic = data['traffic']
        assert counts.shape == (4, n, len(angles), 10)
        assert np.array_equal(traffic[..., 0], traffic[..., 3])
        assert traffic[..., 1].max() <= 256
        global_reads += int(traffic[..., 0].sum())
        max_pending = max(max_pending, int(traffic[..., 1].max()))
        max_wait_ns = max(max_wait_ns, int(traffic[..., 2].max()))
        metadata = json.loads(path.with_suffix('.json').read_text())
        if expected_meta is None:
            expected_meta = metadata
        for ref, info in zip(expected_meta, metadata):
            for key in ['envelope_sha256', 'left_background_sha256', 'right_background_sha256']:
                assert ref[key] == info[key]
            assert abs(info['target_rms'] - 1) < 1e-12
        balance = counts[..., 9] - counts[..., 8]
        slopes, r2 = fit_trials(balance, angles, 40)
        slopes20, r220 = fit_trials(balance, angles, 20)
        slopes30, r230 = fit_trials(balance, angles, 30)
        if baseline is None:
            baseline = slopes.copy()
        mean, sd = balance.mean(axis=1), balance.std(axis=1, ddof=1)
        bootstrap = slopes @ weights.T
        difference = (slopes - baseline) @ weights.T
        for ci, case in enumerate(config['cases']):
            nz = angles != 0
            oriented = balance[ci][:, nz] * np.sign(angles[nz])
            row = dict(frequency_hz=frequency, case=case,
                slope=float(slopes[ci].mean()), slope_trial_sd=float(slopes[ci].std(ddof=1)),
                slope_ci95_low=float(np.percentile(bootstrap[ci], 2.5)),
                slope_ci95_high=float(np.percentile(bootstrap[ci], 97.5)),
                difference_from_220hz=float((slopes[ci] - baseline[ci]).mean()),
                difference_ci95_low=float(np.percentile(difference[ci], 2.5)),
                difference_ci95_high=float(np.percentile(difference[ci], 97.5)),
                mean_curve_r2=float(r2[ci]), slope_pm20=float(slopes20[ci].mean()),
                mean_curve_r2_pm20=float(r220[ci]), slope_pm30=float(slopes30[ci].mean()),
                mean_curve_r2_pm30=float(r230[ci]),
                mean_reversed_steps=int(np.sum(np.diff(mean[ci]) < 0)),
                hemisphere_correct_percent=float(np.mean(oriented > 0) * 100),
                wrong_side=int(np.sum(oriented < 0)), tied=int(np.sum(oriented == 0)),
                mean_sign_correct_fraction=float(np.mean(mean[ci, nz]*np.sign(angles[nz]) > 0)),
                mean_peak_difference=float(mean[ci].max()),
                mean_peak_angle=float(angles[np.argmax(mean[ci])]),
                max_queue_pending=int(traffic[ci, ..., 1].max()),
                max_wait_us=float(traffic[ci, ..., 2].max()/1000))
            for angle in [0, 5, 10, 40, 60, 90]:
                ai = int(np.where(angles == angle)[0][0])
                row[f'balance_at_{angle}deg'] = float(mean[ci, ai])
                row[f'balance_sd_at_{angle}deg'] = float(sd[ci, ai])
            results.append(row)
    if not results:
        raise SystemExit('No completed checkpoints')
    with (args.directory/'slope_summary.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(results[0]))
        writer.writeheader()
        writer.writerows(results)
    report = dict(scope=config['scope'], completed_frequencies=len(hashes),
        requested_frequencies=len(config['frequencies_hz']),
        completed=len(hashes)==len(config['frequencies_hz']),
        fit='OLS with free intercept on mean OR-OL over -40 to +40 degrees, including zero; slope is also the mean of per-trial slopes.',
        units='Difference in output spike counts per degree per 200 ms observation window',
        uncertainty='Pointwise 95% percentile bootstrap CI of mean slope; 10000 paired resamples of whole trial identities; not simultaneous across frequencies.',
        fixed_background_and_envelope_hashes_verified=True,
        traffic=dict(reads=global_reads, max_pending=max_pending, max_wait_us=max_wait_ns/1000, all_serviced=True),
        dataset_sha256=hashes, rows=results)
    (args.directory/'summary.json').write_text(json.dumps(report, indent=2)+'\n')
    print(f'Completed {len(hashes)}/{len(config["frequencies_hz"])} frequencies; {global_reads:,} reads; queue max {max_pending}; wait max {max_wait_ns/1000:.2f} us')
    for case in config['cases']:
        rows = [r for r in results if r['case'] == case]
        lo, hi = min(rows, key=lambda r:r['slope']), max(rows, key=lambda r:r['slope'])
        print(f'{case}: slope min {lo["slope"]:.4f} @ {lo["frequency_hz"]:g} Hz; max {hi["slope"]:.4f} @ {hi["frequency_hz"]:g} Hz; R2 range {min(r["mean_curve_r2"] for r in rows):.4f}-{max(r["mean_curve_r2"] for r in rows):.4f}')


if __name__ == '__main__':
    main()
