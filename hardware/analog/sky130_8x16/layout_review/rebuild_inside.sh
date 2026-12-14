#!/usr/bin/env bash
set -euo pipefail
edf_src=/foss/designs/hardware/analog/sky130_8x16/layout_review
edf_out=${EDF_LAYOUT_OUTPUT:-/foss/designs/build/layout_review_m1_compact_20261214}
export EDF_LAYOUT_OUTPUT="$edf_out"
edf_rc=/headless/pdk/share/pdk/sky130B/libs.tech/magic/sky130B.magicrc
edf_lvs=/headless/pdk/share/pdk/sky130B/libs.tech/netgen/sky130B_setup.tcl
mkdir -p "$edf_out"
test -f "$edf_out/sky130_fd_pr_reram__reram_cell.gds"
magic -dnull -noconsole -rcfile "$edf_rc" "$edf_src/generate_primitives.tcl" > "$edf_out/primitives.log" 2>&1
python3 "$edf_src/inspect_primitives.py" > "$edf_out/primitive_inventory.log"
python3 "$edf_src/build_views.py" > "$edf_out/build.log"
python3 "$edf_src/prepare_references.py"
magic -dnull -noconsole -rcfile "$edf_rc" "$edf_src/drc_check.tcl" > "$edf_out/drc.log" 2>&1
netgen -batch lvs "$edf_out/comparator_extracted.spice DIANA_COMPARATOR_DRAFT" \
  "$edf_out/comparator_physical_reference.spice COMPARATOR_PHYSICAL_REFERENCE" \
  "$edf_lvs" "$edf_out/comparator_lvs.txt" > "$edf_out/netgen.log" 2>&1
netgen -batch lvs "$edf_out/crossbar_extracted.spice DIANA_CROSSBAR_8X16_DRAFT" \
  "$edf_out/array_physical_reference.spice ARRAY_PHYSICAL_REFERENCE" \
  "$edf_lvs" "$edf_out/crossbar_lvs.txt" > "$edf_out/array_netgen.log" 2>&1
python3 "$edf_src/check_outputs.py"
QT_QPA_PLATFORM=offscreen klayout -zz -r "$edf_src/render_views.py" > "$edf_out/render.log" 2>&1
