# Repository guide

[README.md](../README.md) introduces the implementation and saved evidence.
[Verification](../verification/README.md) lists reproduction commands and tool
requirements. [Claims and evidence](CLAIMS_AND_EVIDENCE.md) records the scope of
each result.

- `hardware/`: synthesizable VHDL, tests, xschem/SPICE hierarchy and audits.
- `models/`: source SLX models, selected matrix and model construction tools.
- `verification/`: logical acoustic evaluation and VHDL/Simscape integration.
- `results/`: accepted compact evidence, raw acoustic trial counts and figures.
- `reports/`: preserved engineering report.
- `studies/`: DIANA selection/width studies, protocols and supporting data.
- `applications/`: acoustic encoder and physical row/column mapping context.
- `docs/`: operation contract, objectives, evidence index and snapshot provenance.
- `tools/`: checksum and local-link audit.

Run `python3 tools/check_repository.py` to check the exported snapshot and
retained evidence. Fresh simulation output belongs under ignored `build/`.
Preserve accepted measurements and source models; promote new evidence after
review. Original result manifests and logs retain their run-time paths and
versions, including old EDF directory names. They are provenance records;
current executable commands live in the verification guide.

## Current 50 MHz evidence

The adopted datasets are versioned under results/inference/clock50_20261202/
and results/spice/sky130_8x16/readout_50mhz_20261202/. Current runners use the
50 MHz clock; older accepted files keep their original conditions. Large raw
MAT/VCD files remain external; all logical count arrays and selected native
channels/checkpoints are included for independent inspection and reanalysis.
