#!/usr/bin/env python3
"""Replot the frequency response using the portable saved summary. No simulation."""
import hashlib
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator
import numpy as np

HERE = Path(__file__).resolve().parent
SOURCE = HERE / 'source_data/summary.json'

# Match fig_bearing_response/plot_config.json and plot.py.
STYLE = dict(font_family='STIXGeneral', font_size=8.5, axis_size=9,
             tick_size=7.5, annotation_size=8.5, figure_size=(7.25, 4.1), dpi=600)
CURVES = [
    ('clean', 'Clean', '#176b93', '-'),
    ('snr20', '20 dB SNR', '#b14d28', '--'),
    ('snr10', '10 dB SNR', '#6c5a93', '-.'),
    ('snr0', '0 dB SNR', '#4c7739', ':'),
]
ANNOTATION = dict(text='Gaussian target: σ = 15 Hz\nAngular fit: −40° to +40°',
                  xy=(.975, .965), linespacing=1.45)


def main():
    summary = json.loads(SOURCE.read_text())
    assert summary['completed'] and summary['completed_frequencies'] == 67
    provenance = json.loads((HERE/'source_data/provenance.json').read_text())
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest() == provenance['files'][SOURCE.name]
    plt.rcParams.update({
        'font.family': STYLE['font_family'], 'font.size': STYLE['font_size'],
        'mathtext.fontset': 'stix', 'axes.labelweight': 'bold',
        'axes.labelsize': STYLE['axis_size'], 'axes.linewidth': .6,
        'xtick.major.width': .6, 'ytick.major.width': .6,
        'xtick.major.size': 2.5, 'ytick.major.size': 2.5,
        'xtick.labelsize': STYLE['tick_size'], 'ytick.labelsize': STYLE['tick_size'],
        'pdf.fonttype': 42, 'ps.fonttype': 42, 'svg.fonttype': 'none',
    })
    fig, ax = plt.subplots(figsize=STYLE['figure_size'])
    for case, label, colour, linestyle in CURVES:
        rows = sorted((r for r in summary['rows'] if r['case'] == case),
                      key=lambda r: r['frequency_hz'])
        x = np.array([r['frequency_hz'] for r in rows])
        y = np.array([r['slope'] for r in rows])
        lower = np.array([r['slope_ci95_low'] for r in rows])
        upper = np.array([r['slope_ci95_high'] for r in rows])
        assert len(x) == 67 and np.all(np.diff(x) == 10)
        ax.fill_between(x, lower, upper, color=colour, alpha=.17, linewidth=0)
        ax.plot(x, y, color=colour, linestyle=linestyle, linewidth=1.1,
                marker='o', markersize=1.5, markeredgewidth=0, label=label)
    ax.set(xlim=(210, 890), ylim=(0, 17),
           xlabel='Target centre frequency (Hz)',
           ylabel='OR − OL slope (spikes / 200 ms / degree)')
    ax.text(*ANNOTATION['xy'], ANNOTATION['text'],
            ha='right', va='top', transform=ax.transAxes,
            fontsize=STYLE['annotation_size'], linespacing=ANNOTATION['linespacing'],
            bbox=dict(boxstyle='square,pad=.5', facecolor='white', edgecolor='.65', linewidth=.5))
    ax.set_xticks([220, 330, 440, 550, 660, 770, 880])
    ax.yaxis.set_major_locator(MultipleLocator(2))
    ax.grid(color='.90', linewidth=.4)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, loc='lower left', ncol=2, columnspacing=1.8)
    fig.subplots_adjust(left=.105, right=.985, bottom=.13, top=.975)
    assert not ax.get_title() and not fig.texts
    for extension in ['png', 'pdf', 'svg']:
        path = HERE / f'slope_vs_frequency.{extension}'
        fig.savefig(path, dpi=STYLE['dpi'], facecolor='white')
        print(path)
    plt.close(fig)
    (HERE/'plot_provenance.json').write_text(json.dumps(dict(
        summary_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        plot_script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        matplotlib_version=matplotlib.__version__,
        scope=summary['scope'], simulated_again=False), indent=2)+'\n')


if __name__ == '__main__':
    main()
