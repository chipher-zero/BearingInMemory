# Eight-bit stochastic-leak check

This study compares the selected 16-bit LFSR with a fixed 8-bit candidate.
Neurone thresholds (3/7/2), gain (2), membrane floor (-16), leak step (1),
312-us leak interval, physical memory map and controller timing are unchanged.
The RTL membrane remains six bits.

| Property | Original | Candidate |
| --- | ---: | ---: |
| LFSR width | 16 | 8 |
| Feedback bit indices, shifted left | 15,13,12,10 | 7,5,4,3 |
| Strict leak comparator threshold | 57344 | 224 |
| Nominal probability | 0.875 | 0.875 |
| Exact full-period leak fraction | 57343/65535 | 223/255 |
| Nonzero-state period in ticks | 65535 | 255 |
| Repeat interval at 312 us/tick | 20.44692 s | 79.56 ms |

Reducing this width changes the stochastic process. It cannot preserve the
16-bit spike sequence, even when the nominal probability is retained. Each
200-ms measurement spans approximately 2.51 periods of the 8-bit recurrence.
Different nonzero seeds remain phase shifts of the same recurrence, rather
than independent random streams.

## Method

`engine_8bit.py` snapshots the original next-event engine with only the seed
modulus changed from 65535 to 255 and the imported recurrence changed to eight
bits. `compare.py` checks this exact source relationship and verifies that its
16-bit call matches the original `run_one`. The original simulation engine and
its selected result files are preserved.

The physical-order study's 32 calibration waveforms per clean band and 64 test
waveforms per each of eight conditions are reused for a matched comparison.
Each width gets its own single clean calibration slope. Calibration uses a
5-degree grid; testing uses all 181 integer angles from -90 to +90 degrees.
MAE excludes only angles with absolute value below 5 degrees. Both widths use
the same source waveforms, original trial base seeds and leak phases. Eight-bit
initial states use `((base_seed + 7919*logical_id - 1) % 255) + 1`; each trial
has ten distinct logical seeds, although different trials can map to the same
8-bit base seed. Nothing is reoptimised.

Paired MAE differences are averaged within each complete waveform/schedule
identity, then a 20,000-resample bootstrap over those 64 identities gives a
95% interval. Angles and conditions from one waveform are not treated as
independent observations. Calibration-slope uncertainty is not included.

Before reading the comparison, the engineering screen was set to an upper
paired-MAE 95% interval bound no greater than +1 degree, no individual condition
MAE increase above 1 degree, and no condition losing more than 0.5 percentage
points of correct output dominance. These margins are a declared screening
choice, not previously agreed application acceptance requirements or a formal
proof of statistical equivalence. The same test schedules were used by the
prior study, so this is not a fresh independent validation set.

All 255 nonzero seeds are exhaustively checked for period 255, exclusion of
zero and exactly 223 accepted leak draws. The RTL regression checks both widths
against their respective recurrences while retaining the unchanged int16 Python
membrane operations as reference. It checks core/bank outputs and synthesis,
including the actual six-bit membrane and 8/16-bit LFSR netlist widths.

## Results and implementation decision

The matched run completed in 215.16 seconds and reproduced the saved 16-bit
calibration slope and full-test MAE to numerical precision.

| Metric | 16 bits | 8 bits |
| --- | ---: | ---: |
| Shared calibration slope, counts/degree | 8.436163 | 8.440222 |
| Full-angle mean absolute error | 14.297315 deg | 14.295105 deg |
| Full-angle RMSE | 16.779550 deg | 16.777366 deg |
| Maximum queue occupancy | 136 | 135 |
| Maximum queue wait | 816.77 us | 812.90 us |
| Mean controller busy | 73.6518% | 73.6483% |
| Captured events serviced | All | All |

The paired mean MAE change (eight minus sixteen bits) is -0.002210 degree,
with a conditional waveform-bootstrap 95% interval of [-0.046744,+0.043037]
degree. The largest condition-level MAE increase is 0.053648 degree (0-dB
background); the largest dominance loss is 0.018169 percentage point
(10-dB background). All declared engineering screens pass. This tiny aggregate
difference is not evidence that eight bits improves bearing accuracy.

The 64 original test schedules map to 55 distinct eight-bit base seeds. The
independent acoustic waveforms remain matched across widths. The shorter,
periodic recurrence remains a limitation outside the tested workload.

The RTL now defaults to `LFSR_BITS=8`, retaining `LFSR_BITS=16` for reproduction.
This reduces LFSR state across ten neurones from 160 to 80 bits. The membrane
remains six bits. Both modes pass GHDL core/bank checks and synthesis; the
eight-bit mode uses the expected eight-bit LFSR register. Final mapped resource
and timing savings still require implementation tools.

## Reproduce

From EDF, with Python, NumPy, Numba, Matplotlib and GHDL available:

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 studies/diana/lfsr_width/compare.py --workers 6
python3 hardware/rtl/diana_event/tb/check_model.py
```

Only compact metrics and angular means/standard deviations are saved in
`summary.json` and `angular_summary.csv`; full per-trial arrays remain in memory.
The summary records input hashes, elapsed time and the number of distinct
mapped 8-bit test seeds. This synthetic functional comparison does not establish
microphone performance, physical crossbar behaviour or board timing closure.
