#!/usr/bin/env python3
"""One continuous fit per panel, with square (1:1 box-aspect) axes.

Edit balance_fit_config.json for titles, text, position, fonts and intervals.
Linear: one OLS line across the central interval, including zero.
Tanh: one b+A*tanh((theta-theta0)/w) across the full fitted interval.
Run from any working directory. Requires numpy, scipy, matplotlib.
"""
from __future__ import annotations

import csv
import hashlib
import json
import warnings
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent
os.environ.setdefault("MPLCONFIGDIR", "/tmp/edf-bearing-matplotlib")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import MaxNLocator
from scipy.optimize import curve_fit, OptimizeWarning


def line_fit(x, y):
    slope, intercept = np.polyfit(x, y, 1)
    residual = y-(slope*x+intercept)
    sse = float(residual@residual)
    return dict(slope=float(slope), intercept=float(intercept),
                r2=1-sse/float(np.sum((y-y.mean())**2)),
                rmse_spikes=float(np.sqrt(sse/len(x))),
                max_residual_fraction=float(np.max(abs(residual))/np.ptp(y)),
                angle_min_deg=float(x.min()), angle_max_deg=float(x.max()),
                n_angles=len(x))


def save_figure(fig, stem, dpi):
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    box = fig.bbox
    for ax in fig.axes:
        for item in [ax.title, *ax.texts]:
            extent = item.get_window_extent(renderer)
            assert (extent.x0>=box.x0 and extent.x1<=box.x1 and
                    extent.y0>=box.y0 and extent.y1<=box.y1), item.get_text()
    for ext in ("svg", "pdf", "png"):
        fig.savefig(HERE/f"{stem}.{ext}", dpi=dpi, facecolor="white")
    plt.close(fig)


def tanh_response(theta, amplitude, width_deg, centre_deg, offset):
    return offset + amplitude*np.tanh((theta-centre_deg)/width_deg)


def tanh_fit(theta, mean):
    candidates = []
    for width in (15., 40., 80.):
        with warnings.catch_warnings():
            warnings.simplefilter("error", OptimizeWarning)
            params, cov = curve_fit(
                tanh_response, theta, mean,
                p0=[np.ptp(mean)/2, width, 0, float(mean.mean())],
                bounds=([0, .001, -90, -2000], [5000, 500, 90, 2000]),
                maxfev=20000)
        assert np.isfinite(params).all() and np.isfinite(cov).all()
        residual = mean-tanh_response(theta, *params)
        candidates.append((float(residual@residual), params))
    sse, params = min(candidates, key=lambda row: row[0])
    a, w, centre, b = map(float, params)
    return dict(amplitude=a, width_deg=w, centre_deg=centre, offset=b,
                r2=1-sse/float(np.sum((mean-mean.mean())**2)),
                rmse_spikes=float(np.sqrt(sse/len(theta))),
                angle_min_deg=float(theta.min()), angle_max_deg=float(theta.max()),
                n_angles=len(theta))


