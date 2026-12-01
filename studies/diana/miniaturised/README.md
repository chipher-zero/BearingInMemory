# Final physical-order rerun with 6-bit membrane and 8-bit LFSR

The final 28 October physical-order stochastic simulation was rerun on
29 October with the miniaturised neurone state, alongside an original-width
control. The full protocol is retained: 32 clean calibration waveforms per
band, 64 test waveforms per each of eight acoustic conditions, and all 181
integer test angles from -90 to +90 degrees. No weights, neurone parameters,
controller timing or waveform schedules were retuned.

The [four-page comparison report](output/pdf/diana_miniaturised_rerun.pdf)
contains metrics, left/right output counts, R-L balance with trial SD bars,
and a magnified view of the changes. Original result files remain intact.

## What is explicitly miniaturised

- Every membrane update uses the RTL's signed-six-bit encoding (-32..31).
  Python has no native int6 dtype: encoded values are held in int8 containers,
  with bounds checked before every store. Overflow raises an error. The event
  intermediate has the RTL's seven-bit guard range (-64..63), also checked.
- LFSR state uses uint8 storage, the left-shift recurrence with old bits
  7,5,4,3 XOR into bit 0, strict comparator `<224`, and nonzero seeds mapped by
  `((base_seed + 7919*logical_id - 1) % 255) + 1`.
- The selected thresholds remain 3/7/2, gain 2, floor -16, leak step 1, and
  leak interval 312 us. The eight-row/16-column physical bank, event-before-leak
  ordering, 6-us settle, 50-ns release hold and 30-ns reported-spike latency are
  unchanged. Counts use the 50-250 ms observation window.

The previous LFSR-width study retained the int16 membrane operations as its
reference. This rerun additionally applies explicit six-bit encoding throughout
the full event simulation, rather than checking only final membrane values.
`engine.py` snapshots the same controller engine with only the state containers,
seed modulus and imported state operations changed. `rerun.py` verifies that
source relationship before running.

## Results

| Metric | Original 16-bit membrane / 16-bit LFSR | Miniature 6-bit membrane / 8-bit LFSR |
| --- | ---: | ---: |
| Full-angle mean absolute bearing error | 14.297315 deg | 14.295105 deg |
| Full-angle RMSE | 16.779550 deg | 16.777366 deg |
| Shared clean calibration slope | 8.436163 | 8.440222 |
| Maximum queue occupancy | 136 | 135 |
| Maximum queue wait | 816.77 us | 812.90 us |
| Mean controller busy | 73.6518% | 73.6483% |
| Captured events serviced | 2,808,353,531 / all | 2,808,341,188 / all |
| Membrane/intermediate overflows | None | None |

The miniature-minus-original paired mean MAE difference is -0.002210 degree.
The conditional 95% waveform-bootstrap interval is [-0.046744,+0.043037]
degree. The largest condition-level MAE increase is +0.053648 degree, in the
0-dB background case. The curves and bearing performance are preserved to the
resolution of this matched comparison; the tiny aggregate change does not
establish an improvement.

All 1,448 condition/angle baseline output means and SDs reproduce yesterday's
saved stochastic results exactly. All miniature output means and balance SDs
match the earlier eight-bit-LFSR check exactly, confirming that explicit
six-bit storage adds no change to those results. No overflow or dropped source
event occurred. The rerun completed in 229.14 seconds.

Each model uses its own single clean-noise calibration slope, as in yesterday's
protocol. The bootstrap resamples whole matched waveform/schedule identities,
preserving within-waveform angle/condition dependence. Calibration-slope
uncertainty is excluded. Reused test schedules make this a reproduction and
matched width comparison, not an independent new validation set.

The eight-bit LFSR changes individual leak/spike sequences and repeats every
79.56 ms. The exact leak fraction is 223/255, compared with 57343/65535 for
sixteen bits. The original response nonlinearities and curve reversals remain;
miniaturisation does not establish accurate 5-degree bearing resolution,
microphone capture, physical crossbar behaviour or board timing closure.

## Reproduce

From EDF with the simulation Python (NumPy, Numba and Matplotlib):

```bash
python3 -m unittest discover -s studies/diana/miniaturised -p 'test_*.py' -v
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 studies/diana/miniaturised/rerun.py --workers 6
python3 studies/diana/miniaturised/report.py --plots-only
```

Generate the PDF with a Python containing ReportLab:

```bash
python3 studies/diana/miniaturised/report.py --pdf-only
```

If both plotting/PDF packages are installed in the same runtime, omit the
report flags to generate both in one command. The Codex bundled PDF runtime
was used for the delivered report. The five arithmetic tests exhaust the
selected stored states and binary inputs, supported guard-bit boundary cases,
all signed-six-bit values/leak steps, and rejected out-of-range values.

`summary.json` retains parameters, source/protocol hashes, metrics, queue
statistics, comparison flags and the unchanged physical setup. `protocol.json`
copies the exact waveform/seed/phase schedules. `angular_summary.csv` retains
output means and SDs. Full per-trial count arrays remain in memory only.

![Original and miniaturised R-L balance](02_balance_comparison.png)
