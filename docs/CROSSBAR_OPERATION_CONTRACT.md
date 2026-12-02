# 8 x 16 crossbar operation contract - review draft

30 October 2026; READ_ROW implementation update 2 November 2026. This
specifies the connection between the event controller, physical array drivers
and DIANA inputs. The READ_ROW digital executor and handshake are now
implemented under `hardware/rtl/diana_crossbar/`; programming/erase execution and
physical analogue interfaces remain incomplete. See that directory's README
for the current timing, verified scope and limits.

Clarified 2 November 2026: the inference controller requests the read and owns
the single `column_valid` pulse. The array interface establishes a stable read
window; downstream neurones consume the live E/I signals on the clock edge
qualified by that controller pulse.

## Current project scope

Scope clarified 2 November 2026: the present objective is successful acoustic
bearing approximation with the crossbar in the inference path, followed by
paper preparation. MCU integration belongs to a later end-product stage.
The existing RTL event controller remains the current proof-of-concept
implementation; no MCU implementation or selection is required here.

A future MCU implementation may use autonomous event routing, timers and DMA
to perform some or all controller duties while its CPU sleeps. It must still
preserve event capture, queue ordering, feedback, electrical timing and exactly
one qualified delivery per serviced spike. DMA transfer arbitration alone is
not evidence of equivalence to the present event scheduler. The operation
contract below describes required behaviour independently of that future
implementation choice.

## Intended computation

A source neurone spike requests a read of that source's physical row. The
stored cell conductances determine the sixteen live column responses. The
comparators present eight excitation/inhibition pairs to the downstream
neurones. The crossbar remains in this path on every propagated source event;
its weights are not copied into a digital replacement for inference.

The controller schedules electrical operations. Downstream neurones do not
request individual weights or initiate their own row reads.

Comparators stay supplied from the dedicated 1.8 V VREAD rail, using SKY130
01v8 devices and 50 fF compensation. Routing/selectors use 3.3 V VDD. No comparator wake/sleep circuit, analogue
sample-and-hold or comparator output latch is introduced.

## Existing endpoints

| Endpoint | Already available | Missing responsibility |
| --- | --- | --- |
| Event controller | Source capture, queue, arbitration, read handshake, one `column_valid`; full logical acoustic response sweep | Electrically coupled acoustic-window validation |
| SPICE array | WL analogue command, FORWARD, SL[8], EN[16], SENSE[16], READ[16], Exc/Inh[8]; actual RTL control-trace replay | Physical bias/control drivers and comparator voltage-domain interface |
| DIANA bank | Live E/I inputs, one event integration per `column_valid` clock edge, independent leakage | Qualified delivery from the actual electrical read |

The existing controller exposes logical selection. It does not generate
0/0.5/2/2.5 V bias profiles, polarity routing sequences, recovery intervals,
or physical voltage-domain conversion.

## Logical operations

The operation names below define behaviour; binary opcode layout and bus
transport remain unspecified. An incoming spike is translated internally
into READ_ROW, without requiring a host transaction per spike.

| Operation | Operands | Behaviour |
| --- | --- | --- |
| STANDBY / IDLE (proposed command) | None | Zero analogue bias, no selected rows, no neuron delivery |
| READ_ROW | Row, column mask, delivery mode | Forward read of one physical row; all requested columns operate in parallel |
| WRITE_ROW | Row, sixteen data bits, sixteen-bit mask | RESET masked zeros, then SET masked ones; preserve unmasked cells |
| ERASE_ROW | Row, sixteen-bit mask | Reverse-bias RESET of masked cells; preserve other cells |
| GET_STATUS | None | Report busy/done/error and diagnostics without changing array biases |

For ordinary spike propagation, READ_ROW uses all sixteen columns and enables
neuron delivery. A diagnostic/program-verification read uses the same
electrical operation with neuron delivery disabled. Diagnostic reads must not
inject extra events into the network.

A zero mask performs no programming pulse. Skipped RESET/SET sub-operations
must not accidentally apply a pulse to the previous row or column mask.
Programming and inference cannot own the same array simultaneously.

This proposed standby command is distinct from the implemented reader's
ordinary inference-idle state, which keeps the shared 0.5 V bias applied.
The current read-only top has no host standby command decoder.

## Spike-to-read sequence

During inference the shared DAC/read bias is set to 0.5 V once and remains
there. Forward polarity and all sixteen column routes stay fixed. Existing
per-row muxes and NMOS selectors isolate rows; the DAC is not updated or
resettled for each spike.

1. Capture and queue the source event, preserving existing oldest-first and
   physical-row tie arbitration.
2. Accept READ_ROW when the reader is ready. Register its row and assert the
   corresponding one-hot selector only after the previous all-off break.
3. Allow the selected row's mux/gates and live column responses to settle.
4. The reader asserts its timed `read_window_valid`. The inference controller
   issues one `column_valid` and acknowledgement. Downstream neurones consume
   live E/I pairs once on that clock edge.
5. Maintain row selection through the configured observation/hold interval.
6. Deassert every row selector. Keep shared bias/reference and column routes
   steady during a break-before-make interval for physical selector turn-off.
7. Complete the read, then service the next queued event. Resulting feedback
   spikes use the existing queue.

Each serviced source spike produces one delivered event, including repeated
spikes from the same source. Simultaneous source spikes remain separate queued
reads. No comparator output latch or digital weight replacement is introduced.

## Meaning of downstream "listening"

The E/I wires are connected continuously. In the existing synchronous DIANA
RTL, a neurone integrates on every clock with its event-valid input high.
Therefore a comparator level held for a 50 us pulse must not be interpreted
as thousands of separate source events.

