set out /foss/designs/build/layout_review_m1_compact_20261214
if {[info exists ::env(EDF_LAYOUT_OUTPUT)]} {set out $::env(EDF_LAYOUT_OUTPUT)}
cd $out
# Inspect the routed blocks only; top-level peripheral routing is deliberately pending.
gds read $out/comparator_draft.gds
load DIANA_COMPARATOR_DRAFT
select top cell
drc euclidean on
drc check
drc catchup
set f [open comparator_drc.txt w]
puts $f [drc listall why]
close $f
puts "COMPARATOR_DRC_TOTAL [drc list count total]"
extract all
ext2spice lvs
ext2spice -o comparator_extracted.spice
gds read $out/crossbar_8x16_draft.gds
load DIANA_CROSSBAR_8X16_DRAFT
select top cell
drc check
drc catchup
set f [open crossbar_drc.txt w]
puts $f [drc listall why]
close $f
puts "CROSSBAR_DRC_TOTAL [drc list count total]"
extract all
ext2spice lvs
ext2spice -o crossbar_extracted.spice
quit -noprompt
