The current paper uses the [50 MHz inference evidence](inference/clock50_20261202/README.md)
and [50 MHz native readout evidence](spice/sky130_8x16/readout_50mhz_20261202/README.md).
Historical data retain their original conditions.

# Accepted results and provenance

This directory holds compact evidence suitable for inspection and paper
preparation. Large electrical traces, MAT files and compiled simulator libraries
remain in local build/. A fresh clone contains the compact files below.

| Directory | Contents | Interpretation |
| --- | --- | --- |
| [inference/](inference/README.md) | Dynamic plant scan, true VHDL/Simscape pilot, RTL/Python traces, full logical acoustic response | Distinct electrical and logical validation layers |
| [spice/sky130_8x16/](spice/sky130_8x16/README.md) | Five timed read fixtures, control trace, margins and programming checkpoint | Short native transistor-hierarchy simulations |
| [simscape/legacy_driver_readback/](simscape/legacy_driver_readback/) | Earlier saved switch/driver readback outputs | Historical development evidence |

The 2 November reorganisation preserves measured result files and SLX binaries
byte for byte. Original manifests/logs may name their pre-move locations.
[The snapshot record](../docs/PUBLIC_SNAPSHOT.md) and
[current integrity manifest](integrity.json) resolve those paths without
rewriting the original measurements or their provenance.

The paper's accepted claims are indexed in
[claims-and-evidence.md](../docs/CLAIMS_AND_EVIDENCE.md).
The raw response is nonlinear and includes reversals; current results do not
establish fine angular resolution or a fabricated-device demonstration.
