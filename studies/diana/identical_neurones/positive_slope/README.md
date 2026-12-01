# Positive-slope constrained optimisation

This run constrains the **same two fitted R-L branches** discussed with the user:
negative signed angles -60 to -5 degrees and positive signed angles +5 to +60
degrees. Both must have positive slope on the original signed theta axis:

```text
B(theta) = output_R(theta) - output_L(theta)
dB/dtheta > 0 for BOTH fitted branch lines
```

The angle axis and output subtraction order are fixed. The optimiser cannot
choose a decreasing orientation or replace theta with absolute theta.
The constraint concerns the two fitted lines; a positive fit does not itself
establish that every local segment of the measured response increases.

## Unchanged model and search parameters

All six neurones remain identical. The adjustable shared parameters are threshold,
internal input gain, leakage tick period, leakage probability and leakage step.
Exc and Inh are single-bit rails; internal charge is `gain*(Exc-Inh)`. The common
membrane floor remains -16. The controller waits 6 us from row assertion to valid,
then holds for 50 ns before starting the next row. Idle leakage remains active.
The ISCAS binary matrix, 22.5 cm microphone spacing, 300 Hz ideal binary stimulus,
100 us excitation pulse spacing and 200 ms measurement window are unchanged.
No hardware source is edited.

The search reuses [model.py](../model.py) and evaluation helpers from
[optimise.py](../optimise.py). The new entry point is
[positive_slope.py](../positive_slope.py). There is no copied neurone model.

## Hard constraint and selection

Each branch's per-trial least-squares slopes are computed against signed theta.
A candidate is eligible only when **both mean slopes are positive and both remain
positive after subtracting two standard errors** across trial schedules. This
margin avoids accepting an effectively flat response on sampling fluctuations.
It is a stability heuristic, not a claim of independent LFSR streams or a formal
confidence guarantee. Distinct LFSR initial states share the same recurrence.

Eligible candidates are ranked by the previous within-hemisphere 5/10-degree
ordering score with orientation fixed at **+1**. No cross-midline comparison or
spike-rate reward contributes. A constant midline step is ineligible, however
well it distinguishes left from right. Ineligible candidates cannot win over
eligible candidates. If none qualifies, the run records a diagnostic attempt
and reports failure instead of silently relaxing the constraint.

The full grid contains the same 10,836 common parameter sets as the previous
run. It uses 12 schedules on a 5-degree grid, followed by up to 80 diverse
finalists and a local parameter refinement on 32 new schedules and a 1-degree
grid. The chosen configuration is frozen before 64 new validation schedules.
Validation is checked against the same slope constraint; failure is reported
without reselection. All seeds and phases are in [protocol.json](protocol.json).

The earlier selection is reevaluated on these same fresh validation schedules
for a fair comparison; its saved configuration and original results remain
unchanged. They provide the comparison requested by this follow-up experiment.

## Reproduction and files

From the EDF repository root:

```bash
python3 -m unittest discover -s studies/diana/identical_neurones -p 'test_*.py' -v
python3 studies/diana/identical_neurones/positive_slope.py --workers 6
```

The new run overwrites only this subfolder's generated outputs. Compressed score
tables retain parameter selection provenance. Raw candidate trial arrays and
spike traces are not saved. The only graphs are output counts and count balance
with the two branch fits and fixed-positive ordering probabilities.

The software remains a functional twin of the agreed event/leak architecture;
this is not validation of microphone capture, broadband/noisy stimuli, RTL
execution, physical crossbar readout, or absolute bearing accuracy.

## Validation result — 28 October 2026

**Both fitted slopes are positive, and the sampling-stability constraint passes
on the untouched validation schedules.** The chosen settings are common to all
six neurones:

| Parameter | Value |
| --- | ---: |
| Threshold | 48 |
| Internal input gain | 16 |
| Leakage tick | 25 us |
| Leakage probability | 32768/65536 = 50% nominal |
| Leakage step | 1 |

