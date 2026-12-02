# Adopted 50 MHz / 1.8 V native readout evidence

Fresh 200 us live ngspice/Verilator feedback pilot and placed SKY130B HD ASIC
Liberty/VCD estimate. Readout: 1.8 V, 50 fF; routing: 3.3 V; held read bias:
0.5 V. Six 20 ns strobes per ear, 12.5 us spacing, 100 ns reset, 16 reads.
No clock gating, SRAM macro, comparator power gating or output latch is assumed.

| Window | Analogue (nJ) | ASIC allocation (nJ) | Combined (nJ) |
| --- | ---: | ---: | ---: |
| Mean 4 us active row | 11.42 | 21.59 | 33.01 |
| Mean 6.04 us complete slot | 23.29 | 32.60 | 55.89 |
| Complete-slot increment above matching idle | 16.07 | 0.04 | 16.11 |
| Active 200 us pilot | 516.80 | 1079.47 | 1596.27 |
| Biased-idle 200 us reference | 259.66 | 1078.18 | 1337.84 |

Combined mean active/idle power: 7.981/6.689 mW. Digital active/idle power:
5.397/5.391 mW. All 26,369 cell pins are annotated. Placed setup/hold slack:
+9.6129/+0.1371 ns, 20 ns ideal clock, 0.2 ns setup uncertainty and zero
external I/O budgets. No CTS or routed signoff is claimed.

Analogue integration includes both rails and all 34 ideal driver output ports;
comparator work is included in rail work. ASIC window energy is mean workload
power times duration. Idle retains bias, columns, powered comparators and clock.
Physical drivers, level shifters, regulators, pads, CTS, routed extraction and
delay-dependent glitches are excluded. This synthetic pilot is not energy per
complete acoustic localisation. Non-volatile weights can support future normally-
off episodes; wake and volatile-state restoration overhead remain unmeasured.

`active/energy_channels.npz` and `idle/energy_channels.npz` retain all original
probe columns at every timestamp as numeric doubles. `read_fixtures/` retains
all selected waveform channels and exact five fixture decks/results/logs:
1,280 correct decisions, minimum input margin 17.958252 mV and worst readiness
0.782991 us. The receiving aperture is consume +/-10 ns, through deselection.
An independent 10 ns maximum-step replay changes energy by -0.007046% over
20--130 us versus the live 20 ns run; the refined trace is compressed intact.

The placed Verilog/ODB checkpoints are compressed losslessly. Source and PDK
hashes identify the actual run; foundry model files are external and unbundled.
Use `python3 verification/spice/readout_50mhz/check_saved.py` from the checkout
root for saved-voltage, energy, checkpoint and provenance checks. Full EDA
reproduction is described in verification/spice/readout_50mhz/README.md.
