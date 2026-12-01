# Current baseline read verification

Five 16-read fixtures check all sixteen live column decisions, using the
adopted 1.8 V / 50 fF comparator and 3.3 V routing. `sources.json` records
source trace hashes, exact channel selection and full numerical results.
`trace_channels.npz` retains every saved timestamp for the plotted channels.
Programmed-state fixtures reconstruct previously simulated filament states;
the checkerboard and localisation fixtures are initialized directly.

Replot with `python3 plot.py` (NumPy/Matplotlib). The script rechecks all 1,280
decisions, receiving apertures, continuous validity, margins and readiness
against the saved fixture records before drawing. The result is a standalone
scientific figure; no manuscript source is distributed here.
