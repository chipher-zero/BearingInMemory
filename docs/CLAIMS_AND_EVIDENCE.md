# Results and reproduction

Run all commands from the repository root. Tool installation and full commands
are in the [verification guide](../verification/README.md).

| Paper result | Data | Reproduction entry point |
| --- | --- | --- |
| Selected connectivity and parameters | [Search inputs and reference selections](../studies/diana/original_optimisation/README.md) | `python3 studies/diana/original_optimisation/reproduce.py --workers 6` |
| Nonlinear broadband response and variability | [Raw counts and protocol](../results/inference/clock50_20261202/broadband/README.md) | `python3 verification/cosim/check_bearing_logical.py --full --output build/broadband --workers 6` |
| Frequency response | [67 count/traffic checkpoints](../results/inference/clock50_20261202/frequency/README.md) | `python3 verification/cosim/check_frequency_gaussian.py --output build/frequency --workers 6` |
| RTL/reference equivalence | [Short and long traces](../results/inference/clock50_20261202/README.md) | `python3 hardware/rtl/diana_crossbar/tb/check_logical_inference.py` |
| 128-bit plant scan and 200 µs electrical feedback | [Plant scan](../results/inference/plant_check.json), [closed-loop result](../results/inference/clock50_20261202/closed_loop_results.json) | [VHDL/Simscape workflow](../verification/cosim/README.md) |
| 1,280 SPICE decisions, read energy and ASIC estimate | [Operational pilot](../results/spice/sky130_8x16/readout_m1_20261214/README.md) | [Native workflow](../verification/spice/readout_50mhz/README.md) |
| Nominal scan energy/readiness and isolated comparator | [Current m=1 scan](../results/spice/sky130_8x16/readout_m1_20261214/README.md) | [Sizing and characterisation workflow](../verification/spice/readout_sizing/README.md) |

Acoustic results use fixed-weight logical simulation. The dynamic Simscape
plant and native SPICE fixtures establish bounded electrical checks, not a
full acoustic electrical sweep. Report raw OL/OR, OR−OL, variability and
reversals. Central slopes describe curves; no angle-decoder accuracy follows
from them. Energy boundaries and timing assumptions are stated with each
dataset. Layout/signoff, measured-audio operation and fabricated performance
are outside the demonstrated scope.

The active comparator baseline is m=1. Earlier dated m=10 data remain historical
evidence and are not the current circuit. [Current schematic exports](../reports/schematics_m1_20261214/README.md)
match the editable source. Full-system routing and silence control are unfinished.
