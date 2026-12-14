#!/usr/bin/env python3
"""Editable Figure 1. Replot bundled data, or refresh selected channels from EDF.

    python3 plot.py
    python3 plot.py --refresh-data --edf-root /path/to/EDF

No simulator, MATLAB, pandas or external LaTeX installation is required.
The data bundle keeps every original timestamp for the selected channels.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path

os.environ.setdefault('MPLCONFIGDIR', '/tmp/edf-matplotlib')
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator

# ========================= EDIT FIGURE HERE =========================
HERE = Path(__file__).resolve().parent
BASENAME = 'figure01_read_verification'
FIGSIZE = (7.65, 5.5)  # inches; vector exports can be resized in LaTeX
FONT_SIZE = 7.4
PNG_DPI = 240
OUTPUT_FORMATS = ('pdf', 'svg', 'png')
REPRESENTATIVE_CASE = 'localisation_tt_26p85'  # keys listed in CASES below
REPRESENTATIVE_READ = None  # None selects slowest read within this case; else 0..15
REPRESENTATIVE_COLUMNS = None  # None picks one switching LRS and HRS; else (LRS, HRS)
TIME_WINDOW_US = (-0.35, 6.55)  # relative to representative row selection
WORST_WINDOW_US = (-0.08, 1.15)  # relative to slowest observed row selection
BITLINE_YLIM_MV = None  # None shows full range in TIME_WINDOW_US; or (min, max)
LOW_VALID_V = 0.18
HIGH_VALID_V = 1.62
SUPPLY_V = 1.8
COLORS = dict(lrs='#176b93', hrs='#b44930', consume='#276744',
              reference='#76654b', other='#a4abb2', selected='#313e4a')
CASES = (
    ('localisation_tt_26p85', 'Localisation\nTT, 26.85 °C'),
    ('programmed_tt_26p85', 'Programmed\nTT, 26.85 °C'),
    ('programmed_ss_n40', 'Programmed\nSS, −40 °C'),
    ('checker_tt_26p85', 'Checkerboard\nTT, 26.85 °C'),
    ('checker_ff_125', 'Checkerboard\nFF, 125 °C'),
)
# Layout is rows x columns: edit this to reorder panels.
PANEL_LAYOUT = [['controls', 'bl', 'sense'], ['worst', 'voltage', 'ready']]

# EVERY visible string is edited here, including titles, axes, legends and notes.
# Braced fields are filled from the data; replace a template with plain text
# whenever you prefer. Newlines are ordinary Python \n escapes.
TEXT = {
    'titles': {
        'controls': '(a) Read controls',
        'bl': '(b) Bit-line inputs',
        'sense': '(c) Comparator outputs',
        'worst': '(d) Slowest observed transition',
        'voltage': '(e) Read voltage versus reference',
        'ready': '(f) Readiness per read',
    },
    'xlabels': {
        'controls': 'Time from selection (µs)',
        'bl': 'Time from selection (µs)',
        'sense': 'Time from selection (µs)',
        'worst': 'Time from selection (µs)',
        'voltage': 'Bit-line voltage at\nsampling (mV)',
        'ready': 'Time after selection (µs)',
    },
    'ylabels': {
        'controls': '', 'bl': 'Input voltage (mV)',
        'sense': 'Output voltage (V)', 'worst': 'Output voltage (V)',
        'voltage': '', 'ready': '',
    },
    'row_select': 'R{row} select',
    'consume_tick': 'Consume',
    'lrs_legend': 'LRS: C{column}',
    'hrs_legend': 'HRS: C{column}',
    'reference_legend': 'REF',
    'limiting_legend': 'Limiting C{column}',
}

# Editable annotations: wording, position, font size, alignment and visibility.
# coordinates='axes fraction': (0,0) bottom-left and (1,1) top-right of a panel.
# coordinates='data': positions use that panel's plotted units.
# 'readiness_value' uses an offset from each measured point.
# Set visible=False or text='' to remove a note. Colors accept hex or COLORS keys.
ANNOTATIONS = {
    'held_bias': dict(text='Held read: 0.5 V', xy=(.98, .995),
        coordinates='axes fraction', ha='right', va='top'),
    'active_interval': dict(text='{active_us:.0f} µs active', xy=(2., 2.67),
        coordinates='data', ha='center', va='bottom'),
    'off_interval': dict(text='{off_us:.2f} µs off', xy=(5.01, -1.46),
        coordinates='data', ha='center', va='bottom', fontsize=6.3),
    'consume': dict(text='Consume\nat {consume_us:g} µs', xy=(.18, .52),
        coordinates='axes fraction', color='consume', ha='left', va='center'),
    'invalid_band': dict(text='Invalid voltage\nrange', xy=(.50, .51),
        coordinates='axes fraction', color='#59636c', ha='center', va='center'),
    'valid_limits': dict(text='{low_valid:g} / {high_valid:g} V', xy=(.98, .97),
        coordinates='axes fraction', color='reference', ha='right', va='top', visible=False),
    'worst_case': dict(text='{worst_corner}, {worst_temperature:g} °C; R{worst_row}/C{worst_column}\nReady: {worst_ready_us:.3f} µs',
        xy=(.03, .97), coordinates='axes fraction', ha='left', va='top'),
    'all_outputs': dict(text='16 raw outputs', xy=(.03, .48),
        coordinates='axes fraction', color='#59636c', ha='left', va='center', visible=False),
    'read_zero_region': dict(text='High R → read 0', xy=(.02, .995),
        coordinates='axes fraction', color='hrs', ha='left', va='top', fontsize=6.0),
    'read_one_region': dict(text='Low R → read 1', xy=(.98, .995),
        coordinates='axes fraction', color='lrs', ha='right', va='top', fontsize=6.0),
    'reference_level': dict(text='Reference: {reference_mV:g} mV', xy=(.15, .50),
        coordinates='axes fraction', color='reference', rotation=90, ha='center', va='center', fontsize=6.4),
    'readiness_value': dict(text='{ready_us:.3f}', xy=(4, 0),
        coordinates='offset points', ha='left', va='center', fontsize=6.2),
    'consume_deadline': dict(text='Sampling deadline', xy=(.96, .50),
        coordinates='axes fraction', color='consume', rotation=90, ha='center', va='center'),
    'ready_region': dict(text='Ready before sampling', xy=(.50, .995),
        coordinates='axes fraction', color='consume', ha='center', va='top', fontsize=6.1),
}
# Optional style defaults, also applied to entries without an explicit font size.
ANNOTATION_DEFAULTS = dict(visible=True, fontsize=6.7, color='#313e4a')
TITLE_STYLE = dict(loc='left', pad=9, fontweight='bold', fontsize=7.5)
LEGEND_STYLE = dict(loc='upper right', ncol=3, handlelength=1.1,
                    columnspacing=.5, frameon=False, fontsize=5.9)
TIMING_BRACKETS = dict(visible=True, active_y=2.55, off_y=-1.2)
# Panel (e) plots actual sampled BL voltages, with a nominal REF line.
# Red/blue regions mean read 0/read 1; neither is a failure region.
READ_VOLTAGE_STYLE = dict(nominal_reference_mV=20., xlim_mV=None,
                          shade=True, shade_alpha=.10)
# Panel (f): readiness before sampling is green; readiness after it is late.
READINESS_STYLE = dict(shade=True, ready_color='#70ad8c', late_color='#d8897f',
                       shade_alpha=.16, xlim_us=(0, 3.28))
# ===================================================================


def sha256(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def find_edf_root(explicit):
    if explicit:
        return explicit.resolve()
    for p in HERE.parents:
        if (p / 'results/spice/sky130_8x16/array_trace.csv').is_file():
            return p
    raise FileNotFoundError('Use --edf-root /path/to/EDF to refresh the data bundle.')


def refresh_data(root, fixtures):
    """Retain only figure-relevant channels, without thinning or smoothing."""
    compact = fixtures
    rawdir = fixtures
    names = ['time', 'v(WL)', 'v(XDUT.BIAS)', 'v(XDUT.REF)']
    names += [f'v(XDUT.BL{c})' for c in range(16)]
    names += [f'v(SENSE{c})' for c in range(16)]
    names += [f'v(READ{c})' for c in range(16)]
    controls = fixtures / 'array_trace.csv'
    if not controls.exists():
        controls = fixtures.parent / 'array_trace.csv'
    control_array = np.genfromtxt(controls, delimiter=',', names=True)
    bundle = {'controls': control_array}
    provenance = dict(schema_version=1, channels=names, cases={},
                      extraction='Selected original channels at every saved timestamp; no smoothing or decimation.',
                      control_source=str(controls.relative_to(root)),
                      control_sha256=sha256(controls))
    for key, label in CASES:
        stem = f'rtl_read_{key}_step20'
        source = rawdir / f'{stem}.csv'
        result_path = compact / f'{stem}.results.json'
        result = json.loads(result_path.read_text())
        if not result['passed'] or result['trace_sha256'] != provenance['control_sha256']:
            raise ValueError(f'Failed result or control mismatch: {key}')
        with source.open() as f:
            header = f.readline().split()
        values = np.loadtxt(source, skiprows=1, usecols=[header.index(n) for n in names])
        bundle[key] = values
        provenance['cases'][key] = dict(label=label, result=result,
            waveform_source=str(source.relative_to(root)), waveform_sha256=sha256(source),
            result_source=str(result_path.relative_to(root)), result_sha256=sha256(result_path),
            saved_samples=int(len(values)))
    data_dir = HERE / 'data'
    data_dir.mkdir(exist_ok=True)
    target = data_dir / 'trace_channels.npz'
    np.savez_compressed(target, **bundle)
    provenance['bundle_sha256'] = sha256(target)
    (data_dir / 'sources.json').write_text(json.dumps(provenance, indent=2) + '\n')
    print(f'Refreshed {target} ({target.stat().st_size / 2**20:.2f} MiB)')


def load_data():
    p = HERE / 'data'
    sources = json.loads((p / 'sources.json').read_text())
    if sha256(p / 'trace_channels.npz') != sources['bundle_sha256']:
        raise ValueError('Data bundle checksum changed. Refresh from EDF or restore the bundle.')
    with np.load(p / 'trace_channels.npz', allow_pickle=False) as z:
        data = {k: z[k] for k in z.files}
    return sources, data


def channels(sources, values):
    return {name: values[:, i] for i, name in enumerate(sources['channels'])}


def analyse(sources, data):
    """Recompute margins, validity aperture and readiness from actual voltages."""
    metrics = {}
    for key, _ in CASES:
        source = sources['cases'][key]
        x = channels(sources, data[key])
        t = x['time']
        if not np.isfinite(data[key]).all() or not np.all(np.diff(t) >= 0):
            raise ValueError(f'Nonfinite or unordered waveform: {key}')
        sense = np.column_stack([x[f'v(SENSE{c})'] for c in range(16)])
        bl = np.column_stack([x[f'v(XDUT.BL{c})'] for c in range(16)])
        observations = []
        for i, o in enumerate(source['result']['observations']):
            start, consume, end = (o[k] for k in ('read_start_s', 'consume_time_s', 'checked_through_row_or_bias_off_s'))
            expected = np.asarray(o['expected'], dtype=bool)
            sample = lambda array, when: np.array([np.interp(when, t, array[:, c]) for c in range(16)])
            at_consume = sample(sense, consume)
            sampled_bl = sample(bl, consume)
            sampled_ref = float(np.interp(consume, t, x['v(XDUT.REF)']))
            margins = (sampled_bl - sampled_ref) * np.where(expected, 1, -1)
            if not np.all(margins > 0):
                raise ValueError(f'Bit-line voltage on wrong side of reference: {key}/{i}')
            np.testing.assert_allclose(at_consume, o['raw_at_consume_V'], rtol=0, atol=1e-9)
            np.testing.assert_allclose(margins.min(), o['min_input_margin_V'], rtol=0, atol=1e-10)
            aperture = np.array([sample(sense, q) for q in (consume - 10e-9, consume, consume + 10e-9)])
            receiving = np.concatenate([aperture, sense[(t > consume) & (t < end)]])
            if not np.where(expected, receiving >= HIGH_VALID_V, receiving <= LOW_VALID_V).all():
                raise ValueError(f'Invalid receiving aperture in {key} read {i}')
            readout = np.array([np.interp(consume, t, x[f'v(READ{c})']) for c in range(16)])
            np.testing.assert_array_equal(np.rint(readout).astype(bool), expected)
            ix = np.flatnonzero((t >= start) & (t <= consume))
            valid = np.where(expected, sense[ix] >= HIGH_VALID_V, sense[ix] <= LOW_VALID_V)
            ready_cols = []
            for c in range(16):
                bad = np.flatnonzero(~valid[:, c])
                first = int(bad[-1] + 1) if bad.size else 0
                if first >= len(ix):
                    raise ValueError(f'Comparator never ready: {key}/{i}/{c}')
                ready_cols.append(float(t[ix[first]] - start))
            ready = max(ready_cols)
            np.testing.assert_allclose(ready, o['latest_all_raw_valid_after_read_start_s'], rtol=0, atol=2e-12)
            observations.append(dict(read_index=i, row=o['row'], start_s=start, consume_s=consume,
                end_s=end, expected=expected.astype(int).tolist(), raw_at_consume_V=at_consume.tolist(),
                bitline_at_consume_mV=(sampled_bl * 1e3).tolist(),
                reference_at_consume_mV=sampled_ref * 1e3,
                signed_input_margin_mV=(margins * 1e3).tolist(), ready_us=ready * 1e6,
                slowest_column=int(np.argmax(ready_cols)), all_16_bits_correct=True))
        metrics[key] = dict(observations=observations, checked_decisions=len(observations) * 16,
                            min_input_margin_mV=min(min(o['signed_input_margin_mV']) for o in observations),
                            max_ready_us=max(o['ready_us'] for o in observations))
    return metrics


def style():
    plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': FONT_SIZE,
        'axes.titlesize': FONT_SIZE + .3, 'axes.labelsize': FONT_SIZE,
        'xtick.labelsize': FONT_SIZE - .5, 'ytick.labelsize': FONT_SIZE - .5,
        'legend.fontsize': FONT_SIZE - 1, 'axes.spines.top': False,
        'axes.spines.right': False, 'axes.linewidth': .65, 'lines.linewidth': 1.2,
        'pdf.fonttype': 42, 'ps.fonttype': 42, 'svg.fonttype': 'none',
        'savefig.facecolor': 'white', 'axes.axisbelow': True})


def label(ax, panel):
    ax.set_title(TEXT['titles'][panel], **TITLE_STYLE)
    ax.grid(axis='y', color='#e5e8eb', lw=.5)



def note(ax, name, context, anchor=None):
    """Draw one user-editable note, or a repeated label relative to a data point."""
    spec = {**ANNOTATION_DEFAULTS, **ANNOTATIONS[name]}
    if not spec.pop('visible') or not spec['text']:
        return
    text = spec.pop('text').format(**context)
    position = spec.pop('xy')
    coordinates = spec.pop('coordinates')
    spec['color'] = COLORS.get(spec['color'], spec['color'])
    if anchor is None:
        return ax.annotate(text, xy=position, xycoords=coordinates, **spec)
    return ax.annotate(text, xy=anchor, xycoords='data', xytext=position,
                       textcoords=coordinates, **spec)


def annotate_timing(ax, tconsume, end, next_start):
    ax.axvspan(0, end, color=COLORS['consume'], alpha=.045, lw=0)
    ax.axvline(tconsume, color=COLORS['consume'], ls='--', lw=.9)
    ax.axvline(end, color=COLORS['other'], ls=':', lw=.8)
    ax.axvline(next_start, color=COLORS['other'], ls=':', lw=.8)
    ax.set_xlim(TIME_WINDOW_US)
    ax.xaxis.set_major_locator(MultipleLocator(1))


def plot_figure(sources, data, metrics, output_dir):
    style()
    fig, axes = plt.subplot_mosaic(PANEL_LAYOUT, figsize=FIGSIZE, layout='constrained')
    fig.set_constrained_layout_pads(w_pad=.04, h_pad=.06, wspace=.05, hspace=.12)
    rep_reads = metrics[REPRESENTATIVE_CASE]['observations']
    index = REPRESENTATIVE_READ
    if index is None:
        index = max(range(len(rep_reads)), key=lambda i: rep_reads[i]['ready_us'])
    o = rep_reads[index]
    source_result = sources['cases'][REPRESENTATIVE_CASE]['result']
    x = channels(sources, data[REPRESENTATIVE_CASE])
    start = o['start_s']
    t = (x['time'] - start) * 1e6
    consume = (o['consume_s'] - start) * 1e6
    end = (o['end_s'] - start) * 1e6
    next_start = ((rep_reads[index + 1]['start_s'] - start) * 1e6
                  if index + 1 < len(rep_reads) else end + 2.04)
    expected = np.asarray(o['expected'], dtype=bool)
    previous = np.asarray(rep_reads[index - 1]['expected'], dtype=bool) if index else ~expected
    if REPRESENTATIVE_COLUMNS is None:
        def choose(bit):
            changed = np.flatnonzero((expected == bit) & (previous != expected))
            return int(changed[0] if changed.size else np.flatnonzero(expected == bit)[0])
        columns = (choose(True), choose(False))
    else:
        columns = REPRESENTATIVE_COLUMNS
    for col, bit in zip(columns, (True, False)):
        if expected[col] != bit:
            raise ValueError('REPRESENTATIVE_COLUMNS must be (LRS/1, HRS/0) for this read.')
    labels = [TEXT['lrs_legend'].format(column=columns[0]),
              TEXT['hrs_legend'].format(column=columns[1])]
    context = dict(active_us=end, off_us=next_start-end, consume_us=consume,
                   low_valid=LOW_VALID_V, high_valid=HIGH_VALID_V)
    select = (data['controls']['time_ns'] * 1e-9 - start) * 1e6
    row_mask = data['controls']['row_select'].astype(int)
    ax = axes['controls']
    label(ax, 'controls')
    row = o['row']; next_row = rep_reads[index + 1]['row'] if index + 1 < len(rep_reads) else (row + 1) % 8
    for r, offset in [(row, 1.5), (next_row, .2)]:
        ax.step(select, offset + .65 * ((row_mask >> r) & 1), where='post', color=COLORS['selected'])
    # The sparse control CSV logs consuming instants, not pulse falling edges.
    # Draw an event marker; never stretch column_valid to the following CSV row.
    ax.vlines(consume, -1.0, -.25, color=COLORS['consume'], lw=1.6)
    ax.scatter([consume], [-.25], marker='v', s=22, color=COLORS['consume'], zorder=5)
    ax.set(yticks=[1.82, .52, -.62], yticklabels=[TEXT['row_select'].format(row=row), TEXT['row_select'].format(row=next_row), TEXT['consume_tick']],
           ylim=(-1.5, 3.25))
    note(ax, 'held_bias', context)
    if TIMING_BRACKETS['visible']:
        active_y, off_y = TIMING_BRACKETS['active_y'], TIMING_BRACKETS['off_y']
        ax.annotate('', xy=(0, active_y), xytext=(end, active_y), arrowprops=dict(arrowstyle='|-|', lw=.7))
        ax.annotate('', xy=(end, off_y), xytext=(next_start, off_y), arrowprops=dict(arrowstyle='|-|', lw=.7))
    note(ax, 'active_interval', context)
    note(ax, 'off_interval', context)
    ax.tick_params(axis='y', length=0)
    ax.spines['left'].set_visible(False)
    ax.grid(False)

    ax = axes['bl']; label(ax, 'bl')
    for c in range(16):
        ax.plot(t, x[f'v(XDUT.BL{c})'] * 1e3, color=COLORS['other'], alpha=.22, lw=.65)
    for c, legend, color in zip(columns, labels, (COLORS['lrs'], COLORS['hrs'])):
        ax.plot(t, x[f'v(XDUT.BL{c})'] * 1e3, color=color, label=legend)
    ax.plot(t, x['v(XDUT.REF)'] * 1e3, color=COLORS['reference'], ls='--', lw=1, label=TEXT['reference_legend'])
    visible = (t >= TIME_WINDOW_US[0]) & (t <= TIME_WINDOW_US[1])
    bl_max = max(x[f'v(XDUT.BL{c})'][visible].max() * 1e3 for c in range(16))
    bl_ylim = BITLINE_YLIM_MV if BITLINE_YLIM_MV is not None else (-5, bl_max * 1.22)
    ax.set_ylim(bl_ylim)
    ax.legend(**LEGEND_STYLE)

    ax = axes['sense']; label(ax, 'sense')
    for c in range(16):
        ax.plot(t, x[f'v(SENSE{c})'], color=COLORS['other'], alpha=.25, lw=.65)
    for c, legend, color in zip(columns, labels, (COLORS['lrs'], COLORS['hrs'])):
        ax.plot(t, x[f'v(SENSE{c})'], color=color, label=legend)
        ax.scatter([consume], [o['raw_at_consume_V'][c]], color=color, s=17, zorder=6)
    for v in (LOW_VALID_V, HIGH_VALID_V):
        ax.axhline(v, color=COLORS['reference'], ls=':', lw=.8)
    ax.axhspan(LOW_VALID_V, HIGH_VALID_V, color='#dce0e4', alpha=.3, lw=0)
    ax.set_ylim(-.12, SUPPLY_V+.18)
    note(ax, 'invalid_band', context)
    note(ax, 'valid_limits', context)
    for name in ('controls', 'bl', 'sense'):
        annotate_timing(axes[name], consume, end, next_start)
    note(axes['bl'], 'consume', context)

    worst_key, worst = max(((key, obs) for key, _ in CASES for obs in metrics[key]['observations']), key=lambda item: item[1]['ready_us'])
    wx = channels(sources, data[worst_key]); wt = (wx['time'] - worst['start_s']) * 1e6
    ax = axes['worst']; label(ax, 'worst')
    for c in range(16):
        ax.plot(wt, wx[f'v(SENSE{c})'], color=COLORS['other'], lw=.7, alpha=.45)
    col = worst['slowest_column']; color = COLORS['lrs'] if worst['expected'][col] else COLORS['hrs']
    ax.plot(wt, wx[f'v(SENSE{col})'], color=color, lw=1.5, label=TEXT['limiting_legend'].format(column=col))
    for v in (LOW_VALID_V, HIGH_VALID_V): ax.axhline(v, color=COLORS['reference'], lw=.8, ls=':')
    ax.axhspan(LOW_VALID_V, HIGH_VALID_V, color='#dce0e4', alpha=.3, lw=0)
    ax.axvline(worst['ready_us'], color=color, ls='--', lw=.8)
    ax.set(xlim=WORST_WINDOW_US, ylim=(-.12, SUPPLY_V+.18))
    worst_result = sources['cases'][worst_key]['result']
    context.update(worst_fixture=worst_result['fixture'].capitalize(),
        worst_corner=worst_result['corner'].upper(), worst_temperature=worst_result['temperature_C'],
        worst_row=worst['row'], worst_column=col, worst_ready_us=worst['ready_us'])
    note(ax, 'worst_case', context)
    note(ax, 'all_outputs', context)

    y = np.arange(len(CASES))
    voltage_ax = axes['voltage']; label(voltage_ax, 'voltage')
    ready_ax = axes['ready']; label(ready_ax, 'ready')
    all_voltages, all_expected, all_references = [], [], []
    for j, (key, _) in enumerate(CASES):
        obs = metrics[key]['observations']
        voltages = np.array([o['bitline_at_consume_mV'] for o in obs]).ravel()
        is_lrs = np.array([o['expected'] for o in obs], dtype=bool).ravel()
        references = np.array([o['reference_at_consume_mV'] for o in obs])
        all_voltages.extend(voltages.tolist())
        all_expected.extend(is_lrs.tolist())
        all_references.extend(references.tolist())
        # Offset columns vertically for visibility; x remains the actual voltage.
        # Connect only the range WITHIN a state, never across the empty HRS/LRS gap.
        offsets = np.tile(np.linspace(-.13, .13, 16), len(obs))
        for mask, state, marker in ((~is_lrs, 'hrs', 'o'), (is_lrs, 'lrs', 'o')):
            state_values = voltages[mask]
            voltage_ax.scatter(state_values, j + offsets[mask], s=9,
                               color=COLORS[state], marker=marker, alpha=.60, edgecolors='none')
            if len(state_values):
                voltage_ax.plot([state_values.min(), state_values.max()], [j, j],
                                color=COLORS[state], lw=.9)
        values = np.array([o['ready_us'] for o in obs])
        ready_ax.scatter(values, j + np.linspace(-.12, .12, len(obs)), s=12,
                         color=COLORS['lrs'], alpha=.6, edgecolors='none')
        ready_ax.plot([values.min(), values.max()], [j, j], color=COLORS['lrs'], lw=1)
        note(ready_ax, 'readiness_value', {**context, 'ready_us': values.max()}, anchor=(values.max(), j))
    for ax in (voltage_ax, ready_ax):
        ax.set(yticks=y, yticklabels=[case_label for _, case_label in CASES],
               ylim=(len(CASES) - .15, -.65))
        ax.tick_params(axis='y', length=0, pad=5)
        ax.spines['left'].set_visible(False)
        ax.grid(axis='y', visible=False)
        ax.grid(axis='x', color='#e5e8eb', lw=.5)
    left, right = READ_VOLTAGE_STYLE['xlim_mV'] or (-5, max(all_voltages) * 1.10)
    voltage_ax.set_xlim(left, right)
    reference = READ_VOLTAGE_STYLE['nominal_reference_mV']
    if READ_VOLTAGE_STYLE['shade']:
        voltage_ax.axvspan(max(0, left), reference, color=COLORS['hrs'],
                           alpha=READ_VOLTAGE_STYLE['shade_alpha'], lw=0, zorder=-2)
        voltage_ax.axvspan(reference, right, color=COLORS['lrs'],
                           alpha=READ_VOLTAGE_STYLE['shade_alpha'], lw=0, zorder=-2)
    voltage_ax.axvline(reference, color=COLORS['reference'], ls='--', lw=1)
    voltage_context = {**context, 'reference_mV': reference}
    note(voltage_ax, 'read_zero_region', voltage_context)
    note(voltage_ax, 'read_one_region', voltage_context)
    note(voltage_ax, 'reference_level', voltage_context)
    ready_left, ready_right = READINESS_STYLE['xlim_us']
    if READINESS_STYLE['shade']:
        ready_ax.axvspan(ready_left, consume, color=READINESS_STYLE['ready_color'],
                         alpha=READINESS_STYLE['shade_alpha'], lw=0, zorder=-2)
        ready_ax.axvspan(consume, ready_right, color=READINESS_STYLE['late_color'],
                         alpha=READINESS_STYLE['shade_alpha'], lw=0, zorder=-2)
    ready_ax.axvline(consume, color=COLORS['consume'], ls='--', lw=1)
    ready_ax.set_xlim(ready_left, ready_right)
    note(ready_ax, 'consume_deadline', context)
    note(ready_ax, 'ready_region', context)
    for panel, ax in axes.items():
        ax.set_xlabel(TEXT['xlabels'][panel])
        ax.set_ylabel(TEXT['ylabels'][panel])

    output_dir.mkdir(parents=True, exist_ok=True)
    for fmt in OUTPUT_FORMATS:
        path = output_dir / f'{BASENAME}.{fmt}'
        fig.savefig(path, dpi=PNG_DPI)
        print(path)
    plt.close(fig)
    total = sum(m['checked_decisions'] for m in metrics.values())
    report = dict(checked_decisions=total, all_passed=True,
        representative=dict(case=REPRESENTATIVE_CASE, read_index=index, row=o['row'], columns=list(columns)),
        worst_observed=dict(case=worst_key, **worst),
        minimum_input_margin_mV=min(m['min_input_margin_mV'] for m in metrics.values()),
        spare_time_before_consumption_us=3 - worst['ready_us'],
        readiness_definition='First saved sample after the final invalid raw-output sample between row selection and consumption; validity rechecked over the +/-10 ns receiving aperture and remaining active row.',
        sampled_voltage_summary=dict(
            max_hrs_mV=float(np.max(np.asarray(all_voltages)[~np.asarray(all_expected)])),
            min_lrs_mV=float(np.min(np.asarray(all_voltages)[np.asarray(all_expected)])),
            min_reference_mV=min(all_references), max_reference_mV=max(all_references),
            all_inputs_on_expected_side_of_actual_reference=True),
        fixture_metrics=metrics, software=dict(numpy=np.__version__, matplotlib=matplotlib.__version__))
    (output_dir / 'metrics.json').write_text(json.dumps(report, indent=2) + '\n')
    print(f'PASS: {total} decisions; minimum margin {report["minimum_input_margin_mV"]:.6f} mV; slowest readiness {worst["ready_us"]:.6f} µs')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--refresh-data', action='store_true', help='Re-extract bundled channels from retained EDF raw traces, without rerunning SPICE.')
    parser.add_argument('--edf-root', type=Path)
    parser.add_argument('--read-fixtures', type=Path, help='Directory containing fresh raw read-fixture CSVs and result JSONs.')
    parser.add_argument('--output-dir', type=Path, default=HERE)
    args = parser.parse_args()
    if args.refresh_data:
        root = find_edf_root(args.edf_root)
        fixtures = args.read_fixtures or root / 'build/readout_m1_20261214/read_fixtures/spice'
        refresh_data(root, fixtures.resolve())
    sources, data = load_data()
    plot_figure(sources, data, analyse(sources, data), args.output_dir.resolve())


if __name__ == '__main__':
    main()
