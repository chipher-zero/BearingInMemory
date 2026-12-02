# Adopted 50 MHz inference evidence - 2 December 2026

The current paper and production RTL use a 20 ns grid and a 6.04 us minimum
service interval. Historical datasets elsewhere retain their original conditions.
These are fresh executions, with no weight or neurone-parameter retuning.

- `logical_rtl_short.json` and `network_0..2.csv`: actual GHDL/Python agreement,
  190/259/304 reads; OL/OR counts 8/6, 0/15 and 11/6.
- `logical_rtl_long.json`: three complete 250 ms packets plus 10 ms drain;
  30,386/29,277/29,962 reads, exact states and timings, no event loss.
- `closed_loop_results.json`: actual VHDL/dynamic Simscape, 16 reads and
  256 decisions, peak pending three, last consume 117.450 us, clean drain.
- `broadband/`: full 64-trial x eight-condition x 181-angle logical response,
  separate 32-trial reference schedules; 2,952,036,250 total reads,
  peak pending 135/256 and maximum waiting time 815.24 us.
- `frequency/`: 67 frequencies x four conditions x 64 paired schedules x
  181 angles, all raw count/traffic checkpoints and stimulus metadata;
  94,156,848,700 reads, peak pending 166/256, maximum wait 997.38 us.
- `all_clock_equivalence.json`: all 10,000 native-pilot clocks agree with
  independent GHDL (150,032 individual signal checks).

Clocked read service retains 4 us activation, consumption at 3 us, 2 us
programmed break, continuously powered comparators and held 0.5 V bias.
Read-service times include handshake overhead. Strobes last 20 ns; neuronal
results take three clocks (60 ns); leakage remains every 312 us. The Simscape
harness uses 10 ns HDL sampling/max solver step, ode23t, RelTol 1e-5, AbsTol
1e-8, switches and nominal 1 us behavioural decisions. SLX sources are unchanged.

The acoustic arrays are fixed-weight logical simulations; they do not establish
complete acoustic electrical co-simulation or measured angle-error accuracy.
Raw nonlinear OL/OR and R-L response, variability and reversals remain the
metrics. Local straight-line slopes describe curves, not angular resolution.

Reproduce from the checkout root with the documented commands in verification/.
Exact executed source snapshots and schedules are retained here. Runtime paths
inside original manifests identify the isolated experiment, not required clone
locations. Large electrical/MAT/VCD traces remain in the local experiment archive.
