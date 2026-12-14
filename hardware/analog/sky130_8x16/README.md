# SKY130B 8 x 16 crossbar — current baseline

The readout uses **1.8 V SKY130 01v8 comparators with 50 fF compensation**,
with 1 um channel lengths, unit multiplicity for all eight comparator MOS devices and
220 kohm bias resistor. VREAD is an explicit 1.8 V supply pin. VDD supplies
3.3 V to the g5v0d10v5 routing muxes and NMOS 1T1R selectors. ReRAM cells,
command filters, output drivers and Boolean interfaces remain simulation models.

The common read bias stays at 0.5 V between reads. Each selected row remains
active for 4 us; downstream neurones consume live decisions at 3 us, followed
by a 2 us all-rows-off break. Handshake overhead gives 6.04 us between row
selections. All sixteen comparators remain powered; there is no output latch.

[Current evidence and energy](../../../results/spice/sky130_8x16/readout_m1_20261214/README.md) ·
[Reproduction](../../../verification/spice/readout_50mhz/README.md) ·
[Operation contract](../../../docs/CROSSBAR_OPERATION_CONTRACT.md)

## Editable circuit

[Readable current schematics](../../../reports/schematics_m1_20261214/README.md)
provide direct SVG exports of all six principal sheets alongside links to their
editable xschem sources. The comparator export uses m=1 for all eight devices.

`SKY130_8x16.sch` instantiates the 128-cell array, 41 CMOS routing muxes,
34 independent 1 us driver filters and sixteen column paths. The wired
`cell_1t1r.sch`, `mux2.sch`, `column_readout.sch` and `opamp1v8.sch` show
physical connections. Repeated VDD/VREAD/VSS labels denote shared rails.

`build.py` derives selector/mux topology and initial cell states from the
unchanged source SLX models, then adds the adopted transistor readout.
`source_audit.json` records that boundary, device families, dimensions,
multiplicities, mixed supplies and intentional changes. `check_netlist.py`
checks the independent xschem-emitted netlist against every audited device
and connection. Source SLX bytes and prior accepted measurements are retained.

```sh
python3 hardware/analog/sky130_8x16/build.py
hardware/analog/sky130_8x16/run_eda.sh xschem -n -q -x -r --rcfile xschemrc -o netlist tb_read.sch
python3 hardware/analog/sky130_8x16/check_netlist.py
hardware/analog/sky130_8x16/run_eda.sh --gui
```

The launcher uses the installed IIC-OSIC image, mounts only this checkout
writable and the separately installed SKY130B PDK read-only, with networking
disabled. `IIC_PDKS` and `IIC_OSIC_IMAGE` override the local PDK/image locations.
No foundry model files are distributed in this repository.

## Exploratory KLayout views

The [layout review](layout_review/README.md) provides new comparator and bare
array GDS drafts, a sixteen-comparator placement and an analogue peripheral
scoping assembly. Generated outputs remain under ignored build/. Comparator
and array pass the stated local DRC/LVS checks; mux/top-level routing and
post-layout electrical evaluation are incomplete. These views do not supply
accepted full-system area or replace the schematic simulation results.

## Interface and read criterion

WL is the analogue bias command. SL[8], EN[16] and FORWARD are 0/1 V command
representations; their behavioural drivers produce the 0/3.3 V physical
controls. Do not apply a physical 3.3 V high to those command pins. A selected
row connects its top electrodes to the common bias; unselected rows clamp
to ground. Disabled columns follow TEBUS for inhibit. All sixteen column
routes remain enabled during ordinary inference.

Each column compares its bit line against the nominal 20 mV reference
(240 kohm / 10 kohm divider from the 0.5 V bias), with a 10 kohm read load.
SENSE[16] are physical 0/1.8 V outputs. Receiving checks require <=0.18 V or
>=1.62 V throughout the +/-10 ns consumption aperture and remaining selected
interval. READ[16] and EXC/INH[8] are Boolean test representations, using a
0.9 V mid-supply bridge threshold referenced to VREAD. The bridge is not a
physical interface or output latch.

`verify_rtl_read.py` replays actual RTL controls and checks voltages, E/I
mapping, margins and filament drift. The baseline runner supplies the current
five-fixture and closed-loop energy reproduction; new runs go under ignored
build/. The energy boundary includes both supply rails and all 34 ideal
output-driver ports. ASIC energy uses a separately documented placed-cell
Liberty/VCD estimate, with window energy allocated from mean workload power.

## Historical evidence

Earlier dated evidence retains its original circuit conditions. The current
baseline is m=1, with all sixteen comparators continuously powered during
inference. Earlier results must not be relabelled as current measurements.
Programming-voltage isolation, physical drivers/interfaces, mismatch/noise
yield, episode-level silence control and extracted-layout signoff remain open.
