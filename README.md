# BearingInMemory

**Reproducing event-driven acoustic inference with a ReRAM crossbar**

This repository supplies the VHDL, electrical models, numerical methods, raw
results and plotting sources for a ten-neurone acoustic inference system with
an 8 × 16 ReRAM crossbar. The reported implementation uses **50 MHz**, six-bit
membranes, eight-bit LFSRs, a 256-entry event queue and continuously powered
**1.8 V comparators at m=1** with 50 fF compensation. Routing operates at 3.3 V;
the common read bias stays at 0.5 V between reads.

Start with the [reproduction guide](verification/README.md),
[result-to-command map](docs/CLAIMS_AND_EVIDENCE.md) and
[repository map](docs/REPOSITORY_GUIDE.md).

## Quick start

Run commands from the repository root. Python 3 checks the file hashes and links:

```sh
python3 tools/check_repository.py
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r verification/cosim/requirements-logical.txt
python3 verification/cosim/check_model_structure.py
python3 hardware/analog/sky130_8x16/check_netlist.py
python3 verification/spice/readout_50mhz/check_saved.py
```

GHDL is required for the [RTL checks](verification/README.md).
MATLAB/Simscape and HDL Verifier are required for
[dynamic electrical integration](verification/cosim/README.md).
The [native SPICE/ASIC workflow](verification/spice/readout_50mhz/README.md)
uses IIC-OSIC-TOOLS and an external SKY130B PDK.
Write new outputs under ignored `build/`; keep the supplied result files intact.

## Acoustic response

![Broadband opponent response and trial variability.](results/inference/clock50_20261202/broadband/balance.png)

The [broadband dataset](results/inference/clock50_20261202/broadband/README.md)
contains eight conditions × 64 schedules × 181 angles, with raw OL/OR counts,
OR−OL responses and variability over 50–250 ms. The nonlinear response includes
saturation and reversals; a one-degree stimulus grid is not angular resolution.

![Frequency dependence of the central opponent-response slope.](results/inference/clock50_20261202/frequency/paper_figures/slope_vs_frequency.png)

The [frequency dataset](results/inference/clock50_20261202/frequency/README.md)
contains 67 centre frequencies × four conditions × 64 paired schedules × 181
angles. Central slopes and bootstrap intervals describe the response;
they are not angle-decoder accuracy scores. Raw counts and traffic are supplied.
These acoustic sweeps use a fixed-weight logical model. Dynamic Simscape
integration and native transistor-level SPICE are separate validation layers.

Replot from the portable figure bundles without rerunning the sweeps:

```sh
mkdir -p build
cp -r results/inference/clock50_20261202/frequency/paper_figures build/figure10
python3 build/figure10/plot.py
```

The [numerical selection package](studies/diana/original_optimisation/README.md)
contains the optimisation task excerpts, algorithms, objectives, initial maps,
seeds and reference selections. No language-model service is needed to run it.

## Readout energy

The [200 µs native-feedback pilot](results/spice/sky130_8x16/readout_m1_20261214/README.md)
completes 16 reads and 256 decisions. Combined analogue and placed-cell ASIC
power is **7.235 mW active** and **5.855 mW biased idle**; digital active power
is **5.397 mW**. Mean combined energy is **30.45 nJ per 4 µs active row** and
**51.92 nJ per 6.04 µs complete service slot**, with a **17.21 nJ** increment
above matching idle. The full pilot consumes **1.447 µJ**.

Analogue integration includes both rails and all 34 ideal driver output ports.
ASIC window energy is allocated from mean Liberty/VCD power. Physical drivers,
level shifters, regulators, pads, clock-tree synthesis and routed extraction are
excluded. These figures describe the synthetic pilot, not energy per acoustic
localisation or tapeout signoff.

The separate [48 µs nominal m=1 scan](results/spice/sky130_8x16/readout_m1_20261214/README.md)
consumes 16.05 nJ in the amplifier bank and 148.90 nJ across the analogue rails,
with all 128 decisions correct and latest readiness of 595.93 ns. Its rail-only
boundary differs from the operational pilot. The [sizing workflow](verification/spice/readout_sizing/README.md)
reproduces this scan and the isolated/receiver-load checks.

Non-volatile connectivity requires no retention supply. It can support
power-off intervals between independent sensing episodes when standby savings
exceed wake and reinitialisation costs. Power-gated operation and wake energy
are not measured here.

## Current wired schematics and layout review

[Readable schematic sheets](reports/schematics_m1_20261214/README.md) include
the comparator, full analogue hierarchy, crossbar, column readout, 1T1R cell
and routing multiplexer. The editable xschem .sch/.sym files and SPICE sources
are in [the circuit directory](hardware/analog/sky130_8x16/README.md).
All eight MOS devices in each of sixteen comparators use unit multiplicity.

[Exploratory KLayout generators](hardware/analog/sky130_8x16/layout_review/README.md)
rebuild the compact m=1 comparator, array, bank and assembly views. Scoped
comparator/array DRC and LVS are distinct from a routed whole-system layout.
Episode-level autonomous silence control remains future work before system
routing; no power-gated or final-die-area result is claimed.
