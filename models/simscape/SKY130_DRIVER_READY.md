# SKY130 digital driver-ready array

The active switch-selector version is
[`SKY130_1S1R_DriverReady.slx`](SKY130_1S1R_DriverReady.slx), described in
[`SKY130_SWITCH_READOUT.md`](SKY130_SWITCH_READOUT.md). It contains the selected
localisation matrix in its actual ReRAM initial states. The transistor version
below is retained, with its filtered failure snapshot under
`saved_states/2026-10-29_transistor_filtered/`.

`SKY130_1T1R_DriverReady.slx` adapts
`CBRAM_Crossbar_Digital_DriverReady.slx` to the current EDF 8 x 16 SKY130
array. The source models are unchanged. Its read-out is the reference's
load-resistor/comparator circuit, with 16 parallel channels.

| Input | Type / width | Function |
| --- | --- | --- |
| `WL` | double scalar, volts | Common word-line bias, routed to selected row top electrodes; also supplies the reference divider |
| `SL` | boolean[8] | Enables each row's word-line switch and drives its selector gates to 3.3 V; low gives 0 V |
| `BL` | boolean[16] | Connects each enabled downstream bit line to its sense load; disabled lines connect to the shared floating park node |

| Output | Type / width | Meaning |
| --- | --- | --- |
| `SenseVoltage` | double[16], volts | Raw comparator output voltages, left column first |
| `ReadBits` | boolean[16] | Comparator output above zero AND that column's BL enable |
| `Exc` | boolean[8] | Even-numbered physical columns: BL0, BL2, ..., BL14 |
| `Inh` | boolean[8] | Odd-numbered physical columns: BL1, BL3, ..., BL15 |

Rows: `aL, N1, N2, N3, N6, N5, N4, aR`. Destination pairs:
`OL, N1, N2, N3, N6, N5, N4, OR`.

For a single-row inference read, the external driver supplies the intended
read voltage on `WL`, selects one row in `SL`, enables the required columns
in `BL`, and samples `Exc`/`Inh` after settling. There is no internal sequencer,
clocked output register, or claim that the outputs are settled immediately.
The agreed read-bias ceiling is **0.5 V**. One common WL source drives both
the selected rows and the shared reference divider; every comparator uses
that divider's output. The divider automatically tracks the applied WL
voltage. A separate reference driver or a new reference setting for each read
is unnecessary. The voltage across a ReRAM cell is measured between its two
electrodes and includes the effect of the selector and sense-load drops.

The reference's 10 kohm column loads, shared 1 Mohm / 10 kohm divider,
park capacitor, SPDT switch parameters, and three-op-amp digital read-out
wiring are retained. The first eight channels preserve the source
noise seeds, including their repetition across channels; the extra eight use
those same sets plus 1,000,000. The SKY130 gate
high is 3.3 V, matching EDF's single-cell model. The separate SPDT control
sources retain the reference's +5/-1 V row routing and +3/-1 V column routing,
applied to the switches' negative control terminals with the positive
terminals grounded. These control-source voltages are not the selector-gate
voltages. All 33 external Simulink-PS drive converters use first-order
input filtering with a **1e-6 s time constant**, as specified by the user.
This includes the common WL voltage, eight gate drives, eight row-routing
controls and sixteen column-routing controls. It does not change the solver's
automatic filtering setting or the internal ReRAM resistance converter.
The divider resistances remain the CBRAM reference's values: its unloaded
reference voltage is `WL * 10k / (1M + 10k)` (approximately 4.95 mV at 0.5 V WL).

All 128 device initial states and parameters remain those of the saved array;
this builder does not program the localisation matrix. The finite-gain op-amp
models inherited from the reference omit bandwidth, slew rate and overload
recovery, so their outputs do not establish the final circuit's settling time.

Reproduce the model with `build_sky130_driver_ready` in MATLAB (the output
must not already exist). Only construction needs the sibling reference;
the saved model's only project subsystem-file dependency is EDF's
`NV_Memristor_SKY.slx`.

Verification:

- `python models/simscape/check_sky130_driver_ready.py` compares the embedded
  array's complete wiring and parameters with the source, checks every
  peripheral channel against the digital reference, and checks E/I ordering.
- `check_sky130_driver_readout` in MATLAB builds a one-cell circuit using
  the **actual referenced `NV_Memristor_SKY` model**, actual selector, and
  copied peripherals. It reads initialized filament states of 4.9 nm and
  3.3 nm, at 300 K initial/ambient temperature, over 6 us with the command
  stepping to 0.5 V WL at 0.1 us through the 1 us input filter. It records
  cell voltage/current, the common reference voltage, filament state and
  temperature, comparator output and bit, plus row/column disable cases.
  Device equations, the two inherited voltage-delay blocks, and the variable
  resistor's 10 kohm minimum remain unchanged. These are initialized-state
  reads, not programming-pulse tests.
- `check_sky130_driver_array_read` tests the complete saved 128-cell
  DriverReady circuit. In its test copy only, it initializes row 0 with
  alternating LRS/HRS states and leaves all other cells at their saved HRS
  initialization. It checks all sixteen read bits and the E/I mapping over
  6 us using the same common 0.5 V WL command and the 1 us input filters.

Generated harnesses and verification results are under
`build/sky130_driver_ready/`.

Earlier peripheral-only verification on 29 October 2026: the saved topology
and source-parameter comparison passed. Four static-bias resistor-substitution
checks passed at 0.2 V WL. Those checks did **not** validate ReRAM reads:

| Case | Comparator output | Exported bit |
| --- | --- | --- |
| Selected, 10 kohm stand-in | +2.495 V | 1 |
| Selected, 100 Mohm stand-in | -2.490 V | 0 |
| Column disabled | +2.495 V | 0 (masked) |
| Row disabled | -2.490 V | 0 |

The disabled column's load voltage fell below 20 uV. The disabled word line
followed the floating park node, rather than being forced to ground. Detailed
values are retained in `build/sky130_driver_ready/readout_slice_results.json`.
The former resistor-only MATLAB script is retained under that build directory
as `check_peripheral_resistor_only.m`; it is not the ReRAM validation entry point.

The earlier unfiltered 128-cell transistor model compiled in MATLAB R2025b
(134.2 seconds), with no warnings. All source-model hashes remained unchanged.
After applying first-order 1 us driver filtering, its stepped single-cell test
stalled during initialization at about 1.00054e-10 s and reached its 90 s wall
timeout. This did not validate the filtered transistor version. The complete
failure record and model are preserved in the snapshot above.
