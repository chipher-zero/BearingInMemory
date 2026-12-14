# Comparator and crossbar KLayout review - 14 December 2026

Exploratory physical views requested to assess whether the analogue blocks
could be integrated monolithically. No previously completed analogue layout
was found. These new drafts do not replace the accepted schematics, models,
measurements or paper results. Generated GDS, layer settings, previews, logs,
extractions and manifest are under `build/layout_review_m1_compact_20261214/` at the EDF
root, deliberately outside accepted results/. Earlier m=10 outputs remain
under `build/layout_review_20261214/`; the first, uncompressed m=1 placement
remains under `build/layout_review_m1_20261214/`. The current revision closes
the gaps left by the removed parallel devices, shortens comparator rails,
reduces the bank pitches, and repacks the assembly components. It is an initial
compaction with the same device/passive geometry, not a minimum-area layout.

## Compacted m=1 dimensions

Physical geometry bounding boxes exclude annotation text and include routing
and the candidate passives. These are placement/block envelopes, not die sizes.

| Block | Width x height (um) | Envelope area (mm^2) |
| --- | ---: | ---: |
| One comparator, resistor and capacitor included | 100.3 x 42.6 | 0.004273 |
| 8 x 16 ReRAM array, selectors and routing included | 85.3 x 133.3 | 0.011370 |
| Sixteen-comparator bank | 418.3 x 192.6 | 0.080565 |
| Analogue assembly placement | 689.54 x 447.935 | 0.308869 |

Comparator and array pass the scoped checks below. Bank/assembly component
bounding boxes do not overlap; their internal/top-level distribution routing
and full physical verification remain incomplete. The digital core and
physical drivers, interfaces, pads and wake/sleep circuitry are excluded.
These footprints must not be interpreted as accepted full-system area or
as extracted electrical performance.

## Open the four views

From the EDF root:

```sh
hardware/analog/sky130_8x16/layout_review/open_review.sh
```

This opens four KLayout tabs through the existing EDA container, with the
installed SKY130B colours plus review annotations. It uses the same restricted
workspace/PDK mounts as run_eda.sh. GDS files are editable. A local KLayout can
also open them with `sky130B_review.lyp` from the generated directory.

| GDS file | Contents | Verification scope |
| --- | --- | --- |
| `comparator_draft.gds` | Routed eight-instance comparator topology; m=1 throughout, giving 8 MOS; physical resistor and MIM-capacitor candidates | Zero errors in installed Magic DRC; unique Netgen match to the source topology with mapped physical passives |
| `crossbar_8x16_draft.gds` | Routed 128-cell array with 128 source-sized HV selectors and 128 published ReRAM cells | Zero errors in installed Magic DRC; unique Netgen match to physical reference derived from source array connectivity |
| `comparator_bank16_draft.gds` | Sixteen comparator copies in a 4 x 4 placement | Distribution wiring and bank-level verification pending |
| `analogue_assembly_scoping.gds` | Array, comparator bank, all 41 muxes at their schematic multiplicities, sixteen loads and reference/bus-cap candidates | Mux internal and top-level interconnect are not routed; not a completed analogue macro |

The assembly contains 1,312 MOS devices, 128 ReRAM cells, 34 physical resistor
candidates and 17 MIM capacitor candidates. Counts include 9 DRIVE=16 muxes
and 32 DRIVE=1 muxes. The bank uses compacted pitches; supply/reference distribution is still pending.

## Geometry and electrical boundaries

MOS geometry is generated using installed SKY130B Magic PCells, preserving
schematic widths, lengths and multiplicities. Guard/tap geometry is included.
The 1T1R cell uses the published ReRAM GDS on the selector's drain, with added
metal enclosure in the parent cell to satisfy the installed Magic rules.
Its top electrode is on metal2, bottom electrode on metal1. Bit lines use
metal2, row bias metal3 and selector gate lines metal4. The array's physical
WORD/GATE pin names correspond to the source array's WL/SL names.

The [published ReRAM GDS](https://github.com/google/skywater-pdk-libs-sky130_fd_pr_reram/blob/d6d2a3c6960aac0a0b12fc21221c31777bbf284d/cells/reram_cell/sky130_fd_pr_reram__reram_cell.gds)
is from the same upstream revision as the behavioural model. Its exact bytes
are hash-checked. Importing that public geometry does not establish process
availability, compatibility with a specific fabrication offer, or device yield.

The accepted schematic uses ideal R/C. This review maps resistors to
`res_xhigh_po_0p35` (0.35 um wide; RBIAS length 38.31 um, RREF 41.81 um,
RLOAD/REFLOAD 1.56 um). A 5 x 5 um `cap_mim_m3_1` is a candidate for the 50 fF
compensation; 22.36 x 22.36 um is a candidate for the 1 pF bus capacitor.
These are physical starting choices, not calibrated replacements validated
against the paper's electrical results. Comparator LVS compares the mapped
physical devices, not an extracted guarantee of exactly 220 kohm/50 fF.
The two-terminal physical ReRAM reference omits behavioural thermal/state pins.

## What the views do not establish

- Muxes and top-level assembly have device placement only, with interconnect
  pending. The comparator bank has no completed shared supply/reference routing.
- Behavioural bias/control drivers and Boolean test bridges are not implemented
  as physical circuits here. No digital core, padframe or wake/sleep system is added.
- Comparator matching, compact placement, parasitics and post-layout response
  remain unevaluated. No original electrical metric is transferred to these layouts.
- DRC/LVS results are scoped to the comparator and bare array using the installed
  decks and the explicit physical references. They are not foundry signoff.
- Bounding boxes in layout_manifest.json are exploratory placement envelopes,
  not final block area, full-system area or compactness evidence.

## Rebuild and inspect provenance

```sh
python3 hardware/analog/sky130_8x16/layout_review/fetch_reram.py
hardware/analog/sky130_8x16/run_eda.sh bash /foss/designs/hardware/analog/sky130_8x16/layout_review/rebuild_inside.sh
```

Only the first command needs network access if the pinned GDS is absent.
The EDA container runs without networking. `checks.json` records device counts
and final GDS hashes; `layout_manifest.json` records schematic hashes, physical
choices and validation scope. `comparator_lvs.txt`, `crossbar_lvs.txt` and
`drc.log` retain the actual check outputs. All outputs stay under ignored build/.
