# Bearing optimisation with six identical DIANA neurones

The latest follow-up is the [positive-slope constrained run](positive_slope/README.md).
It keeps this model and shared parameters, while requiring positive slopes for
both R-L branch fits on signed theta. This page records the earlier
unconstrained selection used as its comparison.

This experiment tests the fixed ISCAS network with one common neurone model.
The selectable parameters are threshold, internal binary-input gain, leakage
period, leakage probability and leakage step. They are shared by the two input,
two interneurone and two output instances. Distinct LFSR states provide different
leak sequences without changing their update law. Parameters stay fixed during
each trial.

The source code, two figures and compact scores/summary are kept here. Earlier
experiments using role-specific thresholds were invalid for this architecture
and their generated results and obsolete code have been deleted.

## Fixed architecture and timing

Each neurone consumes two bits, Exc and Inh, with internal contribution
`gain * (Exc - Inh)`. Both asserted rails cancel. The signed 16-bit membrane has
a common floor of -16. A threshold crossing emits a spike and subtracts the
threshold. Gain is restricted to at most the threshold, so one accepted event
never requires more than one output spike.

The bank has source rows `[aL, aR, IL, IR]` and column pairs
`[IL_E, IL_I, IR_E, IR_I, ML_E, ML_I, MR_E, MR_I]`:

```text
1 0  0 0  1 0  1 0
0 0  1 0  1 0  1 0
0 0  0 0  0 0  0 1
0 0  0 0  0 1  0 0
```

A written matrix pair `10` means Exc=1, Inh=0. Both input neurones excite both
output neurones and their corresponding interneurone. Each interneurone inhibits
the opposite output. There is no output-to-input feedback.

The controller captures every source spike, asserts its row, waits **6 us**,
asserts valid once, and releases the row 50 ns later. The 30 ns reported-spike
latency is functional bookkeeping retained from the prior model; it is not a
measured crossbar timing. Leakage continues on its own time grid, including when
the controller is idle. Only simultaneous queued arrivals use round-robin tie
arbitration; otherwise service is oldest-first. Every simulation asserts that
all captured source events are serviced and raises an error on queue overflow.

The stimulus remains an ideal 300 Hz tone represented by binary excitation
pulses spaced 100 us apart during each positive half-cycle. The microphone
spacing is 22.5 cm; ITD is `d*sin(angle)/343`. Positive angle means the right
channel leads. Counts are measured from 50 to 250 ms: a **200 ms** observation
window. Trials vary the tone onset, leakage phase and six-neurone LFSR state set.

## Selection protocol

Only angle pairs wholly inside **+5 to +60 degrees** or **-60 to -5 degrees**
contribute. The balance is output count `R - L`. For each pair, the ordering
probability compares counts from different trial schedules, awarding half credit
to ties. The diagonal pairing of the same schedule is excluded. A constant
response on each hemisphere scores chance even if its midline transition is
perfect.

The objective is 0.40 times the worse hemisphere's mean 5-degree ordering
probability, plus 0.35 times the worst individual 5-degree interval across both
hemispheres, plus 0.10 times the worse hemisphere's lower quintile of 5-degree
ordering probabilities, plus 0.15 times the worse hemisphere's mean 10-degree
ordering probability. The response may increase or decrease with angle, but one
orientation is selected during training and frozen before validation. No spike
rate or correct-side term is rewarded.

The full grid has 10,836 combinations, including the common reference T=6,
gain=1, 1 ms leakage, probability 32768/65536, step=1. Thresholds span 2 to 64,
gains 1 to 32 subject to gain <= threshold, leakage periods 25 us to 5 ms,
probabilities 0, 8192, 32768, 57344 or 65535 out of 65536, and steps 1, 2, 4 or 8.
The exact grid and deterministic schedules are specified in
[optimise.py](optimise.py) and [protocol.json](protocol.json).

Selection first uses 12 schedules and a 5-degree grid, then checks 80 diverse
finalists plus the common reference on 32 new schedules and a 1-degree grid.
A local one-coordinate parameter search refines the best finalist. Candidates
with no output in eight endpoint probe cases are screened as chance, rather
than rewarded or penalised for their rate. The selected parameters and response
orientation are frozen before 64 new validation schedules on a 1-degree grid.

A discarded preliminary search used a mean/quintile objective and produced a
reversal near 30 degrees. That motivated the explicit worst-interval term above.
The final protocol uses fresh schedules at every stage; no outputs from the
preliminary search are retained.

## Reproduction

Python 3, NumPy, Numba and Matplotlib are required. From the EDF repository root:

```bash
python3 -m unittest discover -s studies/diana/identical_neurones -p 'test_*.py' -v
python3 studies/diana/identical_neurones/optimise.py --workers 6
python3 studies/diana/identical_neurones/model.py --config studies/diana/identical_neurones/selected.json --angle 30
```

