# Hardware implementation

- [RTL](rtl/README.md): the event-driven DIANA bank, queued inference controller
  and READ_ROW executor. Production VHDL contains no weight ROM.
- [SKY130 schematic](analog/sky130_8x16/README.md): wired xschem hierarchy,
  native SPICE netlist, behavioural devices and verification/report tools.

The RTL exposes command/profile selection and live sensed E/I inputs. It does
not implement the physical DAC/bias supply, pad/voltage-domain interface or
programming/erase command arbitration. The schematic has those ideal driver
models for electrical experiments; it is not a tapeout-ready macro.

Accepted compact results are in [results/](../results/README.md). Tests are
listed in [verification/](../verification/README.md); generated outputs belong
under build/.
