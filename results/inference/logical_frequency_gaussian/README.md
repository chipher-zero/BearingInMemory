Historical execution record. The adopted 50 MHz data and runner are under
`results/inference/clock50_20261202/`,
`results/spice/sky130_8x16/readout_50mhz_20261202/` and
`verification/spice/readout_50mhz/`. Numerical historical evidence is unchanged.

# Gaussian-band target frequency sweep

Promoted on 30 November 2026 for the author-requested frequency-response figure and manuscript results. Original exploratory files remain under `build/frequency_sweep_20261130/full/`; no earlier evidence was overwritten.

This is a **fixed-weight logical acoustic simulation** using the RTL-matched 10 ns clock grid and 6.02 us minimum dispatch interval. It is separate from the dynamic Simscape pilot and transistor-level SPICE read fixtures.

## Protocol

- 67 target centre frequencies: 220–880 Hz at 10 Hz spacing.
- Gaussian expected target power spectrum, sigma 15 Hz (35.32 Hz FWHM), truncated at four sigma on fixed frequency-offset bins. A complex random envelope is translated to each centre frequency and its real waveform normalised to unit RMS.
- Clean, 20, 10 and 0 dB SNR conditions. Independent left/right 220–880 Hz backgrounds retain identical samples across centre frequencies and SNRs within a trial. SNR uses full-record RMS, so target/background spectral overlap can change near the background-band boundaries.
- The same 64 retained test schedules are paired across frequencies: envelope coefficients, background samples, neuronal seeds and leakage phase. These are reused schedules, not new independent validation waveforms.
- Angles −90° to +90° at 1° spacing; zeroed neuronal and queue states per angle; counts over 50–250 ms. No weights or neuronal parameters were retuned.
- Main slope: free-intercept OLS on the mean OR−OL count difference over ±40°. Slopes over ±20°/±30° are retained for interval sensitivity. No fitted angular-error metric is used.
- Pointwise 95% percentile bootstrap intervals use 10,000 resamples of whole trial identities, paired across frequencies/conditions. They are not simultaneous confidence bands.

## Files

| File | Contents |
| --- | --- |
| [protocol.json](protocol.json) | Recorded settings, complete schedules and original execution-source hashes |
| [trial_counts.npz](trial_counts.npz) | All counts and traffic, losslessly packed from the 67 original checkpoints |
| [summary.json](summary.json), [slope_summary.csv](slope_summary.csv) | Slopes, pointwise intervals, fit quality, raw response examples, dominance/reversals and traffic |
| [waveform_provenance.json](waveform_provenance.json) | Hashes of backgrounds, target envelopes and waveforms; realised spectral moments for every trial/frequency |
| [manifest.json](manifest.json) | Original checkpoint hashes, promotion scope, packing definition and checksums |
| [source/run.py](source/run.py), [source/summarise.py](source/summarise.py) | Exact source snapshots from the exploratory execution |
| [completed.json](completed.json) | Recorded completion and elapsed time |

`counts` axes are **frequency, condition, trial, angle, neurone**, shape `(67,4,64,181,10)`. Neurone order is aL, aR, N1, N2, N3, N4, N5, N6, OL, OR. `traffic` axes are frequency, condition, trial, angle, quantity, shape `(67,4,64,181,4)`. Quantities are completed reads, maximum queue occupancy, maximum wait in ns, and captured source events. All 67 arrays were checked for exact equality with the original int64 checkpoints after packing counts to int16 and traffic to int32. Counts range from 0 to 7200; the largest stored traffic value is 986100, within both selected storage ranges. Frequency and angle axes are included in the archive.

The complete sweep comprises 3,104,512 trial-angle-condition evaluations and 94,147,956,199 serviced reads. Maximum pending queue is 164/256 and maximum wait is 986.10 us. Every captured source event was serviced. No arithmetic or queue exception occurred.

The manuscript figure is maintained with its portable summary bundle in [fig_frequency_response](paper_figures/README.md). The full responses retain high-frequency curvature and outer-angle sign reversals; central slopes alone do not establish full-hemisphere discrimination.

## Reproduction

The exact execution sources are retained above. Runnable copies use the repository layout:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 verification/cosim/check_frequency_gaussian.py --output build/frequency_gaussian_new --workers 16
OPENBLAS_NUM_THREADS=1 python3 verification/cosim/summarise_frequency_gaussian.py build/frequency_gaussian_new
```

The runner refuses an existing output directory. It creates frequency checkpoints and verifies fixed background/envelope hashes across frequencies. The summariser reports the number of available frequencies and marks a partial sweep incomplete. Reproduction source copies are byte-identical to the preserved execution snapshots at promotion.

## Public transfer — 1 December 2026

The complete original 30 November run is retained in `original_run/`: all 67
int64 count/traffic checkpoints, per-frequency stimulus metadata, protocol,
progress/completion records and original statistical summaries. The compact
`trial_counts.npz` above preserves the same values. `source/edf_manifest.json`
is the unchanged EDF promotion manifest; the local `manifest.json` accounts
for this public layout. Historical `build/` paths in provenance identify the
original execution, not required directories in this snapshot.

Figure 10 and its standalone plotting sources are in
[paper_figures/](paper_figures/README.md). To regenerate the original statistics
without rerunning the simulation, copy the saved run into a new build folder:

```sh
mkdir -p build
cp -r results/inference/logical_frequency_gaussian/original_run build/frequency_statistics
OPENBLAS_NUM_THREADS=1 python3 verification/cosim/summarise_frequency_gaussian.py build/frequency_statistics
```

To replot without changing the saved publication exports:

```sh
cp -r results/inference/logical_frequency_gaussian/paper_figures build/frequency_figure
python3 build/frequency_figure/plot.py
```

Install dependencies from `verification/cosim/requirements-logical.txt`.
The shared waveform helpers, simulation engines, selected matrix and seed
schedule already present in this snapshot match the recorded execution hashes.
