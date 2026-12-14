set out /foss/designs/build/layout_review_m1_compact_20261214
if {[info exists ::env(EDF_LAYOUT_OUTPUT)]} {set out $::env(EDF_LAYOUT_OUTPUT)}
set out "$out/primitives"
file mkdir $out
cd $out
tech unlock *
drc off
proc primitive {name model extra} {
    load $name -silent
    box values 0 0 0 0
    set parameters [dict merge [sky130::${model}_defaults] $extra]
    sky130::${model}_draw $parameters
    save $name
    gds write ${name}.gds
    puts "GENERATED $name"
}
primitive p20_l1 sky130_fd_pr__pfet_01v8 {w 20 l 1}
primitive p14_l1 sky130_fd_pr__pfet_01v8 {w 14 l 1}
primitive p7_l1 sky130_fd_pr__pfet_01v8 {w 7 l 1}
primitive n10_l1 sky130_fd_pr__nfet_01v8 {w 10 l 1}
primitive n10_l05_hv sky130_fd_pr__nfet_g5v0d10v5 {w 10 l 0.5}
primitive p7_l05_hv sky130_fd_pr__pfet_g5v0d10v5 {w 7 l 0.5}
# Physical passive candidates; accepted simulation uses ideal R/C.
# l=(R*w-2*term)/rho, with rho=2000, w=.35, term=188.2.
primitive r220k sky130_fd_pr__res_xhigh_po_0p35 {w 0.35 l 38.31}
primitive r240k sky130_fd_pr__res_xhigh_po_0p35 {w 0.35 l 41.81}
primitive r10k sky130_fd_pr__res_xhigh_po_0p35 {w 0.35 l 1.56}
# Nominal area-only 2 fF/um2 MIM candidate. Not extracted/calibrated.
primitive c50f sky130_fd_pr__cap_mim_m3_1 {w 5 l 5}
primitive c1p sky130_fd_pr__cap_mim_m3_1 {w 22.36 l 22.36}
quit -noprompt
