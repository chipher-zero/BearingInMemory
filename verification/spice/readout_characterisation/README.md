# Reproduce readout characterisation

The supplied fixtures contain the reported 1.8 V / 50 fF comparator only.
The array scan and operational feedback pilot have different energy boundaries.
Run from the repository root:

```sh
python3 verification/spice/readout_characterisation/check_saved.py
hardware/analog/sky130_8x16/run_eda.sh python3 /foss/designs/verification/spice/readout_characterisation/reproduce.py
```

The first command requires Python/NumPy. It checks all 128 scan decisions,
384 aperture voltage checks, readiness and exact-boundary rail integration
from the supplied compressed trace, plus valid isolated outputs at TT/SS/FF.

The second requires the IIC-OSIC image, external SKY130B PDK and ngspice.
It replays the two array timestep fixtures and three isolated comparator
corner fixtures. Only include/output paths are adapted. Results, decks,
logs and traces go to a new `build/readout_characterisation/` directory.
Use `--name NAME` for another fresh directory or `--only isolated` / `--only array`.
The runner refuses to overwrite an existing directory.

[Saved data and measurement definitions](../../../results/spice/sky130_8x16/readout_characterisation/README.md).
