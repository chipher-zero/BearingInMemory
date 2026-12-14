# Current m=1 wired schematics — 14 December 2026

These SVGs are direct xschem exports of the editable circuit sources. Every
comparator has eight MOS instances at m=1; the array still has sixteen
comparators. Source and export hashes are recorded in source_manifest.json.
Historical result bundles retain the schematics used for those runs.

| View | Readable schematic | Editable source |
| --- | --- | --- |
| Comparator | [SVG](opamp1v8.svg) | [xschem](../../hardware/analog/sky130_8x16/opamp1v8.sch) |
| Complete analogue hierarchy | [SVG](SKY130_8x16.svg) | [xschem](../../hardware/analog/sky130_8x16/SKY130_8x16.sch) |
| 8 x 16 crossbar | [SVG](array_8x16.svg) | [xschem](../../hardware/analog/sky130_8x16/array_8x16.sch) |
| Column readout | [SVG](column_readout.svg) | [xschem](../../hardware/analog/sky130_8x16/column_readout.sch) |
| 1T1R cell | [SVG](cell_1t1r.svg) | [xschem](../../hardware/analog/sky130_8x16/cell_1t1r.sch) |
| Routing multiplexer | [SVG](mux2.svg) | [xschem](../../hardware/analog/sky130_8x16/mux2.sch) |

See the [circuit guide](../../hardware/analog/sky130_8x16/README.md) for supplies,
read timing, model boundaries and reproduction. The corresponding .spice and
.sym sources are supplied alongside the .sch files. These are schematic-level
circuits with behavioural ReRAM/ideal drivers; physical interfaces remain open.

Re-export any sheet from the repository root, using an ignored output path:

```sh
mkdir -p build/schematic_export
hardware/analog/sky130_8x16/run_eda.sh env EDF_SCHEMATIC_EXPORT=/foss/designs/build/schematic_export/opamp1v8.svg xschem -n -q -x -r --rcfile xschemrc --script export.tcl opamp1v8.sch
```
