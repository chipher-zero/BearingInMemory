# Adopted 50 MHz broadband acoustic response

trial_counts.npz retains `test` (8 x 64 x 181 x 10) and `calibration`
(4 x 32 x 37 x 10). The last two logical neurones are OL and OR. Conditions
and angle values are in results.json; the shared schedules are in
../seed_schedules.json. The fresh run uses a 20 ns grid, 6.04 us service,
unchanged weights/neurone parameters and a 50--250 ms observation window.
All 2,952,036,250 reads are serviced, peak pending 135/256, max wait 815.24 us.
`paper_figures/` contains raw OL/OR, mean R-L and sample-SD bands with editable
plotting sources and portable original arrays. Local fits describe curves,
not angle error. Results are fixed-weight logical models, not electrical
co-simulation or measured acoustic localisation accuracy.
