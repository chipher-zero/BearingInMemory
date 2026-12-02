# Closed-loop VHDL / Simscape crossbar integration

This workflow connects the **actual production VHDL** controller, read sequencer
and neurones to a **dynamic 128-cell Simscape ReRAM array**. It is separate from
the earlier one-way VHDL-control replay through transistor-level SPICE.

`SKY130_1S1R_DriverReady.slx` is the preserved source. The generated and committed
`../../models/simscape/SKY130_1S1R_InferenceReady.slx` is a separate read-only simulation plant:

- All 128 `NV_Memristor_SKY` referenced cells, their dynamic equations and the
  saved 38-LRS/90-HRS localisation matrix are retained.
- The existing electrical selector switches, row muxes, 10 kohm sense loads
  and 1 us external control filters remain. Unselected word lines are grounded
  to match the SPICE read topology; unused-column parking remains the original
  branch, since inference enables every column.
- The common reference divider is changed to 240 kohm / 10 kohm (20 mV at the
  0.5 V read command).
- The old instrumentation readout is replaced with BL-minus-reference sensing
  and a nominal delayed Boolean decision. Enable qualification precedes the
  delay, preventing an artificial instantaneous loop through the HDL block.
  A 1 us propagation allowance exceeds
  the 0.820 us latest whole-array raw decision in the tested held-bias SPICE
  cases. This is an explicit behavioural guard, **not a fitted SKY130 op-amp**.
  It does not reproduce analogue gain, offset, noise, mismatch or power.
- Read bias remains at 0.5 V between reads. Production RTL selects a row for
  4 us, consumes at 3 us, and leaves all rows off for 2 us. No per-read DAC
  writes or DAC settling intervals are introduced.

The plant is for functional integration and later acoustic evaluation. Physical
read margins, transient corners and energy remain separately characterized in
SPICE. Neither switch-model results nor a successful pilot establish tapeout
readiness or bearing accuracy.

## What runs where

```
Synthetic auditory events -> actual VHDL auditory neurones
                                      |
                         actual VHDL queue/read sequencer
                                      |
                           Simscape dynamic ReRAM array
                                      |
                        delayed live E/I decisions
                                      |
                           actual VHDL destination neurones
                                      |
                              feedback to the queue
```

The VHDL adapter (`../../hardware/rtl/diana_crossbar/cosim/diana_simscape_cosim.vhd`)
contains no weight ROM. It only repacks ports of `diana_crossbar_inference`.
A 50 MHz clock is explicit in Simulink: rising edges at 10 ns + k*20 ns.
Reset is high for 100 ns. Raw left/right auditory test events are one clock
wide, 12.5 us apart, offset by 5 us, and stop at 80 us. These are integration
stimuli; this harness does not implement the microphone waveform encoder.

HDL Verifier evaluates the clock/data interface every 10 ns. Zero-order holds
mark the continuous-plant to discrete-HDL boundary; they do not add a cycle of
pipeline latency or a hardware comparator-output latch. Neurones still consume
only on the production controller's `column_valid` clock enable.

HDL ports carry unsigned logic/fixed-point values; scalar clock/reset inputs
are Boolean. Numeric conversion is explicit on the analogue command and mask
decoder branches. HDL Verifier does not receive analogue voltages.

The runner checks each actual consuming edge against the programmed matrix,
row/column selection, exactly one destination integration 60 ns later, internal
feedback spikes, queue faults and final drain of the finite input packet.
The check uses the matrix only as a test oracle; the live path always uses
Simscape E/I outputs.

## Another computer: requirements and commands

The provided launcher targets Linux. Install/licence MATLAB, Simulink, Simscape,
Simscape Electrical and HDL Verifier. A supported Vivado simulator installation,
Python 3 and `sha256sum` are needed. GHDL is optional for the independent RTL
tests. No SKY130 PDK, Docker image, sibling repository or FPGA board is required
for this co-simulation.

