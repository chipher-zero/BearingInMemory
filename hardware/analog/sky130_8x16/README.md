# SKY130B 8 × 16 1T1R array — wired schematics and SPICE verification

This project uses 128 NMOS-selected ReRAM cells, transistor-level analogue
muxes, and one eight-transistor PMOS-input op-amp per column used as a
comparator. Supply and physical control high are **3.3 V**. The foundry
transistors are the **5 V families**, `nfet_g5v0d10v5` and `pfet_g5v0d10v5`.
The ReRAM is a behavioural simulation model, not a foundry memory macro.

The source SLX files and sibling CBRAM_Crossbar repository remain unchanged.
The current revision is `drive16_ref20mV` in `source_audit.json`.

## Inspect the actual wires

Open `array_8x16.sch` for the horizontal WL/SL and vertical BL buses.
`cell_1t1r.sch`, `mux2.sch`, `column_readout.sch` and `opamp5v.sch` show wired
signal paths. Repeated VDD/VSS labels are shared supply rails; other labels
name the visible wires. Crossings without a junction dot are not connections.
Descend into a symbol with xschem `e`; return with Ctrl+E.

`SKY130_8x16.sch` contains the complete driver, routing, array and readout
hierarchy. Its higher-level control connections still use named nets.
`tb_read.sch` provides an 80 µs read simulation with a 50 µs pulse.

The standalone PDF includes the verification results, vector schematics,
and a power/energy section with explicit measurement boundaries:
`../../../reports/SKY130_8x16_SPICE_Verification.pdf`.

## Held-bias inference timing

The new inference reader holds its common read command at 0.5 V. It consumes
all sixteen columns 3 us after row acceptance, keeps that row active for 4 us,
then leaves every row off for at least 2 us before the next selection. The
programming sequence below still changes polarity/routes at zero drive.

From the repository root:

```sh
python3 hardware/rtl/diana_crossbar/tb/check_read_path.py
hardware/analog/sky130_8x16/run_eda.sh python3 verify_rtl_read.py --fixture localisation
```

The actual RTL control replay passed 1,280 column decisions across five
fixtures: measured programmed states at TT/SS, an initialized opposite-row
checkerboard at TT/FF, and the **selected localisation matrix** at TT. The
localisation fixture directly initializes 38 cells to 4.9 nm and 90 to 3.3 nm;
it does not simulate programming those weights. Its 256 decisions pass with
a minimum signed BL-reference margin of 17.965 mV at consumption. Existing
transistors, dynamic ReRAM equations, reference and comparator are retained.

Actual op-amp levels must be <=0.33 V for 0 or >=2.97 V for 1 across the
receiving aperture and remaining selected interval. Intermediate levels fail
the test even though the behavioural bridge has a half-supply threshold.
These are short schematic-level timing checks, not full acoustic electrical
co-simulation or tapeout signoff.

[Compact evidence](../../../results/spice/sky130_8x16) includes the five result JSONs, exact control
CSV, waveform and file hashes. The original `evidence_manifest.json` lists
the complete locally retained four-case decks/logs/traces; those large raw
files remain under ignored build/. `compact_manifest.json` hashes the files
actually shipped here. The committed `netlist/tb_read.spice` is the native
xschem-emitted hierarchy required by verification scripts. No PDK is bundled.

## Power and energy

`measure_energy.py` instruments disposable copies of accepted decks. It
records all 34 ideal driver output currents and adds zero-volt op-amp rail
ammeters. Saved schematic and electrical model sources remain unchanged.
`report_energy.py` integrates nonuniform timesteps at exact window boundaries
and produces SI-unit CSV/JSON, a SHA-256 evidence manifest, and vector plots.
Evidence is in `../../../build/sky130_operations/drive16_ref20mV/energy/`.

At nominal TT/300 K/3.3 V, with all sixteen op-amps powered:

| Operation | Addressed cells | Window | Net energy | Net average power |
| --- | --- | --- | --- | --- |
| Write | 1 | 110 us | 190.25 nJ | 1.730 mW |
| Erase | 1 | 110 us | 731.93 nJ | 6.654 mW |
| Read HRS before write | 1 | 60 us | 119.88 nJ | 1.998 mW |
| Read LRS | 1 | 60 us | 100.46 nJ | 1.674 mW |
| Write in parallel | 16 | 110 us | 521.89 nJ, 32.62 nJ/cell | 4.744 mW |
| Read all-LRS row | 16 | 60 us | 112.36 nJ, 7.02 nJ/cell | 1.873 mW |

