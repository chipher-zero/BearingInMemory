# Public source snapshot

Prepared 19 November 2026 from the EDF working tree at parent commit `814e14765b31193ecb2047d9631284da6a3b3784`.
Files were copied from the current working tree rather than reconstructed from
Git history. Source code, SLX models and retained measured result assets are
unchanged. Public entry documentation, navigation, ignore rules and the repository
audit were adapted; the evidence index was moved from the paper workspace.

Included: hardware, Simscape models, verification, accepted results, engineering
report, DIANA study source/protocols/data, application notes and operation contract.
The studies remain together because the current logical model imports their
reference engines and selected configurations.

Excluded: Git metadata/history, private manuscript submodule and other Overleaf
checkouts, paper drafts and planning files, bibliography/reference PDFs, personal
notes, assistant/editor settings, local build/temp files, oscillator archive and
internal migration/repair notes. No remote repository was created or published.
The root visual drafts are also outside this source/evidence snapshot.

`public_snapshot_manifest.json` records SHA-256 hashes of every exported file
except itself. `results/integrity.json` retains the original expected hashes
for the included immutable evidence. Original result manifests/logs retain old
runtime paths; these are historical provenance, not required checkout locations.

The existing `hardware/analog/sky130_8x16/LICENSE` is retained. No new license
has been applied to the rest of the work.

## Validation of the public copy

Passed: all snapshot checksums, 135 original retained asset hashes, 122 local
Markdown links, the 128-cell Simscape structure/array audits, xschem netlist
audit, digital read-path tests and synthesis, and all three timed logical
RTL/Python inference traces (191, 259 and 305 reads). The three reference trace
hashes match the accepted source results. A text credential-pattern scan found
no obvious credentials; no exported file exceeds 50 MiB.

Electrical simulations and the full acoustic sweep were not rerun for this
copy. Their accepted evidence is retained unchanged. Test-generated output is
excluded from the exported snapshot.

## Update — 24 November 2026

Added the self-contained original DIANA optimisation reproduction package from the working EDF tree. Its preserved engine and helper bytes match the historical selection hashes. The completed repeat recovers both original selections, protocols and response tables exactly. A separate full logical replay with current timing reproduces all 92,672 test and 4,736 calibration trials. Code, original warm-start inputs, reference outputs, execution logs and compact provenance are included; private manuscripts, agent transcripts and build caches remain excluded. Public navigation and this checksum index were updated. Existing accepted models and measurements remain unchanged. This folder remains a local source snapshot; no remote repository has been created or published.

## Update — 1 December 2026

Transferred the complete 30 November Gaussian-band frequency sweep underlying Figure 10: original checkpoints and per-frequency metadata, packed raw counts/traffic, protocols, summaries, interpretation, completion records, exact execution-source snapshots, runnable scripts and the standalone figure bundle. Shared dependency hashes match the execution protocol. Scientific data and source snapshots are unchanged; README links and the figure provenance manifest reference were adapted to the public layout. The unchanged EDF manifest is retained as `results/inference/logical_frequency_gaussian/source/edf_manifest.json`. No manuscript, private reference PDFs or unrelated build files were exported. This remains a local public-release snapshot with no configured Git remote.

Validation of this update: all 67 packed count and traffic arrays equal their
original checkpoints; statistics regenerated from all original checkpoints
match the original JSON and CSV byte-for-byte; the regenerated Figure 10 PNG
matches its saved export byte-for-byte. A fresh 220 Hz run with one trial,
four conditions and 19 angles (76 evaluations) reproduces the retained counts
and traffic exactly. The complete acoustic simulation was not rerun. Snapshot
checksums and repository links pass.

## Published energy update — 1 December 2026

Published the bounded operational-read energy evidence and the retuned 1.8 V read-only comparison in chipher-zero/BearingInMemory. Added original source/deck/log snapshots, nominal array scans, isolated TT/SS/FF summaries, timestep refinement, exact-boundary rail-energy summaries, compact waveform columns, transfer hashes and portable runners. The selected columns preserve original saved numerical values; full original trace hashes identify the archived runs. The production controller includes the timing-path repair used by the ASIC estimate, with original source and regression logs preserved in the operational bundle. Production analogue schematics and previously accepted measurements remain unchanged. No private manuscript, reference library, personal note or PDK model file was exported. New tests write to ignored build/. The snapshot checksum index records every added/changed file.

## Baseline adoption — 1 December 2026

Adopted the 1.8 V / 50 fF readout as production source, with an explicit VREAD
supply and corresponding Boolean-interface thresholds. The current native
feedback pilot uses the timing-corrected placed logic directly. Fresh five-fixture
read traces, active/idle energy, complete activity replay and independent timestep
refinement support the updated baseline findings. Retained 3.3 V measurements
remain historical evidence; they were not relabelled. The current read-verification
figure is regenerated from fresh voltages. Added compressed placed design
checkpoints and raw selected waveform channels for portable reproduction.
No private manuscript, personal notes or foundry model files are exported.

## Adopted 50 MHz source and evidence - 2 December 2026

The production RTL, testbenches, logical runners and generated Simscape harness
now use the validated 50 MHz schedule. Source SLX files, historical numerical
results and original optimisation inputs are unchanged. The new versioned
results retain fresh broadband and all 67 frequency checkpoints, selected native
voltage channels, energy windows, exact executed fixtures, source/PDK/tool
hashes, placed logic checkpoints and timing/power logs. Earlier data are history,
not relabelled as the new clock. Current public navigation reports only the
50 MHz case. The numerical clocks/timers and fresh counts match the paper.
No private manuscript/PDF, personal note, conversation transcript, installed
PDK model or compiled simulator library is exported. New runs use ignored build/.

The native setup restores the exact placed checkpoint only when production
RTL hashes match. Its saved-data checker reproduces 1,280 fixture decisions,
768 aperture checks and exact-boundary energy integration. Source/graph checks,
GHDL regressions, input capture and acoustic smoke checks are recorded in the
new promotion evidence. Updated hashes below describe the current public files.

The corresponding EDF source/evidence commit is `24f54783426eba4d734b086e1188ac6d3aa24655`.
