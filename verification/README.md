# Reproduction commands

Run from the repository root. Install Python dependencies from
[requirements-logical.txt](cosim/requirements-logical.txt); GHDL is required for
VHDL tests. New run outputs belong under ignored `build/`.

## Integrity, models and RTL

```sh
python3 tools/check_repository.py
python3 verification/cosim/check_model_structure.py
python3 hardware/analog/sky130_8x16/check_netlist.py
python3 hardware/rtl/diana_event/tb/check_model.py
python3 hardware/rtl/diana_event/tb/check_input_capture.py
python3 hardware/rtl/diana_crossbar/tb/check_read_path.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 hardware/rtl/diana_inference/tb/check_controller.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 hardware/rtl/diana_crossbar/tb/check_logical_inference.py
python3 -m unittest discover -s studies/diana/miniaturised -p 'test_*.py' -v
```

The production top uses external read timing at 50 MHz. The controller's
standalone fixed-timing mode is exercised separately by its unit tests.

## Acoustic sweeps

A small frequency check uses one retained schedule, four conditions and 19 angles:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 verification/cosim/check_frequency_gaussian.py --output build/frequency_smoke --frequencies 220 --trials 1 --angle-step 10 --workers 1
```

Full broadband and frequency sweeps:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 verification/cosim/check_bearing_logical.py --full --output build/broadband --workers 6
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 verification/cosim/check_frequency_gaussian.py --output build/frequency --workers 6
```

Each output directory must be new. Choose workers for available host resources.
See the [broadband protocol](../results/inference/clock50_20261202/broadband/README.md)
and [frequency protocol](../results/inference/clock50_20261202/frequency/README.md)
for array schemas and reanalysis. Acoustic evaluation uses fixed selected
weights with dynamic neuronal states, leakage, queues, arbitration and feedback.

## Configuration selection

```sh
python3 studies/diana/original_optimisation/reproduce.py --verify
python3 studies/diana/original_optimisation/reproduce.py --workers 6
```

[Selection methods and task instructions](../studies/diana/original_optimisation/README.md)
specify inputs, bounds, seeds and reference comparisons.

## Electrical integration and energy

- [VHDL/Simscape](cosim/README.md): MATLAB, Simulink, Simscape, Simscape Electrical,
  HDL Verifier and Vivado; all-cell scan and 200 µs dynamic feedback pilot.
- [Native SPICE/ASIC](spice/readout_50mhz/README.md): IIC-OSIC-TOOLS, external SKY130B
  PDK, ngspice, GHDL/Yosys, Verilator and OpenROAD; 50 MHz feedback/energy pilot
  and five read fixtures.
- [Readout characterisation](spice/readout_characterisation/README.md): nominal
  eight-row scan and isolated comparator TT/SS/FF tests.

Saved electrical data can be checked with Python/NumPy alone:

```sh
python3 verification/spice/readout_50mhz/check_saved.py
python3 verification/spice/readout_characterisation/check_saved.py
```
