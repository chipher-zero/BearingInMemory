#!/usr/bin/env python3
"""Portable manuscript figure: one linear R-L fit per square panel.

Edit plot_config.json for all titles, labels, annotation text/positions,
fonts, colours and fitting intervals. Run from any working directory.
Only the bundled source_data is required; dependencies: NumPy, Matplotlib.
"""
from pathlib import Path
import csv
import argparse
import hashlib
import json
import os

HERE = Path(__file__).resolve().parent
SOURCE = HERE/'source_data'
os.environ.setdefault('MPLCONFIGDIR', '/tmp/edf-bearing-matplotlib')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
import numpy as np


def write_csv(name, rows):
    with (HERE/name).open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def plot_raw_outputs(config, report, counts, theta):
    """Plot the two retained output channels directly, without fitted curves."""
    st, raw = config['style'], config['raw_outputs']
    plt.rcParams.update({
        'font.family': st['font_family'], 'font.size': st['font_size'],
        'mathtext.fontset': 'stix', 'axes.titlesize': st['title_size'],
        'axes.titleweight': 'bold', 'axes.labelweight': 'bold',
        'axes.linewidth': .6, 'xtick.major.width': .6, 'ytick.major.width': .6,
        'xtick.major.size': 2.5, 'ytick.major.size': 2.5,
        'xtick.labelsize': 7.5, 'ytick.labelsize': 7.5,
        'svg.fonttype': 'none', 'pdf.fonttype': 42, 'ps.fonttype': 42,
    })
    outputs = counts[..., -2:]
    means, sds = outputs.mean(1), outputs.std(1, ddof=1)
    fig, axes = plt.subplots(2, 4, figsize=st['figure_size_inches'])
    fig.subplots_adjust(left=.105, right=.985, bottom=.115, top=.91,
                        wspace=.43, hspace=.42)
    fig.supxlabel(config['labels']['x'], y=.025, fontsize=9, fontweight='bold')
    fig.supylabel(raw['y_label'], x=.015, fontsize=9, fontweight='bold')
    rows = []
    for c, (case, ax) in enumerate(zip(report['cases'], axes.flat)):
        ax.set_box_aspect(st['box_aspect'])
        ax.grid(color='.90', lw=.4)
        ax.set_axisbelow(True)
        for j, label in enumerate(('OL', 'OR')):
            colour = raw['colours'][label]
            mean, sd = means[c, :, j], sds[c, :, j]
            ax.fill_between(theta, mean-sd, mean+sd, color=colour,
                            alpha=st['sd_alpha'], lw=0)
            ax.plot(theta, mean, color=colour, lw=1.0, label=label)
        ax.set_title(f"({chr(97+c)}) {config['cases'][case]['title']}", pad=5)
        ax.set_xlim(-95, 95)
        ax.set_xticks([-90, 0, 90])
        ax.set_ylim(*raw['y_limits'])
        ax.yaxis.set_major_locator(MaxNLocator(nbins=4))
        for i, angle in enumerate(theta):
            rows.append(dict(case=case, angle_deg=float(angle),
                             left_mean=means[c, i, 0], left_sd=sds[c, i, 0],
                             right_mean=means[c, i, 1], right_sd=sds[c, i, 1]))
    fig.legend(*axes.flat[0].get_legend_handles_labels(), loc='upper center',
               bbox_to_anchor=(.545, .997), ncol=2, frameon=False,
               fontsize=st['font_size'], borderaxespad=0, handlelength=2)
    fig.canvas.draw()
    ratios = [ax.get_window_extent().height/ax.get_window_extent().width
              for ax in axes.flat]
    assert all(np.isclose(r, 1, atol=1e-9) for r in ratios)
    assert all(len(ax.lines) == 2 for ax in axes.flat)
    assert all(np.max(means[c]+sds[c]) <= raw['y_limits'][1]
               and np.min(means[c]-sds[c]) >= raw['y_limits'][0]
               for c in range(len(report['cases'])))
    for ext in ('svg', 'pdf', 'png'):
        fig.savefig(HERE/f'output_counts.{ext}', dpi=st['png_dpi'], facecolor='white')
    plt.close(fig)
    write_csv('output_counts_data.csv', rows)
    # Check the channel selection and statistics against the saved summary.
    with (SOURCE/'angular_summary.csv').open(newline='') as stream:
        saved = list(csv.DictReader(stream))
    assert len(saved) == len(rows)
    for actual, expected in zip(rows, saved):
        assert actual['case'] == expected['case']
        for key in ('angle_deg', 'left_mean', 'left_sd', 'right_mean', 'right_sd'):
            assert np.isclose(actual[key], float(expected[key]), rtol=1e-12, atol=1e-12)
    details = dict(
        source_hashes={p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                       for p in [SOURCE/'trial_counts.npz', SOURCE/'results.json']},
        statistics='Mean and sample SD of OL and OR across all 64 test trials; no fits',
        counting_window_ms=[50, 250], channels={'OL': 8, 'OR': 9},
        scope=report['scope'], rendered_axes_height_over_width=ratios,
        agrees_with_saved_angular_summary=True)
    (HERE/'output_counts_details.json').write_text(json.dumps(details, indent=2)+'\n')
    print('Rebuilt raw OL/OR figure: eight square panels, trial SD bands, no fits.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raw-outputs-only', action='store_true',
                        help='Rebuild only the raw OL/OR figure, leaving the fitted figure unchanged')
    args = parser.parse_args()
    config = json.loads((HERE/'plot_config.json').read_text())
    report = json.loads((SOURCE/'results.json').read_text())
    with np.load(SOURCE/'trial_counts.npz', allow_pickle=False) as raw:
        counts = raw['test']
    theta = np.array(report['angles_deg'], dtype=float)
    assert counts.shape == (8, 64, 181, 10)
    if args.raw_outputs_only:
        plot_raw_outputs(config, report, counts, theta)
        return
    difference = counts[..., -1]-counts[..., -2]
    means, sds = difference.mean(1), difference.std(1, ddof=1)
    st, labels = config['style'], config['labels']
    plt.rcParams.update({
        'font.family': st['font_family'], 'font.size': st['font_size'],
        'mathtext.fontset': 'stix', 'axes.titlesize': st['title_size'],
        'axes.titleweight': 'bold', 'axes.labelweight': 'bold',
        'axes.linewidth': .6, 'xtick.major.width': .6, 'ytick.major.width': .6,
        'xtick.major.size': 2.5, 'ytick.major.size': 2.5,
        'xtick.labelsize': 7.5, 'ytick.labelsize': 7.5,
        'svg.fonttype': 'none', 'pdf.fonttype': 42, 'ps.fonttype': 42,
    })
    fig, axes = plt.subplots(2, 4, figsize=st['figure_size_inches'])
    fig.subplots_adjust(left=.105, right=.985, bottom=.115, top=.94,
                        wspace=.43, hspace=.42)
    fig.supxlabel(labels['x'], y=.025, fontsize=9, fontweight='bold')
    fig.supylabel(labels['y'], x=.015, fontsize=9, fontweight='bold')
    fits, rows = [], []
    for c, (case, ax) in enumerate(zip(report['cases'], axes.flat)):
        mean, sd = means[c], sds[c]
        lo, hi = config['cases'][case]['linear_fit_deg']
        assert lo < 0 < hi
        mask = (theta>=lo) & (theta<=hi)
        x, y = theta[mask], mean[mask]
        m, b = np.polyfit(x, y, 1)
        residual = y-(m*x+b)
        sse = float(residual@residual)
        fit = dict(case=case, slope=float(m), intercept=float(b),
                   r2=1-sse/float(np.sum((y-y.mean())**2)),
                   rmse_spikes=float(np.sqrt(sse/len(x))),
                   max_residual_fraction=float(np.max(abs(residual))/np.ptp(y)),
                   angle_min_deg=float(x.min()), angle_max_deg=float(x.max()),
                   n_angles=len(x), n_trials=64)
        fits.append(fit)
        ax.set_box_aspect(st['box_aspect'])
        ax.axhline(0, color='.65', lw=.55, zorder=0)
        ax.grid(color='.90', lw=.4)
        ax.set_axisbelow(True)
        ax.fill_between(theta, mean-sd, mean+sd, color=st['data_colour'],
                        alpha=st['sd_alpha'], lw=0)
        ax.plot(theta, mean, color=st['data_colour'], lw=1.0)
        xx = np.linspace(x.min(), x.max(), 721)
        ax.plot(xx, m*xx+b, color=st['fit_colour'], lw=1.2, ls=(0,(3,2)), zorder=4)
        if st['show_annotations']:
            text = labels['linear_template'].format(
                **fit, intercept_signed=f"{'−' if b<0 else '+'} {abs(b):.1f}")
            ax.text(*labels['linear_xy'], text, transform=ax.transAxes,
                    ha='left', va='top', fontsize=st['annotation_size'], linespacing=1.25)
        ax.set_title(f"({chr(97+c)}) {config['cases'][case]['title']}", pad=5)
        ax.set_xlim(-95, 95)
        ax.set_xticks([-90, 0, 90])
        ax.yaxis.set_major_locator(MaxNLocator(nbins=4))
        ylo, yhi = (mean-sd).min(), (mean+sd).max()
        ax.set_ylim(ylo-.12*(yhi-ylo), yhi+.12*(yhi-ylo))
        for i, angle in enumerate(theta):
            rows.append(dict(case=case, angle_deg=float(angle), balance_mean=mean[i],
                             balance_sd=sd[i], linear_prediction=m*angle+b
                             if lo<=angle<=hi else ''))
    fig.canvas.draw()
    ratios = [ax.get_window_extent().height/ax.get_window_extent().width for ax in axes.flat]
    assert all(np.isclose(r, 1, atol=1e-9) for r in ratios)
    assert all(len(ax.lines)==3 for ax in axes.flat)  # zero, data, one fit
    for ext in ('svg', 'pdf', 'png'):
        fig.savefig(HERE/f'balance_linear_fits.{ext}', dpi=st['png_dpi'], facecolor='white')
    plt.close(fig)
    write_csv('balance_linear_fit_parameters.csv', fits)
    write_csv('plotted_data.csv', rows)
    details = dict(
        source_hashes={p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                       for p in [SOURCE/'trial_counts.npz', SOURCE/'results.json']},
        model='One OLS line y=m*theta+b per condition over the configured central interval, including zero; free intercept',
        statistics='Mean and sample SD of within-trial OR-OL across all 64 test trials; equal weight per angle mean',
        scope=report['scope'],
        interpretation='Descriptive response fits, not held-out bearing-estimation accuracy',
        rendered_axes_height_over_width=ratios, fits=fits)
    (HERE/'fit_details.json').write_text(json.dumps(details, indent=2)+'\n')
    print('Rebuilt linear bearing figure: eight square panels, one fit each.')


if __name__=='__main__':
    main()
