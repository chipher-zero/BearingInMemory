# BearingInMemory

**Event-driven acoustic localisation with a ReRAM crossbar**

BearingInMemory is a simulation proof of concept for acoustic bearing inference
using ten digital spiking neurones and an 8 × 16 resistive-memory array. Encoded
left- and right-ear signals drive a recurrent network; the relative spike counts
of its two output neurones, OL and OR, form a nonlinear directional response.

The crossbar stores connectivity. Each source spike requests a row read,
delivering eight excitatory/inhibitory pairs in parallel to the destination
neurones. Connections remain fixed during inference, while neuronal states,
stochastic leakage and queued feedback evolve over time.

This repository contains the RTL, electrical models, verification tools, raw
simulation data and plotting sources supporting the work. It can be inspected
without access to the private manuscript or research workspace.

[Results and evidence](docs/CLAIMS_AND_EVIDENCE.md) ·
[Verification guide](verification/README.md) ·
[Operation contract](docs/CROSSBAR_OPERATION_CONTRACT.md) ·
[Snapshot provenance](docs/PUBLIC_SNAPSHOT.md)

## Acoustic response

![Mean output-count difference and trial variability across clean, noisy and echo conditions.](results/inference/logical_bearing_full/balance.png)

The broadband evaluation covers eight acoustic conditions, 64 waveform/leakage
schedules per condition and 181 source angles from −90° to +90°. Counts are
measured over 50–250 ms. The raw OL and OR counts, their paired difference and
trial variability are retained in the [acoustic dataset](results/inference/logical_bearing_full/).
The response depends on the source spectrum and exhibits saturation and
reversals; the one-degree stimulus grid is not a demonstrated angular resolution.

![Frequency dependence of the central directional-response slope under clean and noisy conditions.](results/inference/logical_frequency_gaussian/paper_figures/slope_vs_frequency.png)

The [30 November frequency sweep](results/inference/logical_frequency_gaussian/README.md)
underlies Figure 10 of the manuscript. It varies the centre frequency of a
Gaussian-band target from 220 to 880 Hz in 10 Hz steps, with fixed spectral
width and paired background waveforms. The plot shows the slope of the mean
OR−OL response over ±40°, with pointwise 95% bootstrap confidence intervals.
Full responses, including outer-angle sign reversals, are included: the central
slope is a descriptive measure, not an angle decoder or accuracy score.

## What has been verified

The logical, switch-level and transistor-level evaluations answer different
questions. The full acoustic sweeps use a fixed-weight logical model; they are
not full acoustic electrical co-simulations.

| Evaluation | Retained result | Scope |
| --- | --- | --- |
| [RTL/Python agreement](results/inference/logical_inference.json) | Three acoustic traces with 191, 259 and 305 row reads | State updates, scheduling and feedback agree under identical inputs |
| [Dynamic plant readback](results/inference/plant_check.json) | 128/128 cell decisions and all eight E/I mappings | Simscape switch/ReRAM plant |
| [VHDL/Simscape feedback pilot](results/inference/closed_loop_results.json) | 16 reads, 256 correct decisions and an empty queue at completion | 200 µs synthetic-input electrical integration |
| [Native SPICE read fixtures](results/spice/sky130_8x16/README.md) | 1,280/1,280 decisions across five fixtures | Transistor-level peripherals with behavioural ReRAM and ideal drivers |
| [Broadband acoustic sweep](results/inference/logical_bearing_full/) | 64 schedules × 8 conditions × 181 angles | Nonlinear output responses, variability and event accounting |
| [Gaussian-band frequency sweep](results/inference/logical_frequency_gaussian/README.md) | 67 frequencies × 4 conditions × 64 schedules × 181 angles | 94,147,956,199 serviced reads; peak queue occupancy 164/256 |
| [Configuration reproduction](studies/diana/original_optimisation/README.md) | Original two-stage selections recovered; current-timing replay reproduces all retained integer spike counts | Numerical reproducibility of the selected connectivity and parameters |

These results establish model and schematic functionality. Measured-audio
validation, physical driver and voltage-domain interfaces, complete inference
energy, layout/signoff and a fabricated system remain outside the demonstrated
scope. Saved operation energies retain their original measurement windows and
must not be treated as total acoustic-inference energy.

## Current readout and operational energy

The production baseline uses **1.8 V SKY130 01v8 comparators with 50 fF compensation**,
with the original long-channel dimensions and 220 kohm bias resistor. VREAD is
an explicit 1.8 V rail; array selectors and routing retain 3.3 V VDD. The bias
stays at 0.5 V between reads, all comparators remain powered, and decisions stay live.

The [current native-feedback pilot](results/spice/sky130_8x16/readout_baseline_20261201/README.md)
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

[Reproduction commands](verification/spice/readout_baseline/README.md) include
native feedback, corner fixtures and the full-pin ASIC activity replay.

Non-volatile connectivity retains the programmed pattern without a retention
supply. It can enable event-triggered power gating between independent sensing
episodes and extend mission lifetime when standby savings exceed wake and
reinitialisation costs. Event detection and volatile-state reset/retention are
required; power-gated operation and its wake energy are not measured here.

## Quick start

Run commands from the repository root. Start with the integrity check, which
requires only Python 3 and verifies the exported files and local documentation
links:

```bash
python3 tools/check_repository.py
```

Install the logical-simulation and plotting dependencies, preferably in a
virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r verification/cosim/requirements-logical.txt
```

### Replot Figure 10 without rerunning the simulation

Copy the portable figure bundle into `build/` so the saved exports remain intact:

```bash
mkdir -p build
cp -r results/inference/logical_frequency_gaussian/paper_figures build/figure10
python3 build/figure10/plot.py
```

The script produces PDF, SVG and PNG exports from the supplied summary data.
For raw-data reanalysis, see the [frequency-sweep instructions](results/inference/logical_frequency_gaussian/README.md).
All 67 original checkpoints, packed count/traffic arrays, stimulus metadata and
execution-source snapshots are supplied.

### Check the models and RTL

The first two commands use Python only. The RTL comparison additionally
requires GHDL and the Python dependencies installed above.

```bash
python3 verification/cosim/check_model_structure.py
python3 hardware/analog/sky130_8x16/check_netlist.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 hardware/rtl/diana_crossbar/tb/check_logical_inference.py
```

### Run a small frequency-sweep check

This runs one frequency, one retained trial, four noise conditions and 19 angles.
Use a new output directory for each run; the runner refuses to overwrite one.

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 verification/cosim/check_frequency_gaussian.py \
  --output build/frequency_smoke --frequencies 220 --trials 1 --angle-step 10 --workers 1
```

The [verification guide](verification/README.md) provides the full acoustic
sweeps and additional RTL tests. The [optimisation package](studies/diana/original_optimisation/README.md)
provides the original searches, seeds, initial maps and verified reproduction
records. Larger runs should use a worker count appropriate to the host machine.

MATLAB/Simulink, Simscape, HDL Verifier and AMD Vivado are required for the
[dynamic electrical co-simulation](verification/cosim/README.md). Native circuit
simulation requires the external tools and SKY130 PDK described in the
[analogue implementation guide](hardware/analog/sky130_8x16/README.md). These
proprietary tools and external models are not needed to inspect saved results,
replot Figure 10 or run the logical simulation.

## Implementation at a glance

- **Connectivity:** 64 signed connections represented by 128 binary ReRAM cells;
  the selected map has 38 active connections. E/I pairs encode excitation,
  inhibition or disconnection.
- **Neurones:** signed six-bit membranes, eight-bit LFSRs, firing thresholds
  3/7/2 for auditory/internal/output roles, synaptic gain 2 and independently
  scheduled stochastic leakage every 312 µs.
- **Read service:** a shared 0.5 V bias remains applied between reads. Each row
  is active for 4 µs, with one neuronal update at 3 µs, followed by a 2 µs
  all-rows-off break. Handshake overhead gives a minimum 6.02 µs dispatch interval.
- **Electrical implementation:** SKY130 5 V-family NMOS selectors/routing at 3.3 V,
  and continuously powered 1.8 V 01v8 comparator amplifiers with 50 fF compensation. Comparator decisions remain live; no hardware output latch is used.
- **RTL boundary:** the crossbar remains external to the production RTL.
  The Simscape plant uses electrical switches and behavioural delayed readout;
  native SPICE evaluates transistor-level peripheral behaviour separately.

## Repository layout

| Directory | Contents |
| --- | --- |
| [hardware/](hardware/README.md) | Synthesizable VHDL, testbenches and xschem/SPICE sources |
| [models/](models/README.md) | Simscape SLX models, selected matrix and model audit tools |
| [verification/](verification/README.md) | Logical runners, RTL comparisons and electrical co-simulation |
| [results/](results/README.md) | Retained evidence, raw counts, metadata and figures |
| [studies/](studies/README.md) | Parameter-selection studies and original optimisation reproduction |
| [reports/](reports/README.md) | Engineering reports, circuit verification and operation energy |
| [applications/](applications/acoustic_localisation/README.md) | Acoustic encoding, geometry and mapping |
| [docs/](docs/REPOSITORY_GUIDE.md) | Architecture contracts, evidence index and provenance |
| `tools/` | Repository integrity checks |
| `build/`, `tmp/` | Local generated output and caches; excluded from the release |

## Provenance and reuse

This is a standalone source and evidence snapshot of the EDF research workspace,
updated on 1 December 2026. File checksums and transfer history are recorded in
[the snapshot record](docs/PUBLIC_SNAPSHOT.md). Historical execution paths in
saved manifests identify the original runs; they are not required checkout paths.
Two historical model-construction scripts retain external reference dependencies,
as documented in the [model guide](models/simscape/README.md).

Private manuscripts, reference libraries, personal notes and unrelated historical
work are excluded.

## Licence

Unless otherwise specified, original project material is available under the
[MIT License](LICENSE), permitting commercial use, modification, redistribution
and inclusion in proprietary products. Retain the copyright and permission
notice when distributing copies or substantial portions of the MIT-licensed
material. Derivative work does not have to be open source.

Existing component-specific licences and notices continue to apply. In
particular, the [analogue implementation](hardware/analog/sky130_8x16/LICENSE)
retains its Apache-2.0 licence. The root MIT licence does not replace third-party
terms or grant rights to separately distributed tools or PDKs.
