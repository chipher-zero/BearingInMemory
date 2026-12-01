#!/usr/bin/env python3
"""Run digital READ_ROW checks; retain traces/waves for inspection, no EDA needed."""
import argparse
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[4]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--route', type=int, default=200)
    parser.add_argument('--window', type=int, default=200)
    parser.add_argument('--settle', type=int, default=100)
    parser.add_argument('--break-cycles', type=int, default=200)
    parser.add_argument('--output', type=Path, default=ROOT/'build/verification/read_path')
    args = parser.parse_args()
    build = args.output.resolve()
    build.mkdir(parents=True, exist_ok=True)
    def run(*cmd, **kwargs):
        subprocess.run(cmd, cwd=build, check=True, **kwargs)
    sources = [ROOT/'hardware/rtl/diana_event'/f for f in (
        'diana_event_neuron.vhd', 'diana_leak_timer.vhd', 'diana_localisation_bank.vhd')]
    sources += [ROOT/'hardware/rtl/diana_inference'/f for f in (
        'diana_inference_controller.vhd', 'diana_localisation_inference.vhd')]
    sources += [ROOT/'hardware/rtl/diana_crossbar'/f for f in (
        'crossbar_read_sequencer.vhd', 'diana_crossbar_inference.vhd')]
    sources += [Path(__file__).parent/f for f in (
        'read_path_tb.vhd', 'array_trace_tb.vhd', 'crossbar_top_tb.vhd')]
    run('ghdl', '-a', '--std=08', *map(str, sources))
    for case in range(10):
        run('ghdl', '-r', '--std=08', 'read_path_tb', f'-gCASE_ID={case}',
            f'-gTRACE_FILE=case_{case}.csv', '--assert-level=error',
            *(['--vcd=read_path.vcd'] if case == 0 else []))
    # Earliest possible delivery and the final safe delivery edge.
    for settle, window in ((1, 6), (15, 20)):
        run('ghdl', '-r', '--std=08', 'read_path_tb', '-gROUTE_CYCLES=1',
            '-gBREAK_CYCLES=1', f'-gSETTLE_CYCLES={settle}', f'-gWINDOW_CYCLES={window}',
            f'-gTRACE_FILE=boundary_{settle}.csv', '--assert-level=error')
    timing = [f'-gROUTE_CYCLES={args.route}', f'-gWINDOW_CYCLES={args.window}',
              f'-gSETTLE_CYCLES={args.settle}', f'-gBREAK_CYCLES={args.break_cycles}']
    run('ghdl', '-r', '--std=08', 'read_path_tb', *timing,
        '-gTRACE_FILE=profile_read_trace.csv', '--assert-level=error')
    run('ghdl', '-r', '--std=08', 'array_trace_tb', *timing, '--assert-level=error')
    run('ghdl', '-r', '--std=08', 'crossbar_top_tb', '--assert-level=error')
    for entity in ('crossbar_read_sequencer', 'diana_crossbar_inference'):
        with (build/f'{entity}.synth.vhd').open('w') as out:
            run('ghdl', '--synth', '--std=08', entity, stdout=out)
    print(f'PASS digital read checks and synthesis. Evidence: {build}')


if __name__ == '__main__':
    main()
