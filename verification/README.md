Current default is 50 MHz / 20 ns with a 6.04 us read-service interval.

# Reproduce and inspect

Run these commands from the BearingInMemory root. Source files remain in hardware/models;
accepted datasets remain in results/. Fresh run outputs go to ignored build/.

## Fast checks

```bash
python3 tools/check_repository.py
python3 verification/cosim/check_model_structure.py
python3 hardware/analog/sky130_8x16/check_netlist.py
python3 hardware/rtl/diana_crossbar/tb/check_read_path.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 hardware/rtl/diana_inference/tb/check_controller.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 hardware/rtl/diana_crossbar/tb/check_logical_inference.py
```

GHDL and the [logical Python dependencies](cosim/requirements-logical.txt) are
needed for the RTL/reference tests. The model topology and SPICE graph audits
need Python only. The independent neurone arithmetic/pipeline checks are:

```bash
python3 hardware/rtl/diana_event/tb/check_model.py
python3 -m unittest discover -s studies/diana/miniaturised -p 'test_*.py' -v
```

## Acoustic response

```bash
MPLCONFIGDIR=/tmp/edf-matplotlib OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 verification/cosim/check_bearing_logical.py
MPLCONFIGDIR=/tmp/edf-matplotlib OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 verification/cosim/check_bearing_logical.py --full --output build/verification/logical_bearing_full
```

The first is a coarse pilot. The second repeats the full retained schedules.
Both keep weights fixed and neurons/queue/leakage/feedback dynamic; they are
logical models. They produce raw OL/OR and R-L curves, trial variability and
traffic summaries, with no fitted angle-error metric.

## Electrical integration and GUI

[cosim/README.md](cosim/README.md) documents MATLAB/HDL Verifier/Vivado setup.
To reuse the committed plant and compile a fresh machine-specific HDL interface:

```bash
verification/cosim/run_cosim.sh prepare-hdl
verification/cosim/run_cosim.sh open
```

`prepare` also regenerates the derived SLX plant; it is not needed just to
relocate or inspect the saved model. New caches/harnesses use
`build/verification/cosim/`, leaving previous local runs intact.

`plant` scans all 128 bits. `smoke` runs the 200 us actual VHDL/Simscape pilot,
with a default 900-second simulation timeout. The saved accepted pilot took
485 seconds on the development machine. Neither a smoke run nor a timeout
should be confused with full acoustic electrical co-simulation.

For xschem inspection and SPICE checks, use
[hardware/analog/sky130_8x16/README.md](../hardware/analog/sky130_8x16/README.md).
Its PDK stays external and read-only in the EDA launcher.

## Gaussian-band frequency sweep

See the [protocol and reproduction commands](../results/inference/clock50_20261202/frequency/README.md). The runnable sources are `cosim/check_frequency_gaussian.py` and `cosim/summarise_frequency_gaussian.py`; the saved run can be reanalysed without repeating the simulation.

## Native low-voltage readout comparison

The [portable runners and saved-data checker](spice/readout_low_voltage/README.md) reproduce the read-only 1.8 V comparison. Retained compressed traces support exact rail-energy integration and all voltage/readiness checks without SPICE. The [operational ASIC/analogue pilot](../results/spice/sky130_8x16/inference_energy_20261201/README.md) has a separate workload and power boundary.

## Adopted 1.8 V readout

See the [current baseline runner](spice/readout_50mhz/README.md) and [accepted evidence](../results/spice/sky130_8x16/readout_50mhz_20261202/README.md). Historical comparison inputs are frozen separately.
