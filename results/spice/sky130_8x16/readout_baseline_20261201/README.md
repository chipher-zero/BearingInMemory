Historical execution record. The adopted 50 MHz data and runner are under
`results/inference/clock50_20261202/`,
`results/spice/sky130_8x16/readout_50mhz_20261202/` and
`verification/spice/readout_50mhz/`. Numerical historical evidence is unchanged.

# Adopted 1.8 V / 50 fF readout baseline — 1 December 2026

The production comparator uses SKY130B nfet_01v8/pfet_01v8, retained long-channel
geometries/multiplicities, 220 kohm bias resistance and 50 fF compensation.
VREAD supplies 1.8 V; selectors/routing use 3.3 V VDD. The 0.5 V read bias
is held between reads. All sixteen comparators stay powered; no output latch
or power-gating circuit is present.

## Current operational energy

The native ngspice/Verilator pilot uses the timing-corrected placed logic
directly: 200 us, six 10 ns strobes per ear spaced 12.5 us, left/right starts
10/15 us, reset 100 ns, 100 MHz clock. It completes 16 reads / 256 decisions;
all 305 recorded samples match the production VHDL reference. Independent
full-pin replay annotates 26,486/26,486 ASIC pins with no missing activity.

| Window | Analogue | ASIC allocation | Combined |
| --- | ---: | ---: | ---: |
| Mean 4 us active row | 11.42 nJ | 43.22 nJ | 54.64 nJ |
| Mean complete 6.02 us slot | 23.26 nJ | 65.04 nJ | 88.30 nJ |
| Mean slot increment above matching idle | 16.07 nJ | 0.061 nJ | 16.13 nJ |
| Active 200 us pilot | 516.80 nJ | 2160.80 nJ | 2677.60 nJ |
| Idle 200 us reference | 259.66 nJ | 2158.78 nJ | 2418.45 nJ |

Active/idle combined mean power is 13.388/12.092 mW.
The amplifier-bank contribution is 218.39 nJ during the pilot,
already included in analogue energy. Analogue energy integrates both rails
and all 34 ideal driver output ports at exact window boundaries. ASIC window
energy is mean workload power times duration, not a row-by-row transistor
supply-current integral. HD Liberty uses TT/25 C/1.8 V and placement-estimated
wire capacitance; native analogue uses TT/300 K. The full 256 x 8 FIFO maps
to flip-flops, with no SRAM macro or clock gating.

All 768 consume-aperture voltage checks pass; minimum sampled input margin
is 18.088 mV. A separate
10 ns native control replay changes analogue energy by
-0.00705% relative to the live 20 ns run
on the common 20–130 us interval. Setup/hold slack is +1.0592/+0.1244 ns
at 100 MHz with 0.2 ns uncertainty and zero external I/O delay, using the
unchanged accepted placed checkpoint. Slew/capacitance checks pass.

## Read fixtures and figure

Fresh native 1.8 V readouts pass all **1,280 decisions** over localisation TT,
reconstructed programmed-state TT and SS/-40 C, and checkerboard TT and
FF/125 C fixtures. Worst all-column readiness is
**0.783003 us**, before the 3 us consumption edge.
Minimum sampled input margin is 17.957 mV.
[The standalone figure](read_fixtures/README.md) retains complete selected
voltage channels, source hashes and numerical checks.

The nominal eight-row 48 us characterization also gives 46.98 nJ amplifier
energy, 179.83 nJ total analogue-rail energy and 647.89 ns worst readiness;
those scan energies exclude driver work and ASIC power. Its exact source is
the adopted circuit in the retained device-selection experiment. The promoted
native comparator matches that characterized transistor netlist and capacitor.

## Provenance and reproduction

[Commands and saved-data checker](../../../../verification/spice/readout_baseline/README.md).
`source_manifest.json` identifies current source and uncompressed placed
checkpoints. `promotion_manifest.json` hashes every retained file.
`waveform_provenance.json` identifies full original CSV/VCD paths and hashes;
selected original doubles and every timestamp are retained in compressed NPZ.
`final_manifest.json` identifies six IIC-OSIC tool versions and external PDK
inputs. Native-source/deck/bridge snapshots and power logs preserve the run.
No foundry transistor-model files are distributed. Full raw files remain
under ignored build/. The live bridge logs include scheduler/rollback
warnings; independent VHDL comparisons, full-pin replay and voltage checks
are the acceptance evidence.

This is a schematic/pre-route simulation estimate, excluding a synthesized
clock tree, physical voltage interfaces, real DAC/driver losses, regulator/pad
losses, delay-dependent digital glitches and routed extraction. It is not
complete acoustic-localisation energy or tapeout signoff. Programming-voltage
isolation and mismatch/noise yield remain separate work. The matching idle
keeps bias, column routes, comparators and clock on; it is not power-down
leakage. Non-volatile weights can support future normally-off episodes when
standby savings exceed wake/reinitialisation costs, but no wake or mission-life
measurement is claimed. Historical 3.3 V measurements remain unchanged.
