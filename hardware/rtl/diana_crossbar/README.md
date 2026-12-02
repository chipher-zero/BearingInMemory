# Crossbar READ_ROW VHDL

This implements the digital read-operation path for the 8 x 16 array. It keeps
weights in the external crossbar, all sixteen columns operating in parallel,
and the existing eight live E/I pairs feeding the neurones. No comparator
output latch, comparator power gating, MCU, write or erase executor is added.

## Files to inspect

- `crossbar_read_sequencer.vhd`: row timing and break-before-make isolation.
- `diana_crossbar_inference.vhd`: the top-level connection between that reader,
  the event controller and the ten-neurone bank.
- `../diana_inference/diana_inference_controller.vhd`: the existing event queue
  and arbiter, extended with an optional read handshake.
- `tb/check_read_path.py`: reproducible simulation and synthesis checks.
- `../../analog/sky130_8x16/verify_rtl_read.py`: replay of actual VHDL-generated
  controls through the existing native transistor-level array hierarchy.

The physical array, bias buffer/gate, voltage-domain interfaces and any DAC
remain external. The top-level VHDL is synthesizable digital control, not a
replacement for those analogue circuits.

## Who tells the neurones to consume?

The inference controller already did this with `column_valid`; that signal
and the neurone acceptance mechanism are retained. Previously the controller
counted 600 clocks, qualified one sample and released the logical row five
clocks later. That countdown did not execute the physical read operation.

The new top sets `EXTERNAL_READ_TIMING=true`. The same controller now requests
a read, waits for the sequencer's valid window, issues `column_valid` once,
and waits for operation completion. Queue capture, oldest-first ordering,
round-robin resolution of same-clock ties, repeated spikes and feedback mapping
retain their existing implementations.

```mermaid
flowchart LR
    S[Source spikes] --> Q[Inference controller: queue and arbitrate]
    Q -->|request + row| R[Read sequencer]
    R -->|route and bias commands| A[External 8 x 16 crossbar]
    A -->|live E/I| N[Neurone bank]
    R -->|valid window / done| Q
    Q -->|column_valid: one clock| N
    Q -->|consume acknowledgement| R
    N -->|feedback spikes| Q
```

`column_valid` is a clock enable, not a new clock. E/I inputs feed the neurone
bank directly. No separate register captures comparator outputs or copies
synaptic weights. The neurone's existing state registers update on the
qualified system-clock edge.

## One read, step by step

The DAC/read supply is configured to 0.5 V once when entering inference. It
stays there across successive reads and idle intervals. No per-spike DAC write
or DAC settling interval is required. The sequencer exposes a read-profile
request, not an SPI DAC implementation; DAC configuration and initial readiness
remain responsibilities of the external driver/interface.

1. A source spike enters the existing event queue. The controller selects its
   row and holds `read_request` until `read_request_ready` accepts it on a
   rising edge. Initial bias setup completes once before requests are accepted.
2. The sequencer asserts the accepted row's one-hot selector. The shared bias,
   forward polarity and all sixteen column routes stay fixed. The existing
   row mux connects this row to the bias and its cell selectors conduct.
3. Routing settles for `ROUTE_SETUP_CYCLES`, followed by the configured
   read-settling interval within `READ_WINDOW_CYCLES`.
4. The sequencer presents `read_window_valid`. The controller issues one
   `column_valid` and `read_consume` on the first eligible edge. Eight
   destination neurones consume their live E/I pairs together. Leaving the
   waiting-for-data state prevents a second integration in the same read.
5. Row selection remains unchanged for the rest of the read window. The
   permitted consumption window guarantees at least `MIN_HOLD_CYCLES` before
   row deselection, including the existing result/feedback pipeline allowance.
6. All row selectors are commanded off. The shared bias/reference and column
   enables remain steady. `ROW_BREAK_CYCLES` gives the filtered old selector
   time to turn off before any new row can be selected.
7. The sequencer pulses `operation_done` (`read_done` at the top). The
   controller can then dispatch the next queued row.

This is break-before-make row selection. Simply changing the one-hot bits on
one clock would not guarantee physical non-overlap with the existing 1 us
control filters. The sequencer deliberately includes an all-rows-off interval.
Neurone leakage continues independently on its existing 312 us grid.

## Selected initial timing

At 50 MHz (20 ns per clock), the top and reader default to:

| Phase | Clocks | Time |
| --- | ---: | ---: |
| Route setup after row selection | 100 | 2 us |
| Following read observation window | 100 | 2 us |
| Consumption within observation window | 50 | 1 us into that window |
| Minimum hold after latest permitted consume edge | 5 | 100 ns |
| All-rows-off break | 100 | 2 us |
| Initial shared-bias setup, once after reset recovery | 100 | 2 us |

