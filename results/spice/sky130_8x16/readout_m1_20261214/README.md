# Adopted m=1 comparator readout at 50 MHz - 14 December 2026

M6 and M7 now each use unit multiplicity; each of sixteen continuously powered
comparators contains eight MOS instances. Widths, lengths, 220 kohm bias and
50 fF compensation are unchanged. Routing remains at 3.3 V, readout at 1.8 V,
with held 0.5 V cell-read bias, 4 us selection and consumption at 3 us.
The earlier accepted m=10 results remain byte-for-byte unchanged.

| Window | Analogue (nJ) | ASIC allocation (nJ) | Combined (nJ) |
| --- | ---: | ---: | ---: |
| Mean 4 us active row | 8.86 | 21.59 | 30.45 |
| Mean 6.04 us complete slot | 19.32 | 32.60 | 51.92 |
| Complete-slot increment above matching idle | 17.17 | 0.04 | 17.21 |
| Active 200 us pilot | 367.52 | 1079.47 | 1446.98 |
| Biased-idle 200 us reference | 92.76 | 1078.18 | 1170.94 |

Combined mean active/idle power: 7.235/5.855 mW.
The unchanged digital placement is source-hash checked; its full-pin power is
recomputed from fresh electrical feedback. All 26,369 pins are annotated.
Setup/hold slack remains +9.6129/+0.1371 ns. No CTS or routed signoff is claimed.

All 1,280 five-fixture decisions pass, with worst readiness
0.658553 us and minimum input margin
17.958247 mV. The native feedback pilot completes
16 reads/256 decisions and 768 voltage-aperture checks. All 10,000 clocks match
the independent VHDL reference (150,032 individual checks). The independent
10 ns replay changes analogue energy by -0.008644% over
[20,130] us relative to the live 20 ns run.

Analogue integration includes both rails and all 34 ideal driver output ports;
ASIC row energy is allocated from mean workload power. Biased idle retains
bias, comparator supplies, enabled columns and the digital clock. Physical
interfaces, real driver/DAC/regulator losses, pads, CTS and routed extraction
are excluded. These synthetic-pilot estimates are not energy per acoustic
localisation, silent-mode consumption or power-gated wake-up measurements.

## Sizing and physical receiver checks

`sizing/summary.json` retains the output-size comparison and all ninety unique
m=1 process/temperature/input/load cases. All pass at TT/SS/FF/SF/FS and
-40/26.85/125 C with 5/50/200 fF added load and a physical SKY130 HD inverter
receiver. Separate loaded sixteen-column replays compare m=10 and m=1 at TT,
and stress m=1 at SF/-40 C with 200 fF per output. All 256 decisions pass in
each replay. These receiver loads are not inserted into the operational pilot.

`sizing/paper_scan2p5/` retains the separate 48 us characterization boundary;
its rail-only energy excludes ideal-driver work and ASIC allocation. Both
5 ns and 2.5 ns scans pass. The original source snapshots and complete decks
identify the circuit used by each comparison; corrected source-at-creation
metadata is explicit for runs spanning the authorized baseline update.

The exploratory layout checks use eight MOS devices per comparator, 128 in
the sixteen-comparator bank and 1,312 in the placed analogue assembly. Only
the comparator and bare array pass the stated installed Magic/Netgen checks.
Their roomy placement, candidate physical passives and incomplete assembly
routing do not establish optimized macro area or full-system compactness.

## Reproduction and provenance

Run `python3 verification/spice/readout_50mhz/check_saved.py --evidence-dir
results/spice/sky130_8x16/readout_m1_20261214 --check-current-sources` from the EDF root for saved-data
checks. EDA reproduction is described in the current verification README.
The sizing runners are under verification/spice/readout_sizing/.
All new exploratory runs go under ignored build/ first.

Compressed arrays retain every original timestamp and selected voltage/energy
channel without thinning. The execution sources, full test decks, model
snapshots, tool versions and external PDK/library hashes are retained. The
full foundry transistor models stay external. `promotion_manifest.json` hashes
the retained files. The unchanged logical acoustic and Simscape results retain
their independent 2 December 2026 provenance.
