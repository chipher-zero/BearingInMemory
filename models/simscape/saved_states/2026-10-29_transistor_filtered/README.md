# Saved transistor version — 29 October 2026

Saved at the user's request before the last switch-selector attempt.

- All 128 actual NV_Memristor_SKY cells and SKY130 selector MOSFETs retained.
- Shared WL source supplies selected rows and the comparator reference divider.
- Read command: 0.5 V; gate high: 3.3 V.
- All 33 external Simulink-PS drive converters: first-order filtering, tau 1e-6 s.
- Actual-cell step test: requested 6 us; WL and selection commands step at 0.1 us.
- MATLAB R2025b, ode23t, relative tolerance 1e-5, absolute tolerance 1e-8, maximum step 1e-8 s.
- LRS initial filament 4.9 nm; initial and ambient temperatures 300 K.
- Result: repeated minimum-step warnings at about 1.00054495e-10 s, before the command step; 90 s simulation timeout. This run did not validate the read.
- The complete filtered array was not run, because this actual-cell test failed first.
- Earlier unfiltered static actual-cell reads completed for LRS/HRS and a disabled column, but the disabled-row test failed convergence. These are separate evidence.

The main transistor version is also retained at ../../SKY130_1T1R_DriverReady.slx.
This snapshot references ../../NV_Memristor_SKY.slx; add the models/simscape directory to the MATLAB path. Its device equations and delay blocks were not changed.
Full transient diagnostics are in build/sky130_driver_ready/filtered_read_verification.log.
The new switch variant must keep the actual ReRAM, not substitute fixed resistors.

A compressed copy of the complete filtered-run log is retained here as filtered_read_verification.log.gz.
