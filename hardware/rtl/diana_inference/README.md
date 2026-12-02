# Event-driven inference controller

**2 November 2026:** the new `../diana_crossbar/diana_crossbar_inference.vhd`
top connects this controller to a physical-read command sequencer. Its
`EXTERNAL_READ_TIMING=true` mode waits for request acceptance, a valid read
window and safe completion; this controller still owns the one-clock
`column_valid` pulse. See `../diana_crossbar/README.md` for the new timing,
ports and verification. The fixed timing described below remains the default
(`EXTERNAL_READ_TIMING=false`) for the original software-reference tests.

`diana_inference_controller.vhd` captures and schedules eight source-spike
streams and sequences one settled row read at a time.
`diana_localisation_inference.vhd` connects that controller to the existing
ten-neurone bank, including auditory and internal feedback routing.
The programmed 8-by-16 matrix stays external. No synaptic weights, angle fit,
bearing decoder or waveform encoder are embedded in either production module.

## Array and source interfaces

| Boundary | Meaning |
| --- | --- |
| `source_events(0..7)` in standalone controller | aL, N1, N2, N3, N6, N5, N4, aR |
| `auditory_valid(0..1)` in complete wrapper | Raw left/right binary Exc encoder events into aL/aR neurones |
| `row_address` | Selected physical row, 0..7; meaningful while `row_enable=1` |
| `row_select` | Eight-bit one-hot decode; zero while idle/reset |
| `row_enable` | Logical read/selection enable for the active transaction |
| `sense_exc/inh(0..7)` in wrapper | Physical destination pairs OL, N1, N2, N3, N6, N5, N4, OR |
| `sense_valid` | Qualifies synchronous sensed bits at the scheduled sample edge |
| `column_valid` | One system-clock enable delivering all eight E/I pairs once |
| `spike/event_done(0..9)` in wrapper | Logical IDs aL, aR, N1, N2, N3, N4, N5, N6, OL, OR |

All inputs belong to the system clock domain. Each high source bit in **each**
clock cycle represents a separate event; consecutive highs are not merged or
edge-detected. Up to eight distinct source events can be captured together.
The interface cannot represent two events from the same source within one
clock. Physical asynchronous spike capture/CDC belongs upstream.

The array or an external digital matrix emulator supplies the sensed E/I bits.
They must meet setup/hold at the consuming edge and be binary when qualified.
In the original fixed-timing configuration, the controller does not generate analogue biases, programming/erase waveforms,
FMC transactions or a break-before-make circuit. Logical row selection and
the fixed settling/hold contract follow the application simulator; an electrical
array driver still needs its own characterized voltage/routing implementation.

## Event ordering and queue capacity

Capture groups are FIFO-ordered by system-clock arrival. The head group's
events share one capture timestamp implicitly. Only ties within that group use
round-robin priority in physical row order, initially starting at row 0. Every
dispatch moves the start to the selected row plus one. Older groups always win
over newer ones. A new group is immediately eligible on an idle controller.

The queue stores an eight-bit event mask for each capture group, retaining
repeated source events in later groups. This needs one RAM write per clock and
no timestamp registers or eight-way write port. The current head mask is held
separately. A same-edge RAM write/head reload is explicitly forwarded.

`QUEUE_ADDR_BITS=8` gives a **256-pending-event capacity**, excluding the active
row transaction. Capacity counts individual events, not occupied mask groups.
The tail memory is 256 by 8 bits; GHDL recognizes it as RAM. Power-of-two pointer
wrapping is explicit. Larger queues, including the software study's 4096-event
capacity, can be selected with `QUEUE_ADDR_BITS` up to 12.

`pending_events` reports the queued event count after capture/dispatch.
`peak_pending` includes the capture-before-dispatch occupancy, matching the
Python statistic. Input capture precedes same-edge release/selection: a full
queue receives no speculative credit for a possible pop later on that edge.
`accepted_events` and `rejected_events` are registered per-clock masks for
explicit accounting. `dispatch_valid` marks each new row launch, with the
newly selected address visible after the edge.

The 256-event default is an implementation choice, not a proof that every
future workload fits. The completed acoustic software sweep observed a maximum
of 135 pending events with the miniaturised neurones; three complete 250 ms RTL/Python episodes have also been checked. The separate frequency sweep peaks at 166 pending events.