The current checkout was prepared using MATLAB R2025b and Vivado 2025.1. Vivado
compilation requires VHDL-2008; `compile_vivado_query.tcl` sets it explicitly.
Consult the [MathWorks simulator compatibility list](https://www.mathworks.com/help/releases/R2025b/hdlverifier/gs/supported-eda-tools.html)
for a supported tool pairing on the destination machine. The documented R2025b
tested Vivado version is 2024.1. The local R2025b/2025.1 combination passed the
bounded closed-loop pilot below; that does not qualify every tool feature.

From the repository root, with Vivado on PATH (or `EDF_VIVADO_BIN` set):

```bash
verification/cosim/run_cosim.sh preflight
verification/cosim/run_cosim.sh prepare-hdl
python3 verification/cosim/check_model_structure.py
verification/cosim/run_cosim.sh benchmark
verification/cosim/run_cosim.sh plant
verification/cosim/run_cosim.sh smoke
verification/cosim/run_cosim.sh open
```

`prepare-hdl` reuses the committed read-only plant and regenerates the HDL
interface/harness. `prepare` additionally regenerates the read-only plant and machine-specific HDL Verifier
block/shared library, then builds a wired, inspectable Simulink harness. Close
those generated models before rebuilding; the source SLX is never overwritten.
The launcher selects MATLAB's bundled JRE when no `MATLAB_JAVA` is specified,
working around broken default Java discovery observed on this computer. It
changes no global configuration. It also places the selected Vivado kernel
library directory in the process loader path before MATLAB starts; the XSI
design library requires it.

Routine `plant`, `benchmark` and `smoke` checks read the committed SLX files;
they do not rebuild or save over them. Only the explicit `prepare` action
regenerates the derived plant. `prepare-hdl` prepares the simulator and GUI
harness while preserving the saved model bytes and their evidence hashes.

`benchmark` limits a short 8 us plant run to 30 wall seconds and reports partial
progress and initialization/execution times. `plant` checks all 128 read bits
and E/I mapping in an eight-row scan, with a 300-second simulation limit.
`smoke` defaults to 200 us of closed-loop time and a 900-second simulation limit:

```bash
EDF_COSIM_STOP_US=200 EDF_COSIM_TIMEOUT_S=900 verification/cosim/run_cosim.sh smoke
```

A timeout or unfinished horizon is a failed/incomplete run, never a successful
co-simulation result. Partial simulation output and the explicit failure report
are saved for diagnosis. Compilation/setup wall time can lie outside the
simulation timeout; allow for that on a cold build.

`EDF_SIMSCAPE_MODE=accelerator` selects Simulink accelerator mode for the
independent plant benchmark/scan. A cold build has substantial compilation
cost. The actual Vivado XSI co-simulation runs in normal mode: its S-function
cannot be compiled by the accelerator workflow tested here.

Generated models, compiled simulator libraries, MATLAB caches, full waveform
logs and local reports live under ignored `build/verification/cosim/`. Regenerate
them on the destination computer; do not copy absolute-path XSI libraries.
Portable source models and scripts belong in Git. Compact verified result
summaries may be saved alongside this README, labelled with their actual scope.

## Inspecting and reproducing

- `build_sky130_inference_ready.m`: native plant edits from the preserved source.
- `clean_slx_wire_drawings.py`: removes only orphan drawing lines containing
  fewer than two port endpoints, after native block replacement. Connected
  nets and devices are preserved; only the generated model can be edited.
- `check_model_structure.py`: independently verifies retained cell parameters,
  selector topology, filtering, read-reference and row-off wiring.
- `prepare_sky130_hdl_cosim.m` / `compile_vivado_query.tcl`: actual VHDL build.
- `build_sky130_cosim_harness.m`: GUI-visible closed-loop wiring.
- `check_sky130_inference_ready.m`: plant-only qualification and runtime probe.
- `run_sky130_closed_loop.m`: bounded actual RTL/plant execution and checks.

## Adopted electrical integration checkpoint - 2 December 2026

The source audit confirms the Python-selected weights in all 128 cells:
38 LRS at 4.9 nm, 90 HRS at 3.3 nm, initially 300 K. These are saved initial
conditions, not weights programmed by write pulses in this harness.

The final plant-only scan passes all 128 bits and eight E/I mappings over
52.16 us, taking 259.30 wall seconds in accelerator mode including its cold
build. The **actual VHDL/dynamic Simscape closed loop passes** 200 us in
484.81 wall seconds in normal mode: 16 reads complete, all 256 delivered bits
match, internal feedback produces further reads, and OL/OR each emit two
spikes. Peak queue occupancy is three, and the packet drains with zero pending
events, idle status, and no overflow/sense/read faults.

The co-simulation visits rows 0, 7, 3 and 4; the separate plant scan covers
all eight rows. Every delivery has exactly one destination completion 60 ns
later. This is a finite synthetic-event integration test, not the full acoustic
electrical sweep. The accepted run retains the solver warning that ode23t
does not support the inherited shape-preservation option; there are no
algebraic-loop or numeric-wrap warnings in the final run.

The [accepted summaries, logs and hashes](../../results/inference) are portable. Full MAT
waveforms and the machine-specific compiled XSI library remain in build/.
No frozen-state electrical variant was needed to pass this pilot.

## Timed logical fallback and nonlinear acoustic response

When electrical co-simulation is too expensive for an acoustic sweep, use:

```bash
python3 -m pip install -r verification/cosim/requirements-logical.txt
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 hardware/rtl/diana_crossbar/tb/check_logical_inference.py
MPLCONFIGDIR=/tmp/edf-matplotlib OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 verification/cosim/check_bearing_logical.py
MPLCONFIGDIR=/tmp/edf-matplotlib OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 verification/cosim/check_bearing_logical.py --full --output build/verification/logical_bearing_full
```

This fallback needs Python's listed scientific packages and GHDL for the
actual-RTL trace checks; it requires no MATLAB, Vivado, PDK or FPGA board.

The first command runs actual production RTL with a delayed **test-only**
fixed-weight matrix fixture. It checks every dispatch, consumption and spike
against the Python next-event engine, plus all logged membrane/LFSR states,
feedback capture, electrical-command timing and queue drain. Three 6 ms
acoustic traces pass: 190, 259 and 304 reads, with peak pending counts 29, 27
and 33. This is logical inference, not an electrical co-simulation.

The Python engine models **3020 ns from controller dispatch to consumption**:
one 20 ns request-acceptance clock plus 3000 ns after physical row selection.
Another 3020 ns covers the remaining hold, all-off break and next dispatch,
giving 6040 ns between queued dispatches. This profile reproduces the three
actual RTL traces exactly; the old 6000/50 ns profile is preserved separately.
The acoustic stimuli start well after the one-time bias startup.

The second command is a coarse pilot. `--full` retains all 32 clean-reference
waveforms per condition and 64 test waveforms per each of eight conditions,
with all 181 integer test angles from -90 to +90 degrees. Counts use the
50–250 ms window. Weights and neurone parameters remain unchanged; external
events and leakage phases are quantized to the 20 ns clock grid.

The saved outputs show OL/OR spike counts and **R-L versus angle**, with trial
SD bands, curve reversals and hemisphere signs. No straight-line angle decoder
or fitted angle-error metric is reported. A nonlinear response, noise and
curve reversals must remain visible; this is not evidence of one-degree
resolution. The reused schedules are a reproduction under changed timing,
not an independent new acoustic dataset.

The fresh 50 MHz full broadband run reused the retained schedules.
Across the clean-reference and test workloads, it serviced 2,952,036,250 reads;
maximum pending count was 135/256 and maximum wait was 815.24 us. All eight
condition mean curves have the expected hemisphere sign at the tested nonzero
angles; individual-trial ambiguity and nonmonotonic regions remain visible.
See [raw response plots and summaries](../../results/inference/clock50_20261202/broadband) and
[the three actual RTL trace checks](../../results/inference/clock50_20261202/logical_rtl_short.json).

Fixed binary weights replace only the electrical plant in this explicitly
labelled logical test. Neurone states, leakage, queues, arbitration and feedback
remain dynamic. Neither the original dynamic SLX nor the physical SPICE
ReRAM states are frozen. Short SPICE replays separately qualify real circuit
decisions at the scheduled consuming edge; their limits still apply.

## Current logging and solver settings

The 50 MHz harness uses 10 ns HDL sampling and a 10 ns maximum ode23t step
(RelTol 1e-5, AbsTol 1e-8). It logs Structure With Time and normalises into
Timeseries for audit, preserving raw MAT output before postprocessing.
`run_cosim.sh validate` recompiles the HDL, rebuilds only the disposable harness
and runs the finite pilot. Source and accepted plant SLX bytes are unchanged.
