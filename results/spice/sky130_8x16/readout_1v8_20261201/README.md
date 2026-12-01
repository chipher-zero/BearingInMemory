> Historical characterization retained unchanged. The adopted circuit and current
> operational energy are documented in [readout_baseline_20261201](../readout_baseline_20261201/README.md).

# Validated read-only 1.8 V comparison — 1 December 2026

Changing only the device family and supply does not make this amplifier faster.
Reducing compensation in a long-channel 1.8 V port improves isolated response
and lowers readout power. The native array becomes only
**3.09% earlier** because the unchanged
1 us control-driver filters dominate this tested read path.

## Compared circuits and conditions

The original opamp5v uses SKY130B g5v0d10v5 MOS at 3.3 V, 1 um channel lengths,
500 fF compensation, a 220 kohm bias resistor and multiplicity-10 output devices.
The direct port substitutes nfet_01v8/pfet_01v8 and a 1.8 V supply while retaining
those dimensions, bias resistance and compensation. The selected candidate
retains the same transistor dimensions and multiplicities but reduces
compensation to 50 fF. It is an open-loop continuous comparator, with no latch,
sleep control or production-schematic change. Bias current is not held equal
between supplies; the comparison is of these complete test circuits.

## Isolated amplifier

Reference is 20 mV; input steps between 2 and 38 mV (differential +/-18 mV),
with 1 ns edges, 2 us high/low intervals and 50 fF output load. Delay is measured
from input midpoint to the last output crossing of a valid 90% high or 10% low,
remaining valid until the next input reversal. TT/26.85 C results:

| Variant | Rising-valid delay (ns) | Falling-valid delay (ns) | Mean power (uW) |
| --- | ---: | ---: | ---: |
| hv33 | 915.1 | 942.7 | 319.90 |
| lv18 | 1643.5 | 1181.2 | 67.60 |
| lv18_cc50 | 594.1 | 357.9 | 51.75 |

The selected candidate's worst transition is about 1.6 times faster than the
original in this test, while its falling transition is about 2.6 times faster.
For the larger 2–250 mV input step at TT/50 fF, rising-valid delay improves
only from 122.24 to 108.24 ns. Thus the large small-signal/falling-edge gain
does not translate directly into the array's row-ready latency.
The 0.5 to 0.25 ns maximum-step refinement changes any isolated reported delay
by at most 0.0175 ns. Additional 5 fF loads, 2–250 mV steps and SS/FF at
26.85 C are retained in the per-corner summaries. Minimum-length all-device
resizings were rejected because their low output does not meet the 10% limit.
The retained long-channel candidate resolves both levels in the tested corners.

## Native eight-row array replay

The selected 38-LRS/90-HRS matrix is directly initialised. All eight rows are
selected sequentially for 4 us with 2 us breaks, consumption at 3 us, held
0.5 V bias, 100 ns source edges and the original 1 us driver filters. Only the
amplifier family, amplifier supply and compensation change. Other devices,
including access/routing MOS, retain their 3.3 V supply/controls. No shortened
RTL schedule was assumed. Readiness is the last transition to simultaneous
validity of all 16 raw outputs through the end of the active row.

| Quantity | Original 3.3 V | Candidate 1.8 V |
| --- | ---: | ---: |
| Worst all-column readiness | 668.56 ns | 647.89 ns |
| Mean all-column readiness | 667.40 ns | 647.71 ns |
| Sixteen-amplifier mean rail power | 5.6794 mW | 0.9787 mW |
| Combined analogue supply-rail power | 8.4471 mW | 3.7465 mW |
| Correct consume-time decisions | 128/128 | 128/128 |

All three +/-5 ns aperture checks per decision pass; every row remains valid
through deselection. Power averages cover 4–52 us, including the breaks.
Amplifiers remain continuously powered. The amplifier rail reduction is
82.77%; combined analogue rail
reduction is 55.65%.
These are rail-only values, excluding ideal-driver output work and digital
logic, and must not replace the complete operational-energy table in the paper.

Both array cases were refined from 5 to 2.5 ns maximum step. Maximum row-ready
changes are 1.059 ns (original) and
0.050 ns (candidate); rail-power changes
are -0.0009% and
-0.0069%, respectively.

## Boundary and reproduction

The nominal array replay validates supply-relative raw SENSE thresholds
(0.33/2.97 V originally, 0.18/1.62 V for the candidate). It does not validate
changed HDL/ADC interfaces or a closed-loop 1.8 V system. No layout extraction,
mismatch/noise yield, programming-voltage isolation or power-gated wake-up is
tested. A physical port needs those checks; these results establish an
exploratory read-only speed/power comparison.

Use the existing isolated EDA launcher to run compare.py with corner and
step-ns arguments, or array_compare.py with variant and step-ns arguments.
summarise.py reads the saved results. source_manifest.json records script,
native-source, PDK and trace hashes. Tool versions and image identity match
the retained operational-energy manifest; all production source bytes remain
unchanged. Large CSV traces and decks remain here under ignored build/.

## Retained energy evidence and portable reproduction

The exact-boundary integration in `energy_windows.json` gives the following
rail energies over the shared **4–52 us** interval (eight rows and their breaks):

| Quantity | Original 3.3 V | Retuned 1.8 V |
| --- | ---: | ---: |
| Sixteen-amplifier energy | 272.61 nJ | 46.98 nJ |
| All analogue supply rails | 405.46 nJ | 179.83 nJ |

`trace_manifest.json` identifies the original full-trace hashes and the selected
columns retained without numerical change in `array_*/readout_trace.npz`.
The compressed traces retain time, both supply currents, reference, all sixteen
raw comparator outputs and all sixteen bitline voltages. All transistor models
remain external PDK dependencies. Original execution helpers, decks, logs,
corner summaries, timestep results and hashes are preserved here; the original
run README is retained under execution_sources/.

The [portable runners and saved-data checker](../../../../verification/spice/readout_low_voltage/README.md)
write new outputs under build/. From the repository root:

```sh
python3 verification/spice/readout_low_voltage/check_saved.py
```

This reconstructs all 128 decisions and 384 aperture checks per variant,
continuous output validity through deselection, readiness and exact-boundary
rail energies. The original source snapshots preserve their execution paths;
the portable runners adapt path discovery and output location without changing
the test circuits. Their hashes are recorded in `portable_sources.json`.
The [separate operational pilot](../inference_energy_20261201/README.md)
retains the original analogue-plus-ASIC energy estimate; these two workloads
and accounting boundaries must remain distinct.
