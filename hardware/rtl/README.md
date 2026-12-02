# DIANA inference RTL

- [Neurone bank](diana_event/README.md): six-bit membranes, eight-bit LFSRs,
  independent event/leak enables and three-clock result flags.
- [Inference controller](diana_inference/README.md): event capture, 256-entry
  queue, oldest-first service, round-robin ties and feedback.
- [Crossbar top](diana_crossbar/README.md): read request/window/completion
  handshake, held read bias and all-rows-off breaks.

The production top is `diana_crossbar/diana_crossbar_inference.vhd`, using
50 MHz. Connectivity stays in the external crossbar. Test-only matrix fixtures
are confined to verification. See [the test commands](../../verification/README.md)
and [operation contract](../../docs/CROSSBAR_OPERATION_CONTRACT.md).
