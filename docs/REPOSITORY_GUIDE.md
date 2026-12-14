# Repository map

| Location | Reproduction role |
| --- | --- |
| [hardware/rtl](../hardware/rtl/README.md) | Synthesizable neurones, queue, read sequencer and GHDL checks |
| [hardware/analog](../hardware/analog/sky130_8x16/README.md) | SKY130B schematic, netlist and electrical fixtures |
| [models/simscape](../models/simscape/README.md) | Dynamic ReRAM plant, referenced models and physical matrix |
| [verification](../verification/README.md) | Commands and tool requirements |
| [results/inference](../results/inference/README.md) | Raw acoustic counts, seed schedules and RTL/plant checks |
| [results/spice](../results/spice/sky130_8x16/README.md) | Readout traces, energy, circuit fixtures and ASIC checkpoint |
| [studies](../studies/README.md) | Numerical selection and logical simulation libraries |
| [applications](../applications/acoustic_localisation/README.md) | Acoustic encoding and mapping |
| `tools/` | File-integrity and documentation audits |
| `build/` | New run outputs and caches; ignored by Git |

Use [the result-to-command map](CLAIMS_AND_EVIDENCE.md) to locate a paper result.
[File checksums](reproduction_manifest.json) identify the distributed inputs,
code and evidence. Dataset manifests additionally retain execution settings,
source hashes and tool versions. Paths embedded in an executed deck are adapted
by the reproduction runner; they are not required installation locations.

## Current m=1 circuit — 14 December 2026

The active wired schematic and SPICE implementation use m=1 for all eight
comparator MOS instances. Six SVG exports are indexed in
[the schematic guide](../reports/schematics_m1_20261214/README.md). Their source
and export hashes are retained. The [m=1 native bundle](../results/spice/sky130_8x16/readout_m1_20261214/README.md)
contains fresh fixture, receiver-load, feedback, activity and energy evidence.
The current native checker and reproduction setup default to this bundle.
Older dated m=10 data remain historical evidence with unchanged bytes.

Exploratory compact-layout generators are supplied for review; routing,
physical interfaces, silence on/off circuitry, PEX and signoff are incomplete.
No private manuscript, personal notes, installed PDK, local build caches or
provisional FF/SRAM energy estimates are included. The source update was
copied from EDF working files based on commit 24f5478, with file hashes in
reproduction_manifest.json.