## Read timing

The standalone fixed-timing wrapper at 50 MHz uses the following reference schedule (the production external-read top has its own 6.04 us schedule):

| Event | Clock relative to row launch |
| --- | ---: |
| Capture/select row; assert logical read enable | 0 |
| Consume qualified E/I pairs exactly once | 300 (6 us) |
| Report neurone results and capture resulting source feedback | 303 (60 ns after integration) |
| Release row; launch next queued row if available | 305 (100 ns after integration) |

The address and one-hot row selection remain stable through settling and hold.
A subsequent row can launch on the same edge the previous row releases,
matching the simulator. `column_valid` is a **synchronous clock enable** stable
before its consuming edge, not an asynchronous acquisition clock. Sense data
changes elsewhere in the read have no effect on neurone integration.

Leakage continues on its existing independent 312-us grid, including during
idle periods or paused row service. The wrapper retains the six-bit membrane,
eight-bit LFSR default and selected role thresholds/gain.

The complete wrapper reserves one cycle of the configured result latency for
the intermodule receiving registers: the bank uses
`RESULT_DELAY_CYCLES-1`, and public result flags plus controller capture use
the final cycle. This avoids adding an accidental fourth clock to the model's
three-clock latency. `RESULT_DELAY_CYCLES` must be positive, and hold must cover
it. The standalone neurone bank keeps its existing interface and timing.

N1-N6 and aL/aR spikes traverse the same event queue. OL and OR are exposed
for readout and have no feedback row. The physical mapping is
`[0,2,3,4,7,6,5,1]` from row index to logical neurone ID.

## Pause, reset and faults

`service_enable=0` pauses new row launches. It does not pause capture, leakage
or an active row transaction. Incoming traffic can therefore still fill the
finite queue while service is paused.

Synchronous active-high reset clears the queue, priority pointer, diagnostics
and active transaction. The complete wrapper also resets neurones, leakage
phase and result pipelines. `row_select`/`row_enable` are gated off during
reset. Reset does not program or erase the external matrix.

An incoming group that cannot fit is rejected atomically and sets sticky
`overflow`. A low/nonbinary `sense_valid` at the scheduled sample prevents that
column delivery and sets sticky `sense_error`. In either case an active row
finishes its hold and releases, then no further rows launch. Future source
events are explicitly rejected. Previously queued events remain pending for
inspection, and `busy` can consequently remain high. The inference run is
invalid once either fault is set; reset is required to clear faults and flush
pending events. Faulted runs must not be treated as completed lossless runs.

## Verification

From the EDF root:

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 hardware/rtl/diana_inference/tb/check_controller.py
```

The checks use GHDL, NumPy and Numba. Temporary fixtures, netlists and the
test-only matrix ROM are generated outside the repository. The matrix is read
from the selected physical-order JSON rather than copied into production RTL.

- Directed/random controller vectors use an independent per-event timestamp
  reference. They cover all-source ties, rotated priority, repeated source
  events, stable load, FIFO wrapping, empty-tail forwarding, pause, reset during
  active reads, exact/full capacity, atomic overflow without same-edge pop
  credit, invalid sensing and post-fault event accounting. Both 16-event and
  default 256-event capacities are tested.
- Three complete six-millisecond traces compare against the actual
  miniaturised Python next-event engine: clean low-band noise at 0 degrees,
  clean full-band noise at +30 degrees, and 0-dB background at -60 degrees.
  Raw encoder times and leakage phases are explicitly quantized to the 10-ns
  hardware clock grid. Seeds/phases differ across cases.
- Every row dispatch, settled-column sample, public spike, result completion
  and feedback capture is checked at its exact cycle. All ten membrane/LFSR
  states are checked at every leak and at the end, and peak queue counts must
  match Python. The three cases service 189, 259 and 304 reads respectively,
  with peaks 29, 28 and 32. Every accepted event drains without a fault.
- GHDL synthesizes the standalone controller and complete wrapper, including
  the inferred 8-bit by 256-entry queue-group RAM.

These checks establish functional agreement on the tested synchronous traces.
They do not establish board timing closure, analogue settling margin, physical
spike capture or full acoustic-sweep RTL equivalence.
