# Claims and evidence

Evidence checkpoint: 2 November 2026. The saved measurements and source model binaries are preserved. See the
[public snapshot record](PUBLIC_SNAPSHOT.md) for provenance and exclusions.

| Candidate statement | Supporting source | Boundary to state |
| --- | --- | --- |
| The selected matrix initializes correctly | [Matrix](../models/simscape/sky130_localisation_matrix.json), [structure audit](../results/inference/structure_check.json), [128-bit scan](../results/inference/plant_check.json) | 38 LRS/90 HRS, 4.9/3.3 nm, 300 K; initialization rather than programming pulses |
| Each source event drives a timed row operation and exactly one qualified delivery | [RTL](../hardware/rtl/diana_crossbar/README.md), [three complete traces](../results/inference/logical_inference.json) | Tested synchronous sources, finite queue; physical CDC/bias interface remains external |
| The selected read schedule produces correct electrical decisions | [Five SPICE fixtures](../results/spice/sky130_8x16/README.md) | 1,280 decisions; selected corners/fixtures, behavioural ReRAM/drivers, short transients |
| Actual RTL operates with the dynamic electrical plant and feedback | [Closed-loop result](../results/inference/closed_loop_results.json), [accepted log](../results/inference/closed_loop.log) | 200 us synthetic input, 16 reads/256 bits; four rows visited, all eight covered by separate plant scan |
| The acoustic network produces a reproducible nonlinear angle response | [Raw curves](../results/inference/logical_bearing_full/balance.png), [OL/OR](../results/inference/logical_bearing_full/output_counts.png), [CSV](../results/inference/logical_bearing_full/angular_summary.csv), [trial arrays](../results/inference/logical_bearing_full/trial_counts.npz) | Fixed-weight logical plant; 64 waveforms × eight conditions × 181 angles; reused schedules |
| The evaluated logical workloads service accepted events without loss | [Full workload summary](../results/inference/logical_bearing_full/results.json) | Peak pending 134/256; maximum wait 803.64 us; these are model/workload observations |
| The schematic can perform modelled write/read/erase operations | [Engineering report](../reports/SKY130_8x16_SPICE_Verification.pdf) | Separate operation testbench, pulse widths and model limitations |
| Operation power/energy was measured in simulation | [Report and boundaries](../hardware/analog/sky130_8x16/README.md) | Includes rail plus ideal driver output work; excludes physical driver/DAC/RTL/regulator/layout losses; not end-product power |

The writing can describe an architectural/simulation proof of concept now.
Measured bearing accuracy, fine resolution, complete physical read interfaces,
ASIC total power, yield and tapeout readiness need additional evidence.

The paper presents the raw nonlinear response and variability. It does not
report a straight-line decoder's angle-error score. A one-degree input sweep
is sampling density, not a demonstrated one-degree resolution.

## Current baseline — 1 December 2026

The production baseline uses **1.8 V SKY130 01v8 comparators with 50 fF compensation**,
with the original long-channel dimensions and 220 kohm bias resistor. VREAD is
an explicit 1.8 V rail; array selectors and routing retain 3.3 V VDD. The bias
stays at 0.5 V between reads, all comparators remain powered, and decisions stay live.

The [current native-feedback pilot](../results/spice/sky130_8x16/readout_baseline_20261201/README.md)
completes 16 reads / 256 decisions over 200 us, with all 305 recorded samples
matching the production VHDL reference. Energy includes both analogue rails,
all 34 ideal driver output ports and a pre-route SKY130B HD 1.8 V ASIC estimate:

| Window | Analogue | ASIC allocation | Combined |
| --- | ---: | ---: | ---: |
| Mean 4 us active row | 11.42 nJ | 43.22 nJ | 54.64 nJ |
| Mean 6.02 us complete slot | 23.26 nJ | 65.04 nJ | 88.30 nJ |
| Mean complete-slot increment above matching idle | — | — | 16.13 nJ |
| Whole 200 us pilot | 0.517 uJ | 2.161 uJ | 2.678 uJ |

Digital window energy is allocated from mean Liberty/VCD power. This synthetic
pilot does not establish energy per acoustic localisation. Physical driver/DAC
losses, a synthesized clock tree, regulators, pads, physical interfaces and routed
extraction are excluded. Setup/hold slack is +1.059/+0.124 ns at 100 MHz under
the documented ideal-clock and I/O assumptions; this is not physical signoff.

The nominal eight-row, 48 us scan consumes **46.98 nJ** in the amplifier bank and
**179.83 nJ** across the analogue rails, with 128/128 decisions and latest readiness
of **647.89 ns**. Those scan figures are rail-only, excluding ideal-driver work
and digital logic. Fresh five-fixture read checks cover 1,280 decisions for the
adopted circuit. Earlier circuit-selection measurements are retained as history.

Recheck saved voltages, energy windows and provenance without EDA tools:

```sh
python3 verification/spice/readout_baseline/check_saved.py
```

[Reproduction commands](../verification/spice/readout_baseline/README.md) include
native feedback, corner fixtures and the full-pin ASIC activity replay.

Non-volatile connectivity retains the programmed pattern without a retention
supply. It can enable event-triggered power gating between independent sensing
episodes and extend mission lifetime when standby savings exceed wake and
reinitialisation costs. Event detection and volatile-state reset/retention are
required; power-gated operation and its wake energy are not measured here.
