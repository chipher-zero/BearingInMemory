Current baseline: 50 MHz / 20 ns; mean native-pilot power 7.981 mW active
and 6.689 mW biased idle, with 55.89 nJ per complete 6.04 us read slot.
Historical optimisation/reproduction records retain their original timing.

# Claims and evidence

Current evidence checkpoint: 2 December 2026 (50 MHz). Repository reorganisation preserves the
saved measurements and source model binaries. Original provenance names are
resolved by [the public provenance record](PUBLIC_SNAPSHOT.md).

| Candidate statement | Supporting source | Boundary to state |
| --- | --- | --- |
| The selected matrix initialises correctly | [Matrix](../models/simscape/sky130_localisation_matrix.json), [structure audit](../results/inference/structure_check.json), [128-bit scan](../results/inference/plant_check.json) | 38 LRS/90 HRS, 4.9/3.3 nm, 300 K; initialisation rather than programming pulses |
| Each source event drives a timed row operation and exactly one qualified delivery | [RTL](../hardware/rtl/diana_crossbar/README.md), [three complete traces](../results/inference/clock50_20261202/logical_rtl_short.json) | Tested synchronous sources, finite queue; physical CDC/bias interface remains external |
| The selected read schedule produces correct electrical decisions | [Five SPICE fixtures](../results/spice/sky130_8x16/readout_50mhz_20261202/README.md) | 1,280 decisions; selected corners/fixtures, behavioural ReRAM/drivers, short transients |
| Actual RTL operates with the dynamic electrical plant and feedback | [Closed-loop result](../results/inference/clock50_20261202/closed_loop_results.json) | 200 us synthetic input, 16 reads/256 bits; four rows visited, all eight covered by separate plant scan |
| The acoustic network produces a reproducible nonlinear angle response | [Raw curves](../results/inference/clock50_20261202/broadband/balance.png), [OL/OR](../results/inference/clock50_20261202/broadband/output_counts.png), [CSV](../results/inference/clock50_20261202/broadband/angular_summary.csv), [trial arrays](../results/inference/clock50_20261202/broadband/trial_counts.npz) | Fixed-weight logical plant; 64 waveforms × eight conditions × 181 angles; reused schedules |
| The evaluated logical workloads service accepted events without loss | [Full workload summary](../results/inference/clock50_20261202/broadband/results.json) | Peak pending 135/256; maximum wait 815.24 us; these are model/workload observations |
| The schematic can perform modelled write/read/erase operations | [Engineering report](../reports/SKY130_8x16_SPICE_Verification.pdf) | Separate operation testbench, pulse widths and model limitations |
| Operation power/energy was measured in simulation | [Report and boundaries](../hardware/analog/sky130_8x16/README.md) | Includes rail plus ideal driver output work; ASIC allocation includes the clocked digital logic; physical driver/DAC/regulator/CTS/routed losses are excluded; not end-product power |

The writing can describe an architectural/simulation proof of concept now.
Measured bearing accuracy, fine resolution, complete physical read interfaces,
ASIC total power, yield and tapeout readiness need additional evidence.

## Operational energy extension — 1 December 2026

The [adopted 1.8 V readout pilot](../results/spice/sky130_8x16/readout_50mhz_20261202/README.md) uses 01v8 comparators with 50 fF compensation and 3.3 V array routing. The 200 us native-feedback pilot completes 16 reads / 256 decisions, with all 10,000 clock states matching the VHDL reference. Mean 4 us activation energy is 11.42 nJ analogue / 33.01 nJ combined; the 6.04 us slot is 23.29 / 55.89 nJ, with 16.11 nJ combined increment above matching biased idle. Analogue integration includes both rails and all 34 ideal driver outputs; ASIC window energy is allocated from mean pre-route Liberty/VCD power. This bounded synthetic workload is separate from the Simscape pilot and complete logical acoustic trials. It excludes physical interfaces, clock-tree synthesis, real driver losses and routed extraction.

Non-volatile connectivity can enable a future normally-off inference subsystem
between independent episodes. Event detection, power sequencing, wake overhead
and volatile-state reset/retention have not been implemented or measured; the
current comparator supplies and held bias remain active during row breaks.

The adopted readout consumes 46.98 nJ amplifier / 179.83 nJ total analogue-rail energy in the 48 us eight-row scan; all 128 decisions pass and worst readiness is 647.89 ns. Rail-only values exclude ideal-driver output work and digital logic. Fresh five-fixture read checks and live feedback characterise the current circuit. Earlier 3.3 V results remain historical evidence.