These windows include the specified flat pulse, both 100 ns command edges,
and 9.8 us recovery; address and polarity setup are outside these windows.
The separate checkerboard scan reports complete 80 us row slots, including
row selection, setup and recovery. Biased idle is 6.513 mW at zero analogue
drive with R0/C0 selected, averaged over 5-15 us. This is not power-down
leakage. No idle subtraction is applied because comparator operating points
change with mode. Halving the single-address maximum timestep from 100 ns
to 50 ns changes net window energies by at most 0.014%.

**Boundary:** net electrical work from the 3.3 V rail plus all ideal buffer
outputs. The pulse driver has no physical supply pin, so VDD current alone
misses its contribution. Real driver/DAC/regulator losses, physical RTL,
output loads, layout parasitics, startup and pad circuits are not included.
ReRAM energy uses the actual electrical BCELL equation and 10 kohm floor;
the numerical state/thermal source work is excluded. Op-amp energy is part
of VDD consumption and must not be added again. The original full-matrix
trace supports **rail-only** energy, not complete driver-inclusive energy.

Reproduce with the EDA image, then host NumPy/Matplotlib and bundled PDF
Python dependencies:

```sh
./run_eda.sh python3 measure_energy.py
./run_eda.sh python3 measure_energy.py --cases array_requested_pulses --step-ns 50
MPLCONFIGDIR=/tmp/edf-matplotlib python3 report_energy.py
python3 make_pdf_report.py
```

## Comparator supply reconnection experiment

**Design decision, 30 October 2026:** leave wake/sleep control out of the
current implementation. Comparators remain continuously supplied with live
outputs; no comparator output latch is added. The experiment below is retained
as characterization evidence, not an implemented or selected power feature.

`verify_wakeup.py` tests the existing comparator with **both supply pins
disconnected**, then connected to 3.3 V and ground. It adds no latch, sample
and hold, internal reset or reduced-bias circuit. All changes are in disposable
test decks; the seven saved hierarchy definitions remain unchanged.

Readiness is measured from the start of a specified 100 ns connection edge:
both supply pins must be within 1% of their rails and the correct output must
be below 0.33 V or above 2.97 V, staying valid to trace end for at least 5 us.
Standalone inputs are 1.902 mV and 110.008 mV against a 20 mV reference.

| Test | Slowest valid output |
| --- | --- |
| Nominal discharged startup, 0/10 pF extra rail capacitance | 0.239 us |
| Nominal reconnection after the opposite decision | 0.479 us |
| 40 isolated process/temperature/capacitance fixtures | 0.550 us, SS/-40 C |
| Nominal leakage/off-time/load/resistance/skew sensitivity | 0.509 us |
| All 16 comparators on the actual array, nominal TT | 0.267 us |

The corner screen covers five corners, four temperatures (-40, 26.85, 85,
125 C), and 0/10 pF added rail capacitance, all at 3.3 V. Sensitivity tests
include 1 ms off time, 1 pF output loading, 100 pF rail capacitance, 100 ohm
connections, +/-100 ns supply-pin skew, and reduced numerical leakage.
Halving the isolated maximum timestep changes ready times by at most 6.63 ns.

The array test disconnects all comparator supplies at 5 us, changes from row 0
to the opposite checkerboard row while off, and reconnects at 25 us. Its real
shared reference briefly reaches -142.4 mV during reconnection and returns
within 1% of 20 mV after 0.136 us. All sixteen new decisions are valid by
0.267 us. Outputs must be treated as invalid while off and during startup.

**A 1 us wake-up allowance is a candidate for this unchanged comparator.**
Connections are modelled as a smooth conductance edge, 1 ohm on/1 Tohm off;
these results do not qualify physical power switches, well isolation, supply
ramps, extracted loading, full-array PVT/mismatch, read disturb or the intended
in-memory computation. A lower-current redesign needs its own wake-up tests.

Reproduce from this directory:

```sh
./run_eda.sh python3 verify_wakeup.py nominal
./run_eda.sh python3 verify_wakeup.py corners
./run_eda.sh python3 verify_wakeup.py sensitivity
./run_eda.sh python3 verify_wakeup.py array
MPLCONFIGDIR=/tmp/edf-matplotlib python3 report_wakeup.py
```

Exact decks, accepted logs, traces, SI-unit measurements, summary, vector
waveforms and SHA-256 manifest are under
`../../../build/sky130_operations/drive16_ref20mV/wakeup/`. The report's final two
pages contain the results and waveforms. An incomplete abrupt ideal-switch
trial is retained separately and excluded from accepted timing results.

## Programming and reading

| Operation | FORWARD command | WL drive command | Flat command pulse |
| --- | --- | --- | --- |
| Write / SET | 1 | 2.0 V | 100 µs |
| Erase / RESET | 0 | 2.5 V | 100 µs |
| Read | 1 | 0.5 V | 50 µs |

