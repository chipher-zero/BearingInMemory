# 8×16 1T1R array with transistor-built analogue muxes

Inspection checkpoint, 29 October 2026. The user selected **NMOS cell selectors**.

Open [`SKY130_8x16_AnalogueMuxes.slx`](SKY130_8x16_AnalogueMuxes.slx).
It is a separate copy of `SKY130_1T1R_DriverReady.slx`, which already contained
an 8-row, 16-column array. The source model, `SKY130_1T1R_ReadOut_Muxes.slx`,
and `NV_Memristor_SKY.slx` are read-only inputs to this builder.

## Verification outcome

- **Passed:** exact saved topology, copied mux parameters and connections,
  preservation of all 128 original NMOS/ReRAM cells and source-file hashes.
- **Passed:** the complete model compiled in MATLAB R2025b in **315.1 seconds**,
  with no compile warnings reported.
- **Not passed:** electrical simulation across all control states. The DC
  harness completed the 0/0 V control case, then failed steady-state convergence
  at row control 0 V / column control 3.3 V. The diagnostic identifies equations
  in the copied row mux's surface-potential MOSFET models. The preceding
  transient attempt also failed, as detailed below.

This is a **compiled structural checkpoint**, not an electrically qualified
array. No device equations or parameters were changed to bypass these failures.
Machine-readable status is in `build/sky130_analogue_muxes/checkpoint_results.json`;
the compile/DC diagnostic log is `compile_and_dc.log` in that directory.

## Changes to inspect

| Location | Change |
| --- | --- |
| `Word Line Routing/Row0 Analogue Mux` … `Row7 Analogue Mux` | Eight SPDTs replaced with copies of `ReadOut_Muxes/Subsystem` |
| `Column Readout/Column0/BL Analogue Mux` … `Column15/BL Analogue Mux` | Sixteen SPDTs replaced with copies of `ReadOut_Muxes/Subsystem1` |
| Row and column control scaling | Ground-referenced 0/3.3 V replaces the ideal SPDT control levels |
| `Array` | All 128 NMOS selectors, ReRAM device parameters, initial states and electrical nets retained |

Each supplied mux contains two complementary pass pairs and one CMOS inverter:
three NMOS and three PMOS devices. Thus the new routing adds 144 transistors,
for a total of 272 MOSFETs including the original 128 cell selectors. The
three-terminal inverter devices and four-terminal pass devices retain their
original terminal choices, body connections and model parameters. All internal
positive rails remain 3.3 V.

The supplied standalone analogue switch (`ReadOut_Muxes/Subsystem3`) is
commented out in that source model and is not used in this NMOS-selector variant.

| Mux | `IN0` | `IN1` | Common port `OUT` | `CTLR` |
| --- | --- | --- | --- | --- |
| Row | Common WL bias | Shared park node | Row's ReRAM top electrodes | Corresponding SL bit × 3.3 V |
| Column | 10 kohm sense load | Shared park node | Column's NMOS sources and comparator input | Corresponding BL-enable bit × 3.3 V |

**High selects `IN0`; low selects `IN1`.** The column circuit uses the mux in
the demultiplexer direction: the bit line is attached to the common port.
An enabled row receives WL bias; an enabled column receives its sense load.
Disabled rows and columns use the same shared park node as the source array.
The 33 external converters retain first-order filtering with a 1 us time constant.

The public inputs remain `WL` (scalar volts), `SL` (8 logical row selects), and
`BL` (16 logical column enables). Outputs remain `SenseVoltage`, `ReadBits`,
`Exc`, and `Inh`. Column pairs remain E then I. The common reference divider,
park capacitor, sense loads, three-op-amp comparator circuits, and output masks
are preserved. Initial states are copied from the transistor source; this
builder does not program the localisation matrix from the separate 1S1R model.

The saved source also contains unused `In2` and `Out3` ports inside
`Column Readout/Column2`; these are preserved and should be reviewed separately.

## Reproduction and checks

```matlab
addpath(fullfile(pwd,'models','simscape')); % From the EDF root
% Build only when the output SLX does not exist:
% build_sky130_analogue_muxes;
check_sky130_analogue_mux_routing;
check_sky130_analogue_mux_compile;
```

```bash
python3 models/simscape/check_sky130_analogue_muxes.py
```

The builder invokes the Python checker with `--prepare` to capture source hashes
and exact net membership before editing. It rebuilds each affected routing
scope from that record, then checks the saved SLX. It refuses to overwrite the
new model. Rebuilding needs the two local source SLX files and Python 3; no
sibling repository is used by this builder. The saved model's project subsystem
file dependency remains `NV_Memristor_SKY.slx`.

The independent archive inspection checks every changed net, every copied mux
transistor's functional parameters and wiring, the complete unchanged array,
other peripheral circuits, input/output mapping, controls, and original source
hashes. Its result is saved in
`build/sky130_analogue_muxes/structural_results.json`.

The routing harness copies one actual row mux and one actual column mux from
the new model. It checks all four combinations of static 0/3.3 V controls with
steady-state initialization (`DoDC=on`, `StopTime=0`). This is a DC operating-point
check, not a transient simulation.
The row mux chooses between 0.5 V and 0.1 V into a 1 Mohm load. The column mux
routes a 0.5 V common port to either of two 10 kohm loads. It checks row voltage
error below 1 mV, selected column voltage above 0.45 V and at most 0.500001 V,
and unselected column voltage below 1 mV in magnitude. These are routing criteria,
not read-margin or mux-resistance specifications. The result records the actual
column drop and effective DC path resistance at this load. An initial 5 mV
ideal-voltage check was too strict for the supplied finite-conductance mux:
the first selected column measured 0.487677 V. No device parameters were changed.
These are peripheral routing tests using resistive loads;
they do not exercise the ReRAM or qualify full-array read timing.
The complete model's compile check is separate from the routing harness.

Verification results are recorded under `build/sky130_analogue_muxes/`.

An earlier 10 ns transient attempt (`DoDC=off`, `ode23t`) completed three
control combinations, with minimum-step warnings in one. The fourth, with both
controls at 3.3 V, failed to converge during transient initialization in the
column mux MOSFET equations. Its log and partial results are preserved as
`routing_transient_attempt.log`, `routing_transient_partial_results.json` and
`routing_transient_status.json`. DC routing success does not resolve that
transient failure. Device parameters in the delivered model are unchanged.

## SPICE migration boundary

This checkpoint contains the requested transistor-built routing topology. It
is not a SPICE netlist or a tape-out-qualified circuit. The MOSFETs are the
supplied Simscape surface-potential approximations; they are not instantiated
foundry SPICE models. The comparator still uses behavioural finite-gain op-amps,
and the ReRAM is still the referenced dynamic Simulink/Simscape model.

The next reviewable step is to verify an actual-cell read slice with these
muxes, then map the transistor circuits to the selected SKY130 PDK devices
and explicit supply/body pins in SPICE. The ReRAM equations, states, numerical
delays, and comparator implementation need deliberate treatment during that
migration. Full-array transient completion, selected/unselected read margins,
read disturbance, programming, PVT/mismatch and extracted layout remain outside
this structural checkpoint.
