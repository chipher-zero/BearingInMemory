# Timed SKY130 read evidence — 2 November 2026

Five 16-read fixtures each check all sixteen columns: measured programmed
states at TT and SS/-40 C; initialized opposite-row checkerboards at TT and
FF/125 C; and the selected localisation matrix at TT. All 1,280 decisions pass.

The localisation fixture initializes 38 LRS and 90 HRS cells directly. Its
256 decisions have a minimum signed input margin of 17.965 mV. It does not
pulse-program those weights. The separate `programmed_matrix.results.json`
checkpoint comes from the earlier actual programming experiment.

`array_trace.csv` records actual RTL controls: held 0.5 V bias, 4 us row active,
3 us consumption, and a 2 us all-off break. Raw op-amp levels must be <=0.33 V
or >=2.97 V at consumption and through the remaining active interval.

The original four-case `verification_summary.json` and full
`evidence_manifest.json` predate the additional localisation fixture and are
preserved unchanged. Its separate `rtl_read_localisation_*.results.json`
completes the five-case set. The old compact manifest still verifies files by
basename; [results/integrity.json](../../integrity.json) covers their new paths.
Full decks/logs/large traces remain in local build/.

[Source and reproduction](../../../hardware/analog/sky130_8x16/README.md) ·
[Standalone report with schematics/energy](../../../reports/SKY130_8x16_SPICE_Verification.pdf)

## Operational-read extension — 1 December 2026

The separately promoted [inference energy pilot](inference_energy_20261201/README.md)
uses the operational 4 us row / 6.02 us slot schedule and combines native
analogue work with a pre-route SKY130B HD 1.8 V ASIC estimate. It preserves
the earlier operation-characterisation results above unchanged.

The [1.8 V read-only comparison](readout_1v8_20261201/README.md) retains the
native eight-row scans, exact-boundary rail energies, timestep refinement,
isolated TT/SS/FF checks and compact waveform data. With retuned compensation,
amplifier energy falls by 82.77%; all 128 decisions pass. This is separate
from both the reference 3.3 V schematic and the 200 us inference pilot.
