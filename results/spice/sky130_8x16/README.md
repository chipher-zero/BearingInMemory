Current native circuit: [m=1, 50 MHz readout](readout_m1_20261214/README.md).

# Native readout results

- [Operational 50 MHz pilot](readout_50mhz_20261202/README.md): live
  ngspice/Verilator feedback, five read fixtures, analogue/ASIC energy and timing.
- [Nominal characterisation](readout_characterisation/README.md): 48 µs
  eight-row scan, isolated 1.8 V comparator, TT/SS/FF and timestep checks.
- `programmed_matrix.results.json`: filament-state input for the programmed
  read fixture. It is not the selected acoustic connectivity matrix.

The [native workflow](../../../verification/spice/readout_50mhz/README.md)
and [characterisation workflow](../../../verification/spice/readout_characterisation/README.md)
write new results under ignored `build/`. The SKY130B PDK remains external.
