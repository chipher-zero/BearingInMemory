Current paper/production evidence: [adopted 50 MHz configuration](clock50_20261202/README.md).
Earlier dated evidence below retains its historical execution conditions.

# Inference evidence — 2 November 2026

| Files | Evidence |
| --- | --- |
| `structure_check.json` | 128 retained cells, initial-state/physical-map match and source preservation |
| `plant_check.json`, `plant_check.log` | All 128 bits and eight E/I mappings pass in the dynamic Simscape plant |
| `closed_loop_results.json`, `closed_loop.log` | Actual production VHDL and dynamic plant: 200 us, 16 reads, 256 checked bits, feedback and OL/OR spikes, queue drain |
| `logical_inference.json`, `network_0..2.csv` | Three complete RTL/Python traces: 191 / 259 / 305 reads |
| `logical_bearing_full/` | Full fixed-weight logical acoustic sweep: raw counts, nonlinear response plots, trial arrays and traffic |
| `hdl_build.log`, `preflight.json` | Tool compilation and licence/version observations |
| `manifest.json` | Original pre-reorganisation file hashes/paths; retained as historical provenance |

The dynamic pilot visits rows 0, 7, 3 and 4; the independent plant scan checks
all eight rows. The Simscape readout is behavioural with a 1 us decision
allowance, not a transistor op-amp. The full acoustic sweep uses a logical
fixed-weight plant; it is not a 250 ms SPICE or Simscape co-simulation.

Use the [current integrity manifest](../integrity.json) to verify relocated
files. Reproduction instructions are in [verification/](../../verification/README.md).

The [Gaussian-band frequency sweep](logical_frequency_gaussian/README.md) contains the complete 30 November 2026 run underlying Figure 10, including original checkpoints, compact arrays and plotting sources.
