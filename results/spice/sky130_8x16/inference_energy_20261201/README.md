> Historical characterization retained unchanged. The adopted circuit and current
> operational energy are documented in [readout_baseline_20261201](../readout_baseline_20261201/README.md).

# Operational inference-read energy — 1 December 2026

Compact evidence promoted from `build/energy_asic_20261201/` for the authorised
paper addition. Earlier operation-characterisation measurements remain unchanged.
`promotion_manifest.json` maps retained files to their original paths and SHA-256
hashes; `final_manifest.json` also identifies the IIC-OSIC image, six tool versions,
PDK dependencies and large traces retained under ignored build/.

The 200 us synthetic pilot produces 16 row reads / 256 decisions. Native ngspice
evaluates the original transistor-level SKY130B readout at 3.3 V, TT/300 K with
behavioural ReRAM and drivers. Live standard-cell logic exchanges row controls
and actual electrical sense decisions with ngspice. After the controller timing
repair, recorded sense inputs were replayed through the revised placed ASIC
netlist. Original/revised VHDL traces are byte-identical; all 305 diagnostic
samples agree with the live run and revised replay. This is separate from the
earlier VHDL/Simscape pilot and from full logical acoustic sweeps.

Revised ASIC power uses SKY130B HD 1.8 V TT/25 C Liberty cells, a 100 MHz ideal
clock, estimated placed-wire capacitance and complete VCD annotation of 26,486
pins. The full 256 x 8 FIFO maps to flip-flops. Final setup/hold slack is
+1.0592/+0.1244 ns with 0.2 ns setup uncertainty and zero external I/O delay
budgets; final slew/capacitance checks pass. This is a pre-route block estimate.

| Quantity | Analogue | ASIC allocation | Combined |
| --- | ---: | ---: | ---: |
| Mean 4 us active row | 30.20 nJ | 43.22 nJ | 73.42 nJ |
| Mean 6.02 us slot, including break/handshake | 51.92 nJ | 65.04 nJ | 116.96 nJ |
| Mean slot increment above matching idle | 10.02 nJ | 0.061 nJ | 10.08 nJ |
| Whole active 200 us pilot | 1.569 uJ | 2.161 uJ | 3.729 uJ |
| Whole idle 200 us reference | 1.408 uJ | 2.159 uJ | 3.567 uJ |

`results.json` and `row_energy.csv` are the numerical sources. Analogue energy
integrates the supply rail and all 34 ideal driver output ports in each window.
Digital window energy is the full-pilot Liberty/VCD mean power times window
duration, not an instantaneous transistor-level supply-current integral.
The active total mean is 18.647 mW; matching biased idle is 17.836 mW. The
comparators consume 1.270 uJ during the pilot, already included in rail energy.

All 768 consume-time +/-5 ns electrical voltage checks pass; minimum sampled
BL-reference margin is 18.09 mV. A 10 ns native-SPICE control replay changes
analogue energy by -0.00324% relative to the live 20 ns run over 20–130 us.
Controller, timed read and three acoustic RTL/Python regressions pass.

The baseline keeps the 0.5 V bias, columns, comparator supplies and digital
clock active with rows off. It is not power-down leakage. Physical level
shifters, real DAC/driver losses, clock-tree synthesis, pads, regulators,
delay-dependent digital glitches and routed extraction are excluded. The
live bridge logs had scheduler/rollback and VCD dump diagnostics; independent
VHDL comparisons and voltage-aperture checks are the acceptance evidence.
The isolated bridge shim snapshots and manifests preserve that implementation.

The source helpers here are archival snapshots: they record original build/
paths and should be restored to those paths for full reruns through
`hardware/analog/sky130_8x16/run_eda.sh`. The final and initial manifests distinguish
the pre-repair live logic from the revised placed logic used for ASIC power.
No result here measures event-triggered power gating, wake energy, retention
duration, complete acoustic inference energy or fabricated-chip performance.
