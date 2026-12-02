#!/usr/bin/env python3
"""Gaussian narrowband targets with paired, fixed broadband backgrounds.

Exploratory fixed-weight logical simulations only. Accepted data are read-only.
The output directory must be new. Every frequency has its own checkpoint.
"""
import argparse
from datetime import datetime, timezone
from concurrent.futures import ProcessPoolExecutor, as_completed
import hashlib
import json
import os
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / 'studies/diana/ternary_six')]
from noise_twin import FS, NFFT, waveform, positive_times, events
from studies.diana.miniaturised.engine import _simulate

CASES = ['clean', 'snr20', 'snr10', 'snr0']
TIMES = np.arange(NFFT) / FS


def digest(array):
    return hashlib.sha256(np.ascontiguousarray(array).tobytes()).hexdigest()


def prepare_target(wave_seed, frequency, sigma):
    # A single random complex envelope is translated in frequency. This keeps
    # the spectral offsets, phases and envelope paired across centre frequencies.
    spacing = FS / NFFT
    bins = np.arange(-int(np.floor(4 * sigma / spacing)), int(np.floor(4 * sigma / spacing)) + 1)
    offsets = bins * spacing
    rng = np.random.default_rng(wave_seed)
    coefficients = (rng.normal(size=len(bins)) + 1j * rng.normal(size=len(bins)))
    coefficients *= np.exp(-offsets**2 / (4 * sigma**2))
    spectrum = np.zeros(NFFT, dtype=complex)
    spectrum[bins % NFFT] = coefficients
    envelope = np.fft.ifft(spectrum) * NFFT
    source = np.real(envelope * np.exp(2j * np.pi * frequency * TIMES))
    source /= np.sqrt(np.mean(source**2))
    left = waveform(wave_seed ^ 0x6D13A9, 220, 880)
    right = waveform(wave_seed ^ 0x31C8F7, 220, 880)
    power = np.abs(coefficients)**2
    centroid = float(np.sum(offsets * power) / np.sum(power))
    spread = float(np.sqrt(np.sum((offsets - centroid)**2 * power) / np.sum(power)))
    prepared = dict(source=source, times=TIMES, pulses=positive_times(source),
                    background_left=left, background_right=right)
    info = dict(left_background_sha256=digest(left), right_background_sha256=digest(right),
                envelope_sha256=digest(envelope), target_sha256=digest(source),
                target_rms=float(np.sqrt(np.mean(source**2))),
                spectral_centroid_offset_hz=centroid, realised_spectral_sd_hz=spread)
    return prepared, info


