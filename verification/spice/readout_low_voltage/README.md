> This runner reproduces the historical device-selection experiment from the
> frozen `historical_3v3/` source. The production baseline is now the selected
> 1.8 V / 50 fF circuit; see [current evidence](../../../results/spice/sky130_8x16/readout_baseline_20261201/README.md).

# Reproduce the low-voltage readout comparison

The [retained evidence](../../../results/spice/sky130_8x16/readout_1v8_20261201/README.md)
includes native-array results and compact waveform columns for both circuits.
Check all 128 decisions, all 384 voltage-aperture checks per variant,
continuous validity after readiness, and exact 48 us energy integration:

```sh
python3 verification/spice/readout_low_voltage/check_saved.py
```

This uses Python/NumPy only and writes its checks under ignored build/.

For new native-SPICE simulations, use the installed IIC-OSIC image and external
SKY130B PDK via `hardware/analog/sky130_8x16/run_eda.sh`. The following paths are
inside that container, where the checkout is mounted at `/foss/designs`:

```sh
hardware/analog/sky130_8x16/run_eda.sh python3 /foss/designs/verification/spice/readout_low_voltage/compare.py tt 0.5
hardware/analog/sky130_8x16/run_eda.sh python3 /foss/designs/verification/spice/readout_low_voltage/compare.py tt 0.25
hardware/analog/sky130_8x16/run_eda.sh python3 /foss/designs/verification/spice/readout_low_voltage/compare.py ss 0.5
hardware/analog/sky130_8x16/run_eda.sh python3 /foss/designs/verification/spice/readout_low_voltage/compare.py ff 0.5
hardware/analog/sky130_8x16/run_eda.sh python3 /foss/designs/verification/spice/readout_low_voltage/array_compare.py hv33 5
hardware/analog/sky130_8x16/run_eda.sh python3 /foss/designs/verification/spice/readout_low_voltage/array_compare.py hv33 2.5
hardware/analog/sky130_8x16/run_eda.sh python3 /foss/designs/verification/spice/readout_low_voltage/array_compare.py lv18_cc50 5
hardware/analog/sky130_8x16/run_eda.sh python3 /foss/designs/verification/spice/readout_low_voltage/array_compare.py lv18_cc50 2.5
hardware/analog/sky130_8x16/run_eda.sh python3 /foss/designs/verification/spice/readout_low_voltage/summarise.py
```

New outputs go to `build/readout_low_voltage/`. For a different output location,
set `EDF_READOUT_OUTPUT` inside the container. Each rerun replaces its matching
generated output, so use a new directory when preserving a prior experiment.
Production schematic and RTL are not edited. New results should be reviewed
before any further evidence promotion.
