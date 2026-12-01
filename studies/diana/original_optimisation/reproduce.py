#!/usr/bin/env python3
"""Repeat the preserved two-stage DIANA search in a new build directory.

Historical source bytes and input protocols are verified before copying. The
optimisers write beside their own source, so they must never run in inputs/.
Each invocation reserves a fresh output directory and preserves failures.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, value):
    """Atomically update metadata; never truncate a completed stage log."""
    temporary = path.with_suffix(path.suffix + '.tmp')
    temporary.write_text(json.dumps(value, indent=2) + '\n')
    temporary.replace(path)


def verify_bundle():
    manifest = json.loads((HERE/'manifest.json').read_text())
    for relative, expected in manifest['files'].items():
        path = HERE/relative
        if not path.is_file() or digest(path) != expected:
            raise RuntimeError(f'Missing or changed reproduction input: {relative}')
    return manifest


def prepare(output, workers):
    """Reserve a new workspace under build/ without overwriting any prior run."""
    manifest = verify_bundle()
    output = output.resolve()
    if not output.is_relative_to((ROOT/'build').resolve()):
        raise ValueError('Output must be a fresh directory under this repository\'s build/')
    output.mkdir(parents=True, exist_ok=False)
    shutil.copytree(HERE/'inputs', output/'workspace')
    record = {
        'status': 'prepared', 'started_utc': datetime.now(timezone.utc).isoformat(),
        'workers': workers, 'python': sys.version,
        'bundle_manifest_sha256': digest(HERE/'manifest.json'),
        'input_sha256': {k: v for k, v in manifest['files'].items() if k.startswith('inputs/')},
        'scope': 'Historical warm-started numerical reproduction; no accepted evidence is edited.',
    }
    save(output/'run_record.json', record)
    return record


def compare(output):
    """Compare selections, protocols and complete raw-response summaries."""
    source = output/'workspace/experiments/diana/ternary_six'
    results = {}
    for stage, selection in [('mirrored_linear_8x', 'selected_map.json'),
                             ('stochastic_noise', 'selection.json')]:
        observed, reference = source/stage, HERE/'reference'/stage
        checks = {name: (observed/name).read_bytes() == (reference/name).read_bytes()
                  for name in ('protocol.json', 'angular_summary.csv', selection)}
        a, b = [json.loads((p/'summary.json').read_text()) for p in (observed, reference)]
        a.pop('elapsed_s', None)
        b.pop('elapsed_s', None)
        checks['summary_except_elapsed'] = a == b
        results[stage] = checks

    # Return the recovered map in the physical ordering shown in Figure 2.
    selected = json.loads((source/'mirrored_linear_8x/selected_map.json').read_text())
    rows, destinations = [0,2,3,4,7,6,5,1], [6,0,1,2,5,4,3,7]
    weights = [[selected['weights'][r][c] for c in destinations] for r in rows]
    binary = [[bit for cell in row for bit in (int(cell == 1), int(cell == -1))]
              for row in weights]
    parameters = json.loads((source/'stochastic_noise/selection.json').read_text())['selected']
    physical = json.loads((ROOT/'models/simscape/sky130_localisation_matrix.json').read_text())
    match = binary == physical['binary_columns']
    save(output/'recovered_configuration.json', {
        'rows': ['aL','N1','N2','N3','N6','N5','N4','aR'],
        'destinations': ['OL','N1','N2','N3','N6','N5','N4','OR'],
        'weights': weights, 'binary_columns': binary, 'parameters': parameters,
        'active_connections': sum(map(sum, binary)), 'matches_figure2': match,
        'arithmetic': 'Historical 16-bit selection. Later 8-bit leakage threshold is leak_prob/256.',
    })
    exact = match and all(all(checks.values()) for checks in results.values())
    save(output/'comparison.json', {'historical_stages': results,
                                   'physical_matrix_matches': match, 'all_checks_passed': exact})
    return exact


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers', type=int, default=6)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--verify', action='store_true', help='Check preserved bundle hashes without running optimisation')
    args = parser.parse_args()
    if args.workers < 1:
        parser.error('--workers must be positive')
    verify_bundle()
    if args.verify:
        print('PASS: reproduction sources, inputs, reference results and execution evidence match their hashes.')
        return
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    output = (args.output or ROOT/'build/original_optimisation'/stamp).resolve()
    record = prepare(output, args.workers)
    source = output/'workspace/experiments/diana/ternary_six'
    environment = dict(os.environ, OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1',
                       NUMBA_CACHE_DIR=str(output/'cache/numba'),
                       MPLCONFIGDIR=str(output/'cache/matplotlib'), PYTHONUNBUFFERED='1')
    commands = [['linear_bank.py', '--workers', str(args.workers), '--population', '96', '--generations', '80'],
                ['optimise_stochastic_noise.py', '--workers', str(args.workers), '--candidates', '1024']]
    print(f'Output: {output}', flush=True)
    try:
        for index, command in enumerate(commands, 1):
            record.update(status=f'running stage {index}', command=command)
            save(output/'run_record.json', record)
            # Stream progress to the terminal and retain the exact combined output.
            with (output/f'stage{index}.log').open('x') as log:
                process = subprocess.Popen([sys.executable, *command], cwd=source, env=environment,
                                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
                try:
                    for line in process.stdout:
                        print(line, end='', flush=True)
                        log.write(line)
                        log.flush()
                    code = process.wait()
                except BaseException:
                    process.terminate()
                    process.wait()
                    raise
            record[f'stage{index}_exit_code'] = code
            if code:
                raise RuntimeError(f'Stage {index} failed with exit code {code}; all files retained at {output}')
        exact = compare(output)
        record['status'] = 'complete: exact reproduction' if exact else 'complete: differences detected'
        save(output/'run_record.json', record)
        if not exact:
            raise RuntimeError('Reproduction differs; inspect comparison.json. No accepted result was replaced.')
        print('PASS: both historical stages and the 38-connection physical matrix reproduce exactly.', flush=True)
    except BaseException as error:
        record.update(status='stopped or failed; evidence preserved', error=str(error))
        save(output/'run_record.json', record)
        raise


if __name__ == '__main__':
    main()
