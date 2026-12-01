# Difference-response fits

`balance_linear_fits` and `balance_tanh_fits` are exported as editable SVG,
embedded-font PDF and 600-dpi PNG. Each has 2 rows × 4 columns of **square axes**
using `ax.set_box_aspect(1)`, verified against rendered dimensions. Only
subfigure titles are present. The rejected two-hemisphere fit revision and
all its files were deleted.

Edit `balance_fit_config.json` to change titles, axis labels, annotation
wording/positions, font sizes, colours and fitting intervals. Regenerate:

```bash
python results/inference/logical_bearing_full/paper_figures/plot_balance_fits.py
```

Requires NumPy, SciPy and Matplotlib. The plotting script is self-contained.
All data come from the retained parent `trial_counts.npz`
and `results.json`; no simulation runs are needed.

Blue curves show mean OR−OL spike counts per 200 ms, with ±1 sample SD across
all 64 test trials. Differences are calculated before averaging. All 181
angles remain plotted, without smoothing. Dashed black curves are fits.

**Linear figure:** exactly **one line per panel**, `y=mθ+b`, fitted by ordinary
least squares over the common central interval −40°…+40°, including zero.
The intercept is free. Lines are drawn only within that interval. There are
no left/right fits, junctions or separate intercepts. The interval avoids outer
saturation and reversals and is explicitly editable per condition; it was not
chosen to meet an R² threshold. The remaining curvature is reflected in R².

**Tanh figure:** exactly **one continuous curve per panel**,
`y=b+A*tanh[(θ−θ0)/w]`, fitted over the full −90°…+90° range. A and b are
in spikes per 200 ms; θ0 and w are in degrees. Four parameters are free,
so a zero intercept or perfect symmetry is not imposed. Three optimizer
starting widths are tried, retaining the smallest residual sum of squares.
A single monotonic tanh cannot reproduce outer reversals, especially for
high-band white noise; all these samples remain in the fit and its metrics.

Both fits use equally weighted angle means. R² describes response shape,
not independently validated angular accuracy. Each condition has identical
y limits between the two figures. Square refers to the physical axes box;
degrees and spike counts retain their own numerical scales.

`balance_linear_fit_parameters.csv` and `balance_tanh_fit_parameters.csv`
contain eight fits each. `balance_fit_curves.csv` contains all plotted means,
SDs, predictions and tanh residuals. `balance_fit_details.json` records models,
source hashes, fit parameters, optimizer settings and rendered aspect checks.
