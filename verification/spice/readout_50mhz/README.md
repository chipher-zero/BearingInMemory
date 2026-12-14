# Reproduce the m=1, 50 MHz native pilot

Run from the checkout root. The PDK stays external/read-only. Source hash checks
reject a stale placed checkpoint. The fresh m=1 measurements are retained in
results/spice/sky130_8x16/readout_m1_20261214/. Earlier circuit/clock evidence is archived
separately and retains its original source conditions.

```sh
python3 verification/spice/readout_50mhz/check_saved.py --evidence-dir results/spice/sky130_8x16/readout_m1_20261214 --check-current-sources
hardware/analog/sky130_8x16/run_eda.sh python3 /foss/designs/verification/spice/readout_50mhz/setup.py --name readout_m1_reproduction --energy --fixtures
```

Use a new `--name` to retain previous outputs under ignored build/. Requires
the documented IIC-OSIC image, SKY130B PDK, ngspice, GHDL/Yosys, Verilator and
OpenROAD. The restored placed checkpoint is used in the live loop; original
placement and power Tcl/log files permit independent timing/power inspection.
All sources execute on a 50 MHz clock with 20 ns input strobes. The 4 us active
window and 6.04 us complete slot include the measured 50 MHz handshakes.
An optional `python3 build/NAME/refine_analogue.py` after the pilot reproduces
the independent 10 ns analogue refinement, followed by `analyse.py`.

The saved-data checker needs NumPy only. It checks hashes, compressed placed
checkpoints, 1,280 fixture decisions, all 768 pilot aperture voltage checks,
exact-boundary analogue integration and all row/slot energy windows.

The m=1 output-size comparison and physical receiver-load checks are reproduced
by the separate [sizing runners](../readout_sizing/README.md). Historical saved
waveforms can still be checked by supplying their evidence directory without
`--check-current-sources`. The unchanged digital placement checkpoint is reused
after RTL hash validation; both analogue pilot and full-pin ASIC power rerun.