`WL` is the common **analogue drive command**; in reverse mode it feeds the
selected BE/column path. It is not always the selected cell's physical TE.
`SL0..7`, `EN0..15` and `FORWARD` use **0/1 V logic representations**.
Their driver models multiply by 3.3 to create physical 0/3.3 V controls.
Do not apply 3.3 V to these command inputs: the gain would request 10.89 V.
All tests keep applied physical supplies/drive/control voltages within 0–3.3 V.

Change routes at zero drive, allow 20 µs setup, apply the pulse, then return
drive to zero before changing row, column mask or polarity. Verification uses
100 ns command edges and retained 1 µs driver filters, so the physical pulse
is rounded. No minimum setup or recovery time is claimed.

Forward: global polarity mux selects BIAS; the selected row mux delivers it
to TE. Each enabled column connects through its routing muxes to a 10 kΩ
load to ground. Reverse: the selected TE goes to ground while each enabled
column connects to BIAS, producing negative TE−BE across the ReRAM.
Unselected rows go to ground with their NMOS gates off. Unselected columns
follow TEBUS, the selected TE drive, to inhibit programming of other cells in
an enabled row. This replaces the original shared floating park node.

There are 41 six-transistor mux instances. The global TE polarity mux and
eight row muxes use `DRIVE=16`, representing sixteen parallel devices per MOS,
to supply up to sixteen columns. Per-column muxes use `DRIVE=1`. Their W/L
remain 10/0.5 µm for NMOS and 7/0.5 µm for PMOS. The 128 selector NMOSs
remain W/L=10/0.5 µm, m=1, with body tied to VSS.

## Comparator and reference

BL is the positive op-amp input; REF is the negative input. The reference is
**20 mV** during a 0.5 V read, from a 240 kΩ/10 kΩ divider. The previous
1 MΩ/10 kΩ divider gave 4.95 mV and failed 6 of 32 preliminary mismatch
samples. The 20 mV reference passes the repeated 32-seed screen. This small
sample is not a statistical yield qualification.

The op-amp has a PMOS input pair, NMOS mirror load, common-source second
stage, PMOS bias/current sources, 220 kΩ bias resistor and 500 fF Miller
capacitor. It has no latch or hysteresis and is a new sizing candidate,
not a qualified foundry op-amp macro.

`SENSE0..15` are actual op-amp voltages. `READ0..15` are behavioural 0/1
logic representations, enabled by raw column commands and thresholded at
half VDD. E/I outputs map even/odd columns. **Sample only during READ**;
these outputs have no read-valid pin and are not valid decisions during
write, erase, zero drive or route changes.

Rows retain `aL, N1, N2, N3, N6, N5, N4, aR` ordering. Column pairs retain
`OL, N1, N2, N3, N6, N5, N4, OR`, E then I.

## ReRAM numerical correction

The previous capacitor/conditional-current approximation of the bounded
filament integrator failed around 33 µs into a 2 V write. An isolated run
also produced filament states outside the physical 3.3–4.9 nm interval.
Those runs are rejected and preserved for diagnosis.

`behavioural_models.spice` now uses ngspice XSPICE `int`, with explicit
3.3–4.9 nm limits, anti-windup, the saved initial value and a 1e-9 nm limit
smoothing range. The nonlinear resistance, 10 kΩ effective resistance floor,
filament rate and thermal equations remain unchanged. Internal `lf` is nm;
`th` is kelvin. The rate signal is a numerical nm/s representation and its
voltage is not a physical node subject to the 3.3 V circuit ceiling.

