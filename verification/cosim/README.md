# VHDL / dynamic Simscape integration

The production VHDL controller, read sequencer and ten-neurone bank connect to
128 dynamic ReRAM cells in `models/simscape/SKY130_1S1R_InferenceReady.slx`.
The selected 38-LRS/90-HRS matrix initialises filaments to 4.9/3.3 nm at 300 K;
this is initialisation, not a write-pulse programming demonstration.

The plant retains selector switches, row muxes, 10 kohm sense loads and 1 µs
control filters. A 240 kohm / 10 kohm divider gives a nominal 20 mV reference
at 0.5 V bias. Bit-line-minus-reference sensing feeds a delayed Boolean
readout with a 1 µs allowance. This functional readout does not model comparator
gain, offset, noise or power; native SPICE characterises those separately.

The VHDL adapter contains no weight ROM. The live path is source events →
VHDL queue/sequencer → dynamic electrical plant → E/I → VHDL destination
neurones → feedback queue. Neurones consume on `column_valid` only; no
comparator-output latch is introduced.

## Tools and setup

Linux, MATLAB/Simulink R2025b, Simscape, Simscape Electrical, HDL Verifier,
Vivado, Python 3 and sha256sum are required. The tested tool pair is MATLAB
R2025b / Vivado 2025.1 with VHDL-2008 compilation. MathWorks lists Vivado 2024.1
for R2025b; consult its
[compatibility table](https://www.mathworks.com/help/releases/R2025b/hdlverifier/gs/supported-eda-tools.html)
for supported pairings. No PDK, FPGA board or sibling checkout is required.

Put Vivado on PATH or set `EDF_VIVADO_BIN`. From the repository root:

```sh
verification/cosim/run_cosim.sh preflight
verification/cosim/run_cosim.sh prepare-hdl
python3 verification/cosim/check_model_structure.py
verification/cosim/run_cosim.sh plant
verification/cosim/run_cosim.sh smoke
verification/cosim/run_cosim.sh open
```

`prepare-hdl` compiles a machine-specific HDL interface and generates a harness
under `build/verification/cosim/`. `prepare` also regenerates the derived plant;
use it only when that is intended. `plant`, `smoke` and `open` reuse the supplied
plant. The launcher sets process-local Java/XSI library paths. Regenerate
compiled XSI libraries on each machine; they contain installation paths.

## Timing, solver and assertions

The 50 MHz clock rises at 10 ns + k×20 ns. Reset lasts 100 ns. Each ear supplies
six synchronous 20 ns test strobes at 12.5 µs spacing, with a 5 µs inter-ear
offset; inputs stop at 80 µs. A row is selected for 4 µs, consumed at 3 µs,
and followed by a 2 µs programmed break. Minimum service spacing is 6.04 µs;
neuronal results appear three clocks (60 ns) after consumption. Read bias
stays at 0.5 V between reads and comparators are represented as continuously active.

HDL sampling and maximum ode23t step are both 10 ns, RelTol 1e-5, AbsTol 1e-8.
Zero-order holds define continuous-to-discrete boundaries. They do not add a
hardware latch or a pipeline cycle. The checker verifies actual consuming edges,
physical selection, every E/I bit, exactly one destination completion, feedback,
fault flags and final queue drain. Matrix data are used as the test oracle only.

The [plant scan](../../results/inference/plant_check.json) checks 128 decisions
and eight E/I mappings. The [200 µs feedback result](../../results/inference/clock50_20261202/closed_loop_results.json)
contains 16 reads, 256 decisions, peak pending three, OL/OR counts 2/2 and clean
drain without overflow/sense/read faults. The co-simulation visits rows 0, 7, 3
and 4; the plant scan covers all rows. These finite synthetic-event tests are
separate from a full acoustic electrical sweep.

A bounded run can be selected explicitly:

```sh
EDF_COSIM_STOP_US=200 EDF_COSIM_TIMEOUT_S=900 verification/cosim/run_cosim.sh smoke
```

A timeout is an incomplete run. Setup/compilation can occur outside the simulation
timeout. `benchmark` performs an 8 µs plant runtime probe with a 30-second limit.
`EDF_SIMSCAPE_MODE=accelerator` selects accelerator for independent plant tests;
actual XSI feedback uses normal mode. Source SLX files remain together so
referenced models resolve. Raw MAT outputs and caches stay under `build/`.

For full acoustic evaluation, use the [logical sweep commands](../README.md).
The next-event engine models 3020 ns dispatch-to-consumption plus 3020 ns
remaining service, a 20 ns input grid and 60 ns result latency. The
[RTL comparison](../../results/inference/clock50_20261202/logical_rtl_short.json)
checks dispatches, deliveries, spikes, membrane/LFSR states and queue drain
against actual VHDL. Fixed weights replace only the electrical plant in this
logical evaluation; they do not freeze neuronal or queue state.
