# EDF localisation RTL

The [event-driven DIANA neurone](diana_event/README.md) implements the selected
28 October 2026 stochastic software configuration. Sources and verification
are maintained in this EDF repository.

- `diana_event/diana_event_neuron.vhd`: binary E/I core with an explicit
  8-bit `lfsr_reg` by default, a six-bit membrane, independent event/leak
  enables and delayed result flags. A 16-bit LFSR mode reproduces the old study.
- `diana_event/diana_leak_timer.vhd`: periodic leak clock enable.
- `diana_event/diana_localisation_bank.vhd`: ten neurones, selected role
  thresholds, logical seeds and physical column mapping.
- `diana_event/tb/`: cycle-by-cycle Python-reference/GHDL checks.
- [diana_inference](diana_inference/README.md): event capture, FIFO/tie
  arbitration, settled row reads and a complete controller/neurone wrapper.
  The programmed matrix remains external.
- [diana_crossbar](diana_crossbar/README.md): physical-read request/window/
  completion handshake, held read bias and all-off row breaks, with a
  complete production inference top and timed logical/Simscape test adapters.

Run from EDF:

```bash
python3 hardware/rtl/diana_event/tb/check_model.py
```

There were no older VHDL, Verilog or SystemVerilog neurone source files in EDF
to relocate. The former HDL directory's generated Vivado/XSim files are already
archived in `build/legacy/hdl/DIANA/`, as recorded by the repository guide.
Those recovery files remain intact and are not used by the new build.
