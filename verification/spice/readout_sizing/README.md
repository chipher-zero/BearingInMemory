# M6/M7 output-stage sizing validation

This experiment changes only the parallel multiplicities of M6 and M7. It
retains W/L, the 220 kohm bias resistor, 50 fF compensation, continuously
powered comparators, held 0.5 V read bias and the 50 MHz read schedule.
New runs write under ignored build/; accepted historical results are preserved.

Run inside the installed isolated EDA container, for example:

```sh
hardware/analog/sky130_8x16/run_eda.sh python3 /foss/designs/verification/spice/readout_sizing/run.py isolated --out /foss/designs/build/sizing_new/isolated
hardware/analog/sky130_8x16/run_eda.sh python3 /foss/designs/verification/spice/readout_sizing/run.py array --out /foss/designs/build/sizing_new/array --multiplicities 1 --loads 50 --step-ns 10
```

The isolated sweep compares m=1,2,3,5,10, input steps 2--38 and 2--250 mV
against a 20 mV reference, and 5/50/200 fF added output capacitance. Each
comparator drives an actual SKY130 HD inv_1 input; the inverter output has a
5 fF load. Raw outputs must reach 0.18/1.62 V and remain valid until the next
input reversal, and the physical receiver must resolve the inverted decision.
Mean power includes that receiver, over exactly 2--6 us.

For array mode, a retained 50 MHz fixture supplies the exact RTL commands and
initial cell states. Each of sixteen columns gets the physical receiver and
specified additional capacitance. The original E/I mapping and raw SENSE
voltage checks are retained; the physical receiver must also resolve throughout
the +/-10 ns aperture and through row deselection. Maximum ReRAM state drift
must remain below 1e-4 nm. Array power includes all sixteen comparators and
receivers over the first row selection through the final deselection; it is
not a full-system energy estimate.

`--corner` accepts tt/ss/ff/sf/fs, `--temperature` is in degrees C, and
`--step-ns` sets the maximum transient timestep. `--fixture` selects a retained
fixture stem from the original 50 MHz evidence. Use an independent output
directory for every configuration.

`characterise.py isolated` and `characterise.py scan` separately reproduce the
paper's original boundaries at m=1: a standalone 50 fF output load without a
physical receiver, and the eight-row scan with exact [4,52] us rail-energy
integration. These values must not be mixed with the added-receiver tests.

The circuit remains a schematic-level model. These tests do not establish
mismatch/noise yield, extracted routing capacitance, a complete physical voltage
interface or tapeout readiness. Reducing output multiplicity changes device
area; a transistor count or sum of W*L is not a finished comparator macro area.

The m=1 implementation was adopted after the loaded nominal and SF/-40 C
array checks passed. Historical m=10 decks and measurements remain in their
original accepted result bundles. Current m=1 fixture and operational-energy
results are promoted separately; no historical metrics are overwritten.
