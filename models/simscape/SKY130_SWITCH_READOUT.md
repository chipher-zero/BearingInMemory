# SKY130 switch-selector localisation array

`SKY130_1S1R_DriverReady.slx` contains the actual `NV_Memristor_SKY` cells,
initialized with the selected localisation matrix from the miniaturised Python
experiment. Only the 128 selector MOSFETs are replaced by electrically controlled
SPST switches. The transistor model and its failure record are preserved in
`saved_states/2026-10-29_transistor_filtered/`.

The matrix is saved in the model itself: **38 LRS cells and 90 HRS cells**.
LRS uses `L_init_nm=4.9`; HRS uses `L_init_nm=3.3`; all cells start at 300 K,
with ambient temperature 300 K. A positive weight stores `(Exc, Inh)=(1,0)`,
a negative weight `(0,1)`, and zero `(0,0)`. One means LRS and zero means HRS.
The device equations, voltage-delay blocks and resistance floor are unchanged.
This initializes stored states; it does not simulate programming pulses.

Rows: `aL, N1, N2, N3, N6, N5, N4, aR`. Destination pairs:
`OL, N1, N2, N3, N6, N5, N4, OR`. The exact ternary and binary matrices,
initialization values and source provenance are in `sky130_localisation_matrix.json`.

The interface remains `WL` (scalar volts), `SL` (8 boolean selects) and `BL`
(16 boolean column enables), with `SenseVoltage`, `ReadBits`, `Exc` and `Inh`
outputs. **One shared WL source supplies both row routing and the reference
divider**. The read command is 0.5 V. All 33 external drive converters use
first-order input filtering with tau 1e-6 s. Selector control is the existing
0/3.3 V SL drive, measured relative to ground. Each SPST has 0.01 ohm closed
resistance, 1e-8 S open conductance, 0.5 V control threshold and no internal
switching dynamics. This is a switch approximation of the selector.

Reproduction in MATLAB:

```matlab
addpath(fullfile(pwd,'models','simscape')); % From the EDF root
% Only if the switch model does not already exist:
% build_sky130_switch_driver_ready;
initialise_sky130_localisation_array;
check_sky130_localisation_read;
```

`check_sky130_localisation_read` reads all eight rows of the saved model without
overriding any cell states in its harness. It commands consecutive one-hot rows,
samples after 6 us per row, and holds for 50 ns before the next selection.
It checks all 128 read bits and both E/I output buses against the original
matrix. It also records all 128 filament and temperature states. These are
Simscape model checks; RTL co-simulation and hardware timing qualification are
separate work.

`check_sky130_switch_driver_ready.py` checks the saved initialization, every
selector connection, and preservation of the source ReRAM, original transistor
model, common reference and peripherals. `check_sky130_driver_readout` with
argument `'SKY130_1S1R_DriverReady'` exercises actual-cell LRS, HRS, column-disable
and row-disable cases. Results and full logs are under
`build/sky130_driver_switches/`.

Verification on 29 October 2026 passed in MATLAB R2025b: all eight rows and
all 128 bits matched the selected matrix, with zero E/I mapping mismatches
and no solver warnings. The sequential scan completed 48.5 us of simulated
time, sampling each row after 6 us and allowing its 50 ns hold interval.
The actual-cell LRS/HRS and row/column disable checks also passed. Saved
results are in `sky130_switch_readout_results.json` and the row-by-row record
is in `sky130_switch_readback.csv`. The saved model's initialization and switch
topology checks also passed; the original transistor, base array and ReRAM
source files remained unchanged during the switch work.
