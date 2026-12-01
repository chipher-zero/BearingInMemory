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