The search overwrites this folder's generated scores, parameters, summaries and
two graphs. Candidate trial arrays and event traces are not saved.
`baseline.json` is the valid all-identical reference, not the old 6/3/1 network.
`selected.json` is the final shared configuration. `angular_summary.csv` retains
only angular means and standard deviations. `search_scores.csv` and
`refined_scores.csv` retain compact selection scores.

## Scope and provenance

This is a functional twin of the agreed event/independent-leak architecture.
It is not RTL equivalence, measured microphone capture, an analogue crossbar
simulation or a broadband/noisy localisation benchmark. The fixed synthetic
input encoding and periodic stimulus can cause timing-dependent response
structure. Distinct seeds of the same LFSR recurrence do not establish independent
random processes. A good line fit to mean counts does not establish single-window
angular accuracy; the held-out ordering probabilities expose that distinction.

The reference binary-rail RTL is the sibling repository's
`hardware/rtl/Neural_Node_LFSR.sv`, inspected at CBRAM_Crossbar commit
`e05bcc65578ee854b33b01521384f8868cc0ac4f`, file SHA-256
`010a496ed77ea77a95da7bb36e04a8b0ccffccd514e642db9eaaf79939941694`.
Its complete update is tick-gated; the software event/leak separation and common
internal gain are explicit functional changes. No hardware source was edited.
EDF base commit is `1828e2b0a9bb0103fe38e30d9503aaf40964b573`; source hashes for
this run are recorded in `summary.json`.

## Held-out results (28 October 2026)

The selected common configuration is **threshold 64, gain 24, leakage step 1
at 25 us ticks with nominal probability 57344/65536 = 87.5%**. The internal
arithmetic is therefore `deltaV = 24*(Exc-Inh)`. The membrane floor remains -16.
All six instances use these values throughout the run.

The complete grid search and refinement took 210 seconds. Selection used 12
coarse schedules, 32 separate refinement schedules, 81 dense finalists including
the reference, and 14 local neighbours. Final validation used 64 new schedules
with no base-seed overlap with either selection stage; no parameters or response
orientation were reselected using validation.

| Held-out metric, 200 ms windows | Common reference | Selected |
| --- | ---: | ---: |
| Mean 5-degree ordering, positive branch | 49.6% | 72.0% |
| Mean 5-degree ordering, negative branch | 49.8% | 71.4% |
| Worst individual 5-degree ordering interval | 43.5% | 49.3% |
| Worse branch mean 10-degree ordering | 49.8% | 83.9% |
| 5-degree intervals reaching 95% ordering | 0% | 0% |
| Positive branch line fit R², mean balance | 0.099 | 0.864 |
| Negative branch line fit R², mean balance | 0.142 | 0.843 |
| Mean input spike rate, per neurone | 781 Hz | 1,500 Hz |
| Mean output spike rate, per neurone | 182 Hz | 621 Hz |
| Mean controller occupancy | 1.01% | 2.18% |
| Maximum pending source events | 2 | 2 |

Ordering probability compares two independent selections of trial schedule,
excluding matched-schedule pairs and giving ties half credit. It is a relative
bearing discrimination measure, not the percentage of absolute bearings
estimated correctly, and not a confidence interval. The trial family is limited
to the ideal stimulus and seed/phase variation specified above.

The selected response contains more within-hemisphere information than the
common reference. The line fits on the mean balances are:

```text
+5 .. +60 degrees: B =  19.694 - 0.40546 * angle   (R² = 0.864)
-60 .. -5 degrees: B = -19.075 - 0.39543 * angle   (R² = 0.843)
B = right output spikes - left output spikes, per 200 ms
```

These lines describe average trends; they are not calibrated bearing decoders.
Curvature and the high-angle plateau make a single inverse line unsuitable
across the entire domain. For example, on the positive branch:

| Angle | Mean balance | Trial SD |
| --- | ---: | ---: |
| 5° | 23.219 | 4.131 |
| 10° | 18.625 | 3.485 |
| 20° | 9.969 | 3.065 |
| 30° | 4.750 | 2.000 |
| 40° | 1.109 | 0.945 |
| 50° | 0.297 | 0.582 |
| 55° | 0.125 | 0.378 |
| 60° | 0.078 | 0.324 |

**This improves average bearing discrimination but does not establish reliable
5-degree resolution throughout 5–60 degrees.** Sensitivity collapses toward
50–60 degrees, where the output approaches a plateau. The worst interval is
still at chance and none reaches 95% ordering. A neat-looking mean curve or its
R² must not hide this limitation. These are the best parameters found by the
specified bounded grid and local search; global optimality is not established.

All 6,911,846 source events in the selected validation sweeps were serviced.
Maximum wait was 6.07 us, with no queue overflow. Fifteen tests passed: twelve
model/controller contracts and three checks that the bearing objective rejects
a midline-only step, exposes within-branch reversals and respects the frozen
response orientation.

![Output spike counts](01_output_counts.png)

![Bearing balance and local discrimination](02_bearing_balance.png)