The row is active for 4 us. Consumption occurs 3 us after acceptance, leaving
1 us before deselection. One phase counter is reused for all timed states. After the 2 us all-off break, completion occurs at
6 us. Controller/handshake overhead adds two clocks before the next accepted
row: back-to-back row acceptances are 6.04 us apart (about 165,563 reads/s).
Reset recovery and initial bias setup each take 2 us once at startup. These
are cycle counts; recalculate for a different clock or physical interface.

The previous PDF's 50 us read pulses/20 us setup were tested operating
conditions, not measured minimums. Its comparator wake-up measurements also
do not establish mux/selector settling. The new profile is checked with the
actual retained 1 us driver filters, 100 ns command slews, ReRAM states,
routing and continuous op-amp comparators. It is a schematic-level operating
profile, not a minimum-delay or process-yield claim. Programming/erase
specifications are unchanged.

Keeping the bias fixed avoids repeated charge/discharge transitions. Total
energy still depends on the real DAC/buffer's static current and event rate;
this RTL test does not provide a measured DAC energy saving.

## Hardware boundary

| Top-level port | Meaning |
| --- | --- |
| `bias_read_enable` | Requests the external 0.5 V read profile once after reset recovery; held high throughout inference/idle/breaks; not a supply or SPI transaction |
| `forward_select` | Fixed 1 for these forward reads |
| `array_row_select(7:0)` | Physical SL mask; one row during setup/read, all zero during the break |
| `array_column_enable(15:0)` | All columns enabled for ordinary inference |
| `sense_exc/inh(7:0)` | Live, electrically interfaced comparator decisions |
| `sense_valid` | Synchronous qualifier confirming the interface is usable at consumption |
| `column_valid` | Exactly one clock enable per successfully delivered inference read |
| `read_window_valid` | Sequencer's timing-qualified window, before acknowledgement |
| `read_done` | One-clock completion after row deselection and the all-off break |
| `active_row`, `dispatch_valid` | Logical controller diagnostics; not physical driver enables |
| `busy`, `pending_events`, `peak_pending` | Activity and queue diagnostics |
| `overflow`, `sense_error`, `read_fault` | Sticky run-invalidating faults, cleared by reset |

Physical row order remains aL, N1, N2, N3, N6, N5, N4, aR. Destination pairs
remain OL, N1, N2, N3, N6, N5, N4, OR. Columns `2*j` and `2*j+1` are E and I.

All digital inputs must be synchronous and meet setup/hold. Asynchronous spike
capture and comparator voltage-domain interfacing still require physical
implementation. Independently synchronizing E and I does not establish a
coherent pair; the complete interface must guarantee stable data at the
scheduled edge. `sense_valid` is not inferred by observing binary values.
The timed window assumes the characterized driver profile. No DAC-ready or
physical voltage detector is implemented; external setup must make the read
profile available before the first qualified read.

In SPICE, SL/EN/FORWARD use normalized 0/1 command representations before their
3.3 V driver models. `bias_read_enable=1` is translated into a 0.5 V WL command
by the verification harness and remains asserted between all reads. It must
never be connected as a physical 3.3 V read pulse. No new supply above the agreed 3.3 V ceiling is introduced.

## Reset, pause and failure handling

Reset immediately suppresses delivery and deasserts the read-profile request.
The reader retains any selected routes until `RESET_RECOVERY_CYCLES` after
reset release, then clears the rows and requests the read profile. All rows
remain off for `BIAS_SETUP_CYCLES` before requests are accepted. External
hardware must implement that reset/profile behaviour; it need not reprogram
the DAC if a separate profile gate is used. Reset aborts the operation without
a completion pulse, flushes the queue and resets neurones; it never erases
cells. This startup/reset sequence is not repeated for ordinary reads.

`service_enable=0` pauses new dispatches, while active operations and capture
continue. Queue overflow explicitly rejects the incoming capture group and
invalidates the run. An already-dispatched read still finishes safely. Pending
events remain available for inspection, so faulted `busy` can remain high.

A low or nonbinary `sense_valid` at the read window suppresses `column_valid`,
sets `sense_error`, and acknowledges the window so the reader can finish
deselection.
If no acknowledgement arrives by the final edge which leaves the required
hold time, the reader sets `read_fault`. It still deselects the row, finishes
the break and reports completion, but accepts no more operations until reset.
The bias remains at the read level with all rows off. No invalid
read is reported as a delivered event.

## Compatibility and verification limits

The existing two inference entities retain fixed timing by default:
`EXTERNAL_READ_TIMING=false`. Existing users can reproduce the old software
reference. Use `diana_crossbar_inference` for the new physical read handshake;
do not wire the legacy logical row enable directly to the analogue driver.

The adopted 50 MHz schedule has fresh full broadband and frequency sweeps,
three short RTL/Python traces and three 250 ms RTL/Python audits. Counts,
queue occupancy, read timing and energy are measured for that configuration;
older results retain their historical timing. Accepted current evidence is in
`results/inference/clock50_20261202/` and
`results/spice/sky130_8x16/readout_50mhz_20261202/`.
Open-loop SPICE replay validates electrical decisions for the recorded control
trace; it is not a closed-loop analogue/neurone co-simulation or tapeout signoff.

