# Acoustic localisation application

The current proof of concept uses ten DIANA neurones and an 8 × 16 ReRAM
weight map. Auditory encoder events drive two input neurones; their spikes
and six interneurone spike streams request crossbar reads. All sixteen
columns are read in parallel and provide eight live E/I pairs, including
the two output neurones. Internal feedback uses the same event queue.

Physical source rows are aL, N1, N2, N3, N6, N5, N4, aR. Destination pairs
are OL, N1, N2, N3, N6, N5, N4, OR, with E then I in each pair. The
[selected matrix](../../models/simscape/sky130_localisation_matrix.json)
records the exact binary encoding and initial states.

The software auditory encoder emits one binary event at each positive-going
zero crossing and then every 12.5 us while the waveform remains positive.
Events are quantized to the 50 MHz system clock (20 ns grid) for RTL comparisons. This
is an acoustic waveform model, not measured microphone capture hardware.
The stimuli use 0.225 m channel spacing and 343 m/s propagation speed.

The output characterization is the raw OL/OR activity and nonlinear R-L
response versus signed source angle, including trial variability, saturation
and reversals. The one-degree stimulus sweep does not establish one-degree
resolution. An eventual nonlinear angle decoder would need its own separate
calibration/test protocol; no linear-fit angle-error score is used here.

- [Current acoustic results](../../results/inference/logical_bearing_full/balance.png)
- [Current verification commands and scopes](../../verification/README.md)
- [Read operation and live delivery contract](../../docs/CROSSBAR_OPERATION_CONTRACT.md)
- [Earlier DIANA design studies](../../studies/diana/README.md)

The present implementation and integration work belongs in EDF. The sibling
CBRAM_Crossbar remains a historical hardware reference. MCU/product integration
is deferred; physical read interfaces and measured-audio validation remain open.