def write_csv(name, rows):
    with (HERE/name).open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    cfg = json.loads((HERE/"balance_fit_config.json").read_text())
    report = json.loads((SOURCE/"results.json").read_text())
    with np.load(SOURCE/"trial_counts.npz", allow_pickle=False) as raw:
        counts = raw["test"]
    assert counts.shape == (8, 64, 181, 10)
    theta = np.array(report["angles_deg"], dtype=float)
    difference = counts[..., -1]-counts[..., -2]
    means, sds = difference.mean(1), difference.std(1, ddof=1)
    st, labels = cfg["style"], cfg["labels"]
    plt.rcParams.update({
        "font.family": st["font_family"], "font.size": st["font_size"],
        "mathtext.fontset": "stix", "axes.titlesize": st["title_size"],
        "axes.titleweight": "bold", "axes.labelweight": "bold",
        "axes.linewidth": .6, "xtick.major.width": .6, "ytick.major.width": .6,
        "xtick.major.size": 2.5, "ytick.major.size": 2.5,
        "xtick.labelsize": 7.5, "ytick.labelsize": 7.5,
        "svg.fonttype": "none", "pdf.fonttype": 42, "ps.fonttype": 42,
    })
    linear, tanh = [], []
    for case, mean in zip(report["cases"], means):
        lo, hi = cfg["cases"][case]["linear_fit_deg"]
        assert lo < 0 < hi, "Linear region must cross zero: one continuous fit."
        mask = (theta>=lo) & (theta<=hi)
        linear.append(dict(case=case, **line_fit(theta[mask], mean[mask]), n_trials=64))
        lo, hi = cfg["tanh_fit_interval_deg"]
        mask = (theta>=lo) & (theta<=hi)
        tanh.append(dict(case=case, **tanh_fit(theta[mask], mean[mask]), n_trials=64))

    square_checks = {}
    for mode, fits in (("linear", linear), ("tanh", tanh)):
        fig, axes = plt.subplots(2, 4, figsize=st["figure_size_inches"])
        fig.subplots_adjust(left=.105, right=.985, bottom=.115, top=.94,
                            wspace=.43, hspace=.42)
        fig.supxlabel(labels["x"], y=.025, fontsize=9, fontweight="bold")
        fig.supylabel(labels["y"], x=.015, fontsize=9, fontweight="bold")
        for c, (case, ax, fit) in enumerate(zip(report["cases"], axes.flat, fits)):
            mean, sd = means[c], sds[c]
            ax.set_box_aspect(st["box_aspect"])
            ax.axhline(0, color=".65", lw=.55, zorder=0)
            ax.grid(color=".90", lw=.4)
            ax.set_axisbelow(True)
            ax.fill_between(theta, mean-sd, mean+sd, color=st["data_colour"],
                            alpha=st["sd_alpha"], lw=0)
            ax.plot(theta, mean, color=st["data_colour"], lw=1.0)
            x = np.linspace(fit["angle_min_deg"], fit["angle_max_deg"], 721)
            if mode=="linear":
                y = fit["slope"]*x+fit["intercept"]
                b = fit["intercept"]
                text = labels["linear_template"].format(
                    **fit, intercept_signed=f"{'−' if b<0 else '+'} {abs(b):.1f}")
            else:
                y = tanh_response(x, fit["amplitude"], fit["width_deg"],
                                  fit["centre_deg"], fit["offset"])
                text = labels["tanh_template"].format(**fit)
            # Exactly one fitted curve per panel, continuous across zero.
            ax.plot(x, y, color=st["fit_colour"], lw=1.2, ls=(0,(3,2)), zorder=4)
            if st["show_annotations"]:
                ax.text(*labels[f"{mode}_xy"], text, transform=ax.transAxes,
                        ha="left", va="top", fontsize=st["annotation_size"],
                        linespacing=1.25)
            ax.set_title(f"({chr(97+c)}) {cfg['cases'][case]['title']}", pad=5)
            ax.set_xlim(-95, 95)
            ax.set_xticks([-90, 0, 90])
            ax.yaxis.set_major_locator(MaxNLocator(nbins=4))
            tf = tanh[c]
            ty = tanh_response(theta, tf["amplitude"], tf["width_deg"],
                               tf["centre_deg"], tf["offset"])
            ylo, yhi = min((mean-sd).min(), ty.min()), max((mean+sd).max(), ty.max())
            ax.set_ylim(ylo-.12*(yhi-ylo), yhi+.12*(yhi-ylo))
        fig.canvas.draw()
        ratios = [ax.get_window_extent().height/ax.get_window_extent().width for ax in axes.flat]
        assert all(np.isclose(r, 1., atol=1e-9) for r in ratios), ratios
        assert all(len(ax.lines)==3 for ax in axes.flat)  # zero, data, ONE fit
        square_checks[mode] = ratios
        save_figure(fig, f"balance_{mode}_fits", st["png_dpi"])

    rows = []
    for case, mean, sd, lf, tf in zip(report["cases"], means, sds, linear, tanh):
        ty = tanh_response(theta, tf["amplitude"], tf["width_deg"], tf["centre_deg"], tf["offset"])
        for i, angle in enumerate(theta):
            rows.append(dict(case=case, angle_deg=float(angle), balance_mean=mean[i],
                balance_sd=sd[i], linear_prediction=lf["slope"]*angle+lf["intercept"]
                if lf["angle_min_deg"]<=angle<=lf["angle_max_deg"] else "",
                tanh_prediction=ty[i], tanh_residual=mean[i]-ty[i]))
    write_csv("balance_linear_fit_parameters.csv", linear)
    write_csv("balance_tanh_fit_parameters.csv", tanh)
    write_csv("balance_fit_curves.csv", rows)
    details = dict(
        source_hashes={p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                       for p in [SOURCE/"trial_counts.npz", SOURCE/"results.json"]},
        response="OR-OL within each trial, then mean and sample SD (ddof=1) across all 64 trials",
        linear_model="One OLS fit y=m*theta+b per condition, across the zero-bearing point; intercept free",
        linear_interval="Common central interval -40..40 deg, editable per condition; outer saturation/reversals excluded from linear fit but remain plotted",
        tanh_model="One b+A*tanh((theta-theta0)/w) per condition, fitted to all 181 angles from -90..90 deg",
        fit_weighting="Equal weight per angle mean, unweighted least squares",
        tanh_optimizer="scipy curve_fit; bounds A 0..5000, w .001..500 deg, theta0 -90..90 deg, b -2000..2000; initial widths 15,40,80 deg; lowest SSE retained",
        interpretation="Descriptive response fits, not held-out bearing-estimation accuracy; full-range tanh cannot reproduce nonmonotonic outer tails",
        rendered_axes_height_over_width=square_checks, scope=report["scope"],
        linear_fits=linear, tanh_fits=tanh)
    (HERE/"balance_fit_details.json").write_text(json.dumps(details, indent=2)+"\n")
    print("Created two figures: eight square panels each, exactly ONE continuous fit in each panel.")
    print("Linear: one OLS line on -40..40 degrees. Tanh: one fit over -90..90 degrees.")
    print("Square axes verified from rendered pixel dimensions.")


if __name__=="__main__":
    main()
