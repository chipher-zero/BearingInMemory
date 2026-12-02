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