def run_trial(job):
    frequency, sigma, trial, wave_seed, seed, phase, angles, matrix = job
    prepared, info = prepare_target(wave_seed, frequency, sigma)
    bank = np.array(matrix['binary_columns'], dtype=np.int64)
    rows = np.array(matrix['row_logical_nodes'], dtype=np.int64)
    destinations = np.array(matrix['destination_logical_nodes'], dtype=np.int64)
    thresholds = np.array([3, 3] + [7] * 6 + [2, 2], dtype=np.int64)
    counts = np.zeros((len(CASES), len(angles), 10), dtype=np.int64)
    # Reads, maximum pending queue, maximum wait (ns), captured source events.
    traffic = np.zeros((len(CASES), len(angles), 4), dtype=np.int64)
    for ci, case in enumerate(CASES):
        for ai, angle in enumerate(angles):
            t, kind, sources = events(prepared, 'low_white' if case == 'clean' else case, angle)
            t = np.rint(t / 20).astype(np.int64) * 20
            raw = _simulate(t, kind, sources, bank, thresholds, 2, 3020, 3020, 60,
                            312000, phase, 224, 1, -16, seed, True, 0,
                            50_000_000, 250_000_000, 256, 20, False, 50000, rows, destinations)
            if not np.array_equal(raw[3], raw[4]):
                raise RuntimeError(f'Events did not drain: {frequency}, {case}, {trial}, {angle}')
            if raw[5][1] > 256:
                raise RuntimeError('Queue overflow')
            counts[ci, ai] = raw[0]
            traffic[ci, ai] = [raw[5][0], raw[5][1], raw[5][3], raw[4].sum()]
    return trial, counts, traffic, info


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--frequencies', type=float, nargs='+', default=list(range(220, 881, 10)))
    parser.add_argument('--sigma', type=float, default=15)
    parser.add_argument('--trials', type=int, default=64)
    parser.add_argument('--angle-step', type=int, default=1)
    parser.add_argument('--workers', type=int, default=16)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    matrix_path = ROOT / 'models/simscape/sky130_localisation_matrix.json'
    protocol_path = ROOT / 'studies/diana/miniaturised/protocol.json'
    matrix = json.loads(matrix_path.read_text())
    schedule = json.loads(protocol_path.read_text())['test']
    assert 1 <= args.trials <= len(schedule['seeds'])
    angles = np.arange(-90, 91, args.angle_step, dtype=float)
    assert -40 in angles and 40 in angles and 0 in angles
    sources = [matrix_path, protocol_path, Path(__file__),
               ROOT / 'studies/diana/ternary_six/noise_twin.py',
               ROOT / 'studies/diana/miniaturised/engine.py',
               ROOT / 'studies/diana/lfsr_width/engine_8bit.py']
    config = dict(scope='Fixed-weight logical acoustic model (50 MHz); no electrical co-simulation.',
        date=datetime.now(timezone.utc).date().isoformat(), frequencies_hz=args.frequencies, cases=CASES,
        expected_target_power_spectrum='Gaussian exp(-(f-fc)^2/(2*sigma^2)); truncated at +/-4 sigma on fixed offset bins',
        target_power_sigma_hz=args.sigma, target_power_fwhm_hz=2*np.sqrt(2*np.log(2))*args.sigma,
        background='Independent left/right Gaussian white noise, 220-880 Hz; exact waveforms reused across target frequencies and SNRs within each trial.',
        snr_definition='Target and backgrounds separately normalised to unit RMS on full 65536-sample record; background amplitude 10^(-SNR/20).',
        target_pairing='Identical random complex envelope and frequency offsets translated to each centre frequency; unit RMS normalisation per target.',
        angles_deg=angles.tolist(), trials=args.trials, fs_hz=FS, samples=NFFT,
        schedule={key: value[:args.trials] for key, value in schedule.items()},
        count_window_ms=[50, 250], local_fit_interval_deg=[-40, 40],
        clock_grid_ns=20, dispatch_to_consume_ns=3020, minimum_dispatch_spacing_ns=6040,
        row_active_ns=4000, row_break_ns=2000, leak_period_ns=312000,
        thresholds=[3, 7, 2], synaptic_gain=2, leakage_threshold=224,
        weights_or_parameters_retuned=False, workers=args.workers,
        source_sha256={str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources})
    (args.output/'protocol.json').write_text(json.dumps(config, indent=2)+'\n')
    started = time.monotonic()
    print(f'Start: {len(args.frequencies)} frequencies x {len(CASES)} conditions x {args.trials} trials x {len(angles)} angles; {args.workers} workers', flush=True)
    reference_info = None
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for frequency in args.frequencies:
            t0 = time.monotonic()
            counts = np.zeros((len(CASES), args.trials, len(angles), 10), dtype=np.int64)
            traffic = np.zeros((len(CASES), args.trials, len(angles), 4), dtype=np.int64)
            metadata = [None] * args.trials
            futures = [pool.submit(run_trial, (frequency, args.sigma, i, schedule['wave_seeds'][i],
                       int(schedule['seeds'][i]), round(schedule['leak_fractions'][i]*312000/20)*20,
                       angles, matrix)) for i in range(args.trials)]
            for future in as_completed(futures):
                trial, trial_counts, trial_traffic, info = future.result()
                counts[:, trial] = trial_counts
                traffic[:, trial] = trial_traffic
                metadata[trial] = info
            if reference_info is None:
                reference_info = metadata
            else:
                for ref, info in zip(reference_info, metadata):
                    for key in ['left_background_sha256', 'right_background_sha256', 'envelope_sha256']:
                        assert ref[key] == info[key], f'Pairing changed: {key}'
            path = args.output / f'frequency_{frequency:g}Hz.npz'
            np.savez_compressed(path, counts=counts, traffic=traffic)
            path.with_suffix('.json').write_text(json.dumps(metadata, indent=2)+'\n')
            elapsed = time.monotonic()-started
            status = dict(last_frequency_hz=frequency, completed_frequencies=len(list(args.output.glob('frequency_*.npz'))),
                          total_frequencies=len(args.frequencies), elapsed_s=elapsed, all_serviced=True)
            (args.output/'progress.json').write_text(json.dumps(status, indent=2)+'\n')
            print(f'{frequency:g} Hz complete in {time.monotonic()-t0:.1f}s; elapsed {elapsed:.1f}s; peak pending {traffic[:,:,:,1].max()}', flush=True)
    (args.output/'completed.json').write_text(json.dumps(dict(completed=True, elapsed_s=time.monotonic()-started), indent=2)+'\n')


if __name__ == '__main__':
    main()
