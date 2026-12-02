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
  and arbiter, with the read handshake.
- `tb/check_read_path.py`: reproducible simulation and synthesis checks.
- `../../analog/sky130_8x16/verify_rtl_read.py`: replay of actual VHDL-generated
  controls through the existing native transistor-level array hierarchy.

The physical array, bias buffer/gate, voltage-domain interfaces and any DAC
remain external. The top-level VHDL is synthesizable digital control, not a
replacement for those analogue circuits.

## Who tells the neurones to consume?

The inference controller requests a read, waits for the sequencer's valid window,
issues `column_valid` once and waits for completion. `EXTERNAL_READ_TIMING=true`
is selected by the production top. Capture, oldest-first ordering, round-robin
tie resolution and feedback remain active throughout service.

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

The profile is checked with 1 us driver filters, 100 ns command slews,
dynamic ReRAM states and continuous comparators. It is a schematic-level
operating profile, not a minimum-delay or process-yield claim.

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

## Verification

The production top uses the physical read handshake. The separate fixed-timing
controller mode supports digital unit tests. Use the top-level crossbar entity
for electrical integration. Results are in `results/inference/clock50_20261202/`
and `results/spice/sky130_8x16/readout_50mhz_20261202/`.

Run from the EDF root:

```bash
python3 hardware/rtl/diana_crossbar/tb/check_read_path.py
hardware/analog/sky130_8x16/run_eda.sh python3 verify_rtl_read.py
hardware/analog/sky130_8x16/run_eda.sh python3 verify_rtl_read.py --fixture checker
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 hardware/rtl/diana_inference/tb/check_controller.py
```

Digital tests cover normal/opposite/repeated rows, backpressure, missing
acknowledgement, invalid/nonbinary sense, pause, overflow and reset during each
read phase. They check setup/active/break lengths, stable routes, exactly one
integration and safe completion. The [native fixtures](../../../results/spice/sky130_8x16/readout_50mhz_20261202/README.md)
report voltage margins, readiness and all 1,280 decisions for the same schedule.