`column_valid` is the existing one-clock event qualifier, not an analogue
latch or stored weight. It excludes unsettled edges, idle, writes, erases and
diagnostic reads. Leakage continues on its independent time grid.

With E=1/I=0 the current neuron applies excitation; E=0/I=1 applies inhibition;
00 contributes zero, and 11 cancels under the current binary E-I rule.
If continuous or pulse-width-dependent integration is intended instead,
the existing neuron RTL and its reference model need a separate redesign.
That behaviour is not assumed in this draft.

## Electrical command mapping

| Control owner / output | Endpoint | Read setting |
| --- | --- | --- |
| Executor: bias profile selection | WL | READ profile: 0.5 V command |
| Executor: polarity bit | FORWARD | 1, forward |
| Executor: row mask | SL[0..7] | One-hot source row |
| Executor: column mask | EN[0..15] | All ones for ordinary inference |
| Inference controller: qualified delivery | Existing DIANA `column_valid` | One clock in the stable read window |

SL, EN and FORWARD are 0/1 command representations in the current SPICE
testbench. Its ideal filters generate physical 0/3.3 V controls. WL is an
analogue command, not a one-bit RTL wire. A physical driver must translate
bias-profile selections into the characterized voltages; a digital signal
must not be wired directly to a 0.5 V ideal source and called a finished driver.

The comparator-to-RTL connection also needs a real voltage-domain interface.
The present behavioural READ/E/I bridges do not establish that implementation.

Forward SET uses 2 V for 100 us. Reverse RESET uses a 2.5 V, 100 us command
routed toward BE with TE grounded. Programming/erase changes of polarity, row and mask occur
at zero drive. Ordinary inference row changes instead use the defined
all-rows-off break with the shared 0.5 V read bias held steady. These are commanded biases; actual device voltage includes
selector and routing drops.

## Physical row and destination order

| Physical row | Source |
| --- | --- |
| 0 | aL |
| 1 | N1 |
| 2 | N2 |
| 3 | N3 |
| 4 | N6 |
| 5 | N5 |
| 6 | N4 |
| 7 | aR |

Physical destination pairs 0..7 are OL, N1, N2, N3, N6, N5, N4, OR.
Columns 2*j and 2*j+1 carry E and I for destination pair j. OL/OR do not
have feedback source rows.

## Request and completion boundary

The implemented READ_ROW executor accepts `request_valid/request_ready` with
the row. The inference top always enables all sixteen columns.
Accepted operands remain registered until completion. It exposes a timed
`read_window_valid`, accepts `read_consume`, and reports `operation_done` and
sticky `fault`. The inference controller owns the single `column_valid` pulse;
the executor does not directly drive the neurone event qualifier.

The new top selects `EXTERNAL_READ_TIMING=true`. This controller mode waits
for request acceptance, consumes once within the read window, and waits for
safe operation completion. The legacy fixed SETTLE/HOLD countdown is retained
as the default in the original entities for software-reference comparisons.

Read readiness is based on the configured electrical timing, never merely
binary-looking comparator outputs. The interface must ensure real E/I setup
and hold at the receiving clock. The reader retains bias/routes after consume,
then deselects every row and waits the all-off break before completion. No DAC
serial interface or analogue-ready detector is implemented by this RTL.

The general multi-operation `op_valid/op_ready`, data/mask and delivery-mode
interface remains a proposal for later programming/erase support. This version
has no host instruction decoder, diagnostic command arbitration or MCU.

Reset handling deasserts the read-profile request before releasing retained
routes, then performs initial bias setup with all rows off. Ordinary read
faults finish row deselection and the all-off break while holding read bias.
Controller reset does not mean erase. Never report a neuron event
from an incomplete or invalid read. Queue overflow remains an explicit fault,
not silent event loss. Programming requires exclusive array ownership and
defined handling of incoming source traffic.

## Read timing and remaining validation

- Adopted production clock: 50 MHz (20 ns). Synchronous auditory strobes last
  one clock; neuronal result latency is three clocks (60 ns). Leakage remains
  312 us using 15,600 clocks in the bank.
- Read top: 100-clock route setup plus a 100-clock observation window;
  consumption occurs 50 clocks into that window (3 us after selection).
  A five-clock minimum hold is guaranteed; normal consumption leaves 1 us
  before deselection. The 100-clock all-rows-off break plus handshake gives
  6.04 us between consecutive row acceptances (2.04 us physical off interval).
- Reset recovery and initial bias setup each occupy 100 clocks (2 us), once
  after reset. The standalone fixed-timing wrapper uses a separate reference
  countdown and is not the physical read path.
- SPICE replay checks the actual VHDL controls with the retained 100 ns
  command slews and 1 us filters. Programmed-state and opposite-pattern
  fixtures are separate from digital-only control/neurone tests.
- The timed logical fallback now matches three complete actual-RTL traces,
  including dispatches, consumption, spikes, feedback and neuronal states.
  Its full acoustic response sweep with this schedule is recorded under
  `results/inference/`: raw OL/OR and R-L versus angle, variability
  and traffic. No linear-fit angle-error metric is reported. Electrical
  qualification remains separate from that fixed-weight logical sweep.
- The physical bias drivers and comparator-to-digital interface remain
  unimplemented. Open-loop control replay is not closed-loop analogue/RTL
  co-simulation, full-array PVT/mismatch signoff or tapeout readiness.

## Next reviewable implementation step

Inspect the READ_ROW VHDL, timing waveforms and nonlinear acoustic response.
Physical interface development and longer coupled electrical/RTL validation
can follow. The production path
retains the external crossbar and live E/I; digital matrix fixtures are test-only.

Programming/erase instruction execution and shared ownership arbitration can
reuse operand holding, completion and row-isolation machinery, with the
additional zero-bias routing required for those programming modes. No MCU work
is required for the present proof of concept.
