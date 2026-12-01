# Current objectives

As of 2 November 2026, EDF's immediate objective is a documented simulation
proof of concept for acoustic bearing inference using DIANA neurones and a
ReRAM crossbar, followed by paper preparation. MCU/end-product integration is
out of scope. The earlier oscillator-based ISCAS submission is a separate work.

## Established implementation and evidence

- Ten event-driven neurones, selected physical weight map, six-bit membranes
  and eight-bit LFSRs; separate event integration and stochastic leakage.
- Queued source spikes, internal feedback and a READ_ROW handshake with exactly
  one qualified consumption; shared 0.5 V bias retained between reads.
- Wired SKY130 8 × 16 transistor hierarchy and SPICE operation/read timing checks.
- A dynamic-cell Simscape plant, all-cell readback, a bounded actual VHDL/
  electrical closed loop and exact timed logical RTL/Python trace comparisons.
- Full logical acoustic response sweep with the new service profile, raw
  nonlinear OL/OR and R-L curves, variability and queue accounting.

See [claims and evidence](CLAIMS_AND_EVIDENCE.md) for
exact results and limits. Logical and electrical results remain separate;
fixed-weight acoustic simulation is not a full acoustic electrical co-simulation.

## Work toward the paper

1. Fix the intended bearing claim and interval. Show the nonlinear response,
   saturation/reversals and trial variation; do not use a straight-line
   decoder's angle-error score or infer resolution from sweep step size.
2. Write architecture and methods from the current implementation and recorded
   stimulus/seed/timing/model boundaries.
3. Choose the result panels and necessary additional experiments for the claim.
   Any nonlinear decoder needs a separate calibration/test protocol.
4. Retain the measured 1.8 V readout baseline and explicit energy boundary.
   The 200 us native-feedback pilot supplies an operational pre-route estimate;
   complete acoustic-workload and wake-up energy remain separate measurements.
5. Conduct a primary-source literature review before novelty positioning,
   then choose a venue and convert the scaffold to its manuscript format.

## Physical work remaining

The real bias/DAC drivers, comparator-to-RTL voltage-domain interface,
programming/erase executor/arbitration, measured-audio input and physical
implementation/signoff need further work. No current result establishes a
fabricated prototype, statistical circuit yield or tapeout readiness.

Keep source, evidence and publication material traceable using the
[repository guide](REPOSITORY_GUIDE.md), [operation contract](CROSSBAR_OPERATION_CONTRACT.md)
and [verification commands](../verification/README.md). Other repositories and
independent Overleaf histories must remain intact.