[ngspice 46 manual, section 8.2.17](https://ngspice.sourceforge.io/docs/ngspice-46-manual.pdf)
documents the bounded integrator and its truncation checking. The two
Simulink numerical delays remain omitted; the port has not been proved
equivalent to the saved SLX during arbitrary programming transients.

## Verification and reproduction

The installed IIC-OSIC image and SKY130B models are used without downloads.
The launcher mounts EDF writable, PDK read-only, and disables container
network access. It does not change the sibling project's EDA container.
GUI launch discovers current X display authorization and uses a private
container cookie; `-r --pipe` keeps xschem open with redirected input.

From this directory:

```sh
./run_eda.sh --gui
./run_eda.sh --gui xschem -r --pipe --rcfile xschemrc column_readout.sch
./run_eda.sh xschem -n -q -x -r --rcfile xschemrc -o netlist tb_read.sch
python3 check_netlist.py
./run_eda.sh python3 run_checks.py
python3 audit_operations.py
python3 report_operations.py
```

`run_checks.py` checks the native xschem hierarchy, individual mux/selectors,
a full-array single-address write/read/erase cycle, simultaneous sixteen-
column write, an eight-row 50 µs checkerboard read scan, continuous full-
matrix programming/overwrite/erase, a 40-case comparator DC corner screen,
and a 32-seed preliminary comparator mismatch screen. Individual cases can
be requested, e.g. `./run_eda.sh python3 run_checks.py parallel mismatch`.
Logs, exact decks, full traces and per-case JSON are under
`../../../build/sky130_operations/drive16_ref20mV/`.

The full-matrix test starts all cells HRS, programs a deterministic pattern
with unique row/column signatures, overwrites its inverse, then erases all
cells. It checks 384 read decisions and unselected-cell filament changes.
It does not inject intermediate programmed states. The separate checkerboard
read fixture deliberately starts with fixed HRS/LRS initial states.
Simulator errors, warnings, incomplete traces, nonfinite values and filament
states outside the allowed interval invalidate a run.

Before modifying the project, 41 original files and their hashes were saved
under `../../../build/sky130_operations/before_corrections/`. The first routing
revision, its fanout failure and preliminary mismatch failures are retained
separately. Accepted current results must match the native hierarchy fingerprint
and behavioural-model SHA-256 recorded by `audit_operations.py`. The full
netlist hash also includes the unrelated read-testbench stimulus/control text.

`build.py` **overwrites generated schematic, symbol, model and audit files**.
Back up manual schematic edits before rebuilding. `draw_wired.py` creates
the visible buses; `check_netlist.py` independently compares all seven
native hierarchy definitions, exact pin/node order, device families,
geometries, multiplicities and parameters to the audited design graph.

## Completed checkpoint — 30 October 2026

All seven operation cases and the final independent audit pass.

| Check | Result |
| --- | --- |
| Actual write / reverse erase / read | 2 V × 100 µs; 2.5 V × 100 µs; 0.5 V × 50 µs; read sequence 0 → 1 → 0 |
| Sixteen-column simultaneous write | Pass; weakest subsequent read BL = 110.008 mV |
| Eight-row initialized checkerboard read | All 128 decisions and E/I mapping pass |
| Program pattern / overwrite inverse / erase all | All 384 decisions and raw op-amp levels pass |
| Minimum nominal read input margin | 18.098 mV |
| Raw comparator levels in programmed matrix | Low ≤ 13.200 mV; high ≥ 3.2999999 V |
| Unselected-cell state change during programming | ≤ 1.01e-12 nm at recorded precision |
| Comparator DC corner screen | 40/40 pass: TT/FF/SS/FS/SF, −40/26.85/85/125 °C, 3.0/3.3 V |
| Preliminary comparator TT mismatch screen | 32/32 pass; not yield qualification |
| Accepted simulator warnings/errors | None |

The continuous full-matrix transient covers 6.8856 ms and 60,977 recorded
samples; it took about 19 minutes. Future operation runs allow a one-hour
per-case timeout. The longest completed run's timeout harness was temporarily
suspended while ngspice continued, then resumed to collect the full trace;
no solver state, timestep or circuit value was changed by that action.

All applied supplies and commands remain ≤ 3.3 V. Saved physical-node
transients span −6.393 mV to 3.300242 V. The tiny 0.242 mV peak above the
nominal rail is explicitly retained in the audit; this is not a complete
transistor-terminal stress qualification. Numerical filament/rate voltages
are excluded from physical voltage measurements.

`audit_results.json` checks E/I mapping, raw comparator levels, every saved
filament bound, programming polarity, unselected-state retention, native
hierarchy identity and clean simulation logs. It also verifies that the
comparator variation-screen inputs bracket the nominal array's measured
HRS/LRS inputs. `evidence_manifest.json` hashes the retained evidence.

## Remaining physical implementation boundaries

These are schematic-level functional checks. The ReRAM, command buffers,
boolean bridge and E/I buffers are simulation models. Generic resistors and
capacitors need physical PDK implementations. Full-array PVT, mismatch,
noise, endurance/read-disturb qualification, parasitic extraction and layout
DRC/LVS are not established by this checkpoint. No tapeout-ready claim is made.
The SkyWater-derived ReRAM equations retain the Apache-2.0 license in LICENSE.

## Operational energy and read-only 1.8 V comparison — 1 December 2026

The [operational inference pilot](../../../results/spice/sky130_8x16/inference_energy_20261201/README.md) retains the original 3.3 V analogue circuit plus an explicit pre-route 1.8 V ASIC estimate. The separate [retuned 1.8 V readout comparison](../../../results/spice/sky130_8x16/readout_1v8_20261201/README.md) retains both native scans, exact-boundary rail energies, compact traces and source hashes. Its [portable runners](../../../verification/spice/readout_low_voltage/README.md) construct test-only variants without changing these reference schematics. Amplifiers remain continuously powered, decisions remain live and no output latch is introduced. Programming-voltage isolation and physical yield are not established by the read-only comparison.
