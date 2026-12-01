# Frequency dependence of the directional response

Author-requested manuscript figure, added 30 November 2026. This bundle reproduces Figure 10 of the manuscript; the private manuscript itself is not included.

Run `python3 plot.py` from this directory or pass its complete path from another directory. NumPy and Matplotlib suffice; no simulation or EDF data outside this folder is needed for replotting.

- [plot.py](plot.py): editable styles, colours, line types and annotation position near the top.
- [PDF](slope_vs_frequency.pdf), [SVG](slope_vs_frequency.svg), [PNG](slope_vs_frequency.png): vector publication exports and raster preview.
- [source_data/summary.json](source_data/summary.json), [CSV](source_data/slope_summary.csv): all 268 frequency/condition summaries used in the plot.
- [source_data/provenance.json](source_data/provenance.json): source checksums and reference to the full EDF evidence manifest.
- [plot_provenance.json](plot_provenance.json): summary/script hashes and plotting-library version.

The plot uses STIXGeneral 8.5 pt body/legend text, 7.5 pt tick labels and bold 9 pt axis labels, matching the existing bearing-response figure. It has no title or footer. The Gaussian width and angular fit interval form a two-line annotation in a rectangular box at the upper right. SVG text remains editable; PDF fonts are embedded.

Curves show free-intercept OLS slopes of mean OR−OL over −40° to +40°, with counts measured over 200 ms. The 67 frequency points are connected without smoothing. Shading is the pointwise 95% percentile bootstrap interval of the mean slope, based on 10,000 whole-trial resamples from 64 paired schedules. It is not trial SD or a simultaneous confidence band.

Targets have a Gaussian expected power spectrum with sigma 15 Hz. Background samples remain identical across target frequencies within each trial, with separate left/right 220–880 Hz noise. The result is a fixed-weight logical simulation; response curvature and sign reversals remain in the complete data. Full counts, traffic, stimulus metadata, methods and source snapshots are retained in the [parent evidence directory](../README.md).