Excitation and inhibition remain bits. There are no per-role parameter changes,
connection changes, angle transformations or output-sign reversals.

The grid contained 10,836 candidates, 215 of which passed the coarse constraint.
Eighty diverse candidates and 15 local neighbours were evaluated on the dense
refinement schedules; 38 passed the constraint. The winner was frozen before
64 new validation schedules, with no base-seed overlap with selection. Runtime
was 226 seconds. The selection remains unchanged after validation.

The two held-out fits to B = R-L, in output counts per 200 ms, are:

```text
-60 .. -5 degrees: B = -0.328734 + 0.042289 * theta   R² = 0.9523
 +5 .. +60 degrees: B = +0.191879 + 0.054699 * theta   R² = 0.9812
```

Theta is the original signed source angle in degrees. These positive derivatives
refer to the two fitted **balance** lines, not to the individual firing-rate
curves and not to a guarantee that every local measured segment increases.
The slopes minus two standard errors are +0.03347 and +0.04383 counts/degree,
respectively. The previous selection, reevaluated on the same schedules, gives
negative slopes -0.4011 and -0.4063.

| Held-out metric | Negative-angle branch | Positive-angle branch |
| --- | ---: | ---: |
| Slope, counts/degree | +0.04229 | +0.05470 |
| Change along the fitted 55-degree branch | +2.326 | +3.008 |
| RMS across-trial balance SD, counts | 1.581 | 1.714 |
| Mean 5-degree increasing-order probability | 53.85% | 54.45% |

The worst 5-degree interval has 47.06% increasing-order probability. No 5-degree
interval reaches 95%; the worse branch's mean 10-degree probability is 57.68%.
This ordering metric is an across-trial comparison with ties receiving half
credit; it is not accuracy of an absolute bearing decoder.

**The positive-slope constraint is met, but fine bearing discrimination remains
weak.** A 5-degree movement changes the fitted mean balance by only 0.21 to
0.27 count, against approximately 1.6 to 1.7 counts of across-trial variation.
The high R² values describe the means, not precise single-window bearing
estimates. The response is much shallower than the previous decreasing-slope
selection. The previous selection is plotted for comparison; its increasing-order
probabilities use the same fixed +1 direction here and must not be confused with
its earlier scores obtained in the decreasing direction.

Sample held-out means:

| Angle | Left output count | Right output count | R-L | Balance SD |
| --- | ---: | ---: | ---: | ---: |
| -60° | 118.297 | 115.656 | -2.641 | 1.963 |
| -30° | 119.609 | 117.750 | -1.859 | 1.622 |
| -5° | 119.938 | 119.391 | -0.547 | 0.907 |
| 0° | 119.875 | 119.922 | +0.047 | 0.486 |
| 5° | 119.297 | 119.812 | +0.516 | 0.891 |
| 30° | 117.594 | 119.719 | +2.125 | 1.657 |
| 60° | 115.156 | 118.406 | +3.250 | 2.268 |

All 6,253,130 captured source events were serviced in validation, without
buffer overflow. Maximum pending events: 2. Maximum wait: 6.07 us. Mean controller
occupancy: 1.97%. Mean per-neurone input rate: 1,413 Hz; mean per-neurone output
rate: 593 Hz.

Twenty tests passed, including five checks for the new constraint: positive
signed-angle fits pass, negative fits cannot be rescued by sign flips, absolute
angle is not substituted for signed theta, flat/midline-only responses fail,
and unstable positive averages fail the declared sampling margin.

The source hashes for the unchanged model and constrained entry point are in
[summary.json](summary.json). The evaluation-helper SHA-256 is
`4cd094298b6e52f26c21fdae9d63ea0cdff60d88be33400453a82a8395564d55`
for `../optimise.py`. The shared hardware reference and functional-model limits
remain those documented in the [previous report](../README.md).

![Output counts; solid constrained, dashed previous](01_output_counts.png)

![Balance, positive branch fits, and local discrimination](02_bearing_balance.png)
