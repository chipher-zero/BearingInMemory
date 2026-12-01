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

## Energy and low-voltage extension — 1 December 2026

The [200 us operational pilot](../results/spice/sky130_8x16/inference_energy_20261201/README.md) supports 116.96 nJ per complete slot, with a 10.08 nJ increment above matching idle, under its stated analogue-plus-pre-route-ASIC boundary. The [separate 48 us scan](../results/spice/sky130_8x16/readout_1v8_20261201/README.md) supports 82.77% lower amplifier rail energy for the retuned 1.8 V read-only variant, with all 128 decisions passing and 3.09% earlier worst all-column readiness. Rail-only scan energies exclude driver output work and digital ASIC power. Neither result measures complete acoustic-inference energy, mismatch/noise yield or event-triggered wake-up. Non-volatile weights can support future normally-off operation between independent episodes, with wake detection and volatile-state reset/retention required.
