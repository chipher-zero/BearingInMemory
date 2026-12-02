# DIANA numerical methods

- [Configuration selection](original_optimisation/README.md): two-stage
  routing/parameter search with exact inputs and reference results.
- `miniaturised/engine.py`: six-bit membrane/eight-bit LFSR event engine;
  `test_model.py` checks bounded arithmetic against reference operations.
- `miniaturised/protocol.json`: selected waveform, parameter and seed schedules.
- `lfsr_width/engine_8bit.py`: eight-bit LFSR recurrence and scheduler utilities.
- `identical_neurones/model.py`: reference state operations used by RTL tests.
- `ternary_six/`: encoder and supporting numerical libraries imported by
  the [acoustic runners](../../verification/README.md).

Run the acoustic evaluation through `verification/cosim/`, using its explicit
50 MHz timing. Run numerical selection through its dedicated launcher; source
files in the selection package are checksummed inputs, not in-place run targets.
