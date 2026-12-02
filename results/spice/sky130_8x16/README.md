Current paper/production evidence: [adopted 50 MHz configuration](readout_50mhz_20261202/README.md).
Earlier dated evidence below retains its historical execution conditions.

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

## Current 1.8 V baseline — 1 December 2026

The [adopted readout and operational energy](readout_baseline_20261201/README.md)
use 01v8 comparator devices at 1.8 V with 50 fF compensation. Array routing
and selectors remain at 3.3 V; the read bias stays at 0.5 V between reads.
Fresh five-fixture read traces and the native feedback energy pilot characterise
this circuit. The dated measurements above are historical 3.3 V readout evidence.

The earlier [operational energy pilot](inference_energy_20261201/README.md) and
[device-selection experiment](readout_1v8_20261201/README.md) remain available for
provenance. Their measurements have not been relabelled as current results.
