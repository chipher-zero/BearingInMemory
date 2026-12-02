# 1.8 V readout characterisation

The continuously powered comparator uses SKY130B 01v8 devices, 1 µm channel
lengths, 50 fF compensation and a 220 kohm bias resistor. Routing uses 3.3 V;
read bias stays at 0.5 V. There is no output latch or power gating.

## Nominal eight-row scan

Each row is selected for 4 µs, consumed after 3 µs and followed by a 2 µs
break. Source edges are 100 ns and external driver filters are 1 µs. TT,
26.85 °C, direct 38-LRS/90-HRS initialisation and all eight rows are used.
Integration covers 4–52 µs, including breaks: amplifier-bank energy 46.9778 nJ
(0.978705 mW) and all-analogue-rail energy 179.8295 nJ (3.746448 mW).
Ideal-driver output work and digital energy are excluded.

All 128 decisions pass 10%/90% supply-relative limits at consume ±5 ns and
remain valid through deselection. Latest all-column readiness is 647.893924 ns.
The 5 ns and 2.5 ns maximum-step decks, logs and row summaries are supplied.
Halving the step changes readiness by at most 0.051 ns and rail power by 0.007%.
`array/readout_trace.npz` retains selected numerical waveform channels without
changing their values; `trace_manifest.json` gives the compressed trace hash.

## Isolated comparator

A 20 mV reference and 2–38 mV input steps with 1 ns edges, 2 µs high/low
intervals and 50 fF load give TT rising/falling validity delays of 594/358 ns.
Validity is the last 90% high or 10% low crossing that remains valid until
input reversal. TT/SS/FF tests at 26.85 °C resolve both levels.
Additional 5 fF loads and 2–250 mV steps are explicit fixture cases.
The per-corner JSON files retain only the reported comparator's numerical
records. TT 0.5/0.25 ns step summaries support the isolated timestep check.

[Reproduction commands](../../../../verification/spice/readout_characterisation/README.md)
write to ignored build/. Foundry transistor models remain external. These
schematic tests do not establish mismatch/noise yield, programming-voltage
isolation, routed-layout performance or physical output interfacing.