Run from the EDF root:

```bash
python3 hardware/rtl/diana_crossbar/tb/check_read_path.py
hardware/analog/sky130_8x16/run_eda.sh python3 verify_rtl_read.py
hardware/analog/sky130_8x16/run_eda.sh python3 verify_rtl_read.py --fixture checker
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 hardware/rtl/diana_inference/tb/check_controller.py
```

Digital tests cover normal/opposite/repeated rows, request and readiness
backpressure, missing acknowledgement, invalid/nonbinary sense, service pause,
overflow, reset in setup/read/break, and earliest/latest legal consume edges.
They check exact row-active/setup/break lengths, route stability, one-time
integration using the actual neurone RTL and safe completion. A complete top
check exercises auditory input -> source spike -> read -> live E/I -> OL spike.
The exported control trace reads all eight rows twice. GHDL also synthesizes
the reader and complete top, including the queue RAM.

Evidence is retained under `build/verification/read_path/`: VCD, CSV controls,
synthesis output and SPICE decks/logs/traces/results. Digital response fixtures are
explicitly test-only. The SPICE programmed-state fixture reconstructs per-row
filament values measured after actual programming in the previous report;
it does not claim to replay the programming operations or a saved full analogue
operating point. The separate checkerboard fixture tests opposite decisions
on consecutive rows. Behavioural ReRAM and ideal driver limitations remain.

The earlier pulsed-bias trial remains separately under `build/crossbar_read/`.
It is not the selected inference sequence. The final controls keep the read
bias/reference fixed and use the existing row muxes and NMOS selectors for
isolation, as requested during review.

## Measured checkpoint, 2 November 2026

All five held-bias SPICE replays passed, each checking 16 reads of 16 columns:

| Fixture | SKY130 corner / temperature | Correct decisions | Minimum input margin |
| --- | --- | ---: | ---: |
| Previously programmed row states | TT / 26.85 C | 256 / 256 | 17.962 mV |
| Opposite checkerboard rows | TT / 26.85 C | 256 / 256 | 17.976 mV |
| Previously programmed row states | SS / -40 C | 256 / 256 | 17.966 mV |
| Opposite checkerboard rows | FF / 125 C | 256 / 256 | 17.957 mV |
| Selected localisation initial states | TT / 26.85 C | 256 / 256 | 17.965 mV |

All use 3.3 V supply, 20 ns maximum SPICE step, 100 ns command slews and the
unchanged 1 us filters. Raw op-amp levels must be <=0.33 V or >=2.97 V with
the correct decision across a +/-5 ns consumption aperture and through the
remaining selected-row interval. The check also verifies digital decisions,
E/I mapping and signed BL-minus-reference margins. Maximum observed filament
change was 6.676e-7 nm at saved precision; this short-run model result does not
establish physical read-disturb endurance.

Nominal latest all-column raw validity was 0.767 us after row selection in
the programmed-state fixture, compared with the chosen 3 us consuming edge.
These saved-sample measurements do not establish minimum full-array timing or
statistical yield. The three process corners above are selected screens,
not a complete PVT/mismatch sweep.

Digital checks and synthesis passed, including the shared phase counter and
unchanged control-trace hash. The previous fixed-timing inference regressions
also passed (189 / 259 / 304 serviced reads in the three reference traces).
See `build/verification/read_path/verification_summary.json` and
`evidence_manifest.json` for measured results and file hashes. The inspected
waveform is `read_timing.png`; `read_path.vcd` contains the directed RTL trace.

The fifth fixture directly initializes the selected 38-LRS/90-HRS matrix;
it does not pulse-program it. Compact portable results and the control CSV
are versioned under `../../../results/spice/sky130_8x16/`.

The window comparisons use a counter starting at zero, so `>=N-1` makes valid
available before the Nth consuming edge. Both sequencer and controller observe
the acknowledgement on that same edge. The controller's transition from
`WAIT_READ` to `WAIT_COMPLETE` prevents another delivery; no extra E/I register
or delayed valid pipeline is inserted.

## Functional acoustic checks with this timing

`tb/check_logical_inference.py` runs the actual production read top with a
delayed test-only matrix fixture. Three complete acoustic traces service
190 / 259 / 304 reads and match the Python next-event engine exactly at every
dispatch, consume and spike. Membranes, LFSRs, feedback, row timing and drain
are checked too. Python uses 3020 ns from dispatch to consume and another
3020 ns to the next queued dispatch; row acceptance is one clock after dispatch.

The [co-simulation workspace](../../../verification/cosim/README.md) documents the
actual electrical plant harness and the full fixed-weight logical acoustic
response sweep. That sweep reports raw nonlinear OL/OR and R-L curves with
variability, without a fitted angle-error metric. Its electrical abstraction
and the separate SPICE timing evidence remain explicitly labelled.
