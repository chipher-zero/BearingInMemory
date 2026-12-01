# Six arbitrary interneurones and a trained ternary memory bank

This experiment changes the **routing stored in memory**, with six internal
neurones and two external spiking outputs. No internal neurone is assigned an
excitatory or inhibitory type: the same source may excite one destination,
inhibit another, and have no connection to a third. Internal recurrence and
self-connections are allowed.

## Array and fixed neurones

The bank has **8 source rows and 16 binary columns**: 64 ternary connections,
implemented as 128 binary memory cells.

| Interface | Order |
| --- | --- |
| Source rows | aL, aR, N1, N2, N3, N4, N5, N6 |
| Destination neurones | N1, N2, N3, N4, N5, N6, OL, OR |
| Columns per destination | Exc, Inh |
| Legal connection codes | `10` excitation, `01` inhibition, `00` disconnected |

The two auditory neurones generate source events; they do not receive bank
columns. The six internal neurones both consume columns and produce source-row
events. OL and OR consume columns and produce the only two external spike
outputs; they do not feed the array. `11` is never a trained connection.

Two fixed threshold configurations are compared. The notation means auditory /
internal / output threshold:

| Configuration | Auditory thresholds | Internal thresholds | Output thresholds |
| --- | ---: | ---: | ---: |
| 6/3/1 | 6 | 3 | 1 |
| 6/6/6 | 6 | 6 | 6 |

Both use internal input gain **1**, membrane floor -16, zero bias, signed 16-bit
membrane arithmetic, and leakage step **1**, with nominal probability **50%**
on independent-of-event **1 ms leakage ticks**. LFSR initial states are distinct
for every neurone, with fixed offsets from each trial's seed. Different initial
states of one recurrence do not establish statistically independent streams.
Parameters do not change during inference and no neuronal parameter is trained.
An accepted binary E/I pair changes the membrane by `Exc-Inh`; a threshold
crossing emits a spike and subtracts the corresponding fixed threshold.

The stimulus and timings match the unoptimised application settings: an ideal
300 Hz tone, binary excitation every 100 us during its positive half-cycles,
22.5 cm microphone spacing, and ITD `d*sin(theta)/343`. Positive signed angle
means the right channel leads. Counts are measured over 50–250 ms, a 200 ms
window. Trials vary onset phase, leakage phase and LFSR state set. This is not
microphone capture or an analogue crossbar model.

## Controller changes

The functional controller was generalised from four source rows/four destination
neurones to **eight source rows/eight destination neurones**. It now handles all
six internal feedback streams. Source IDs, capture registers, traffic counters,
column consumption and tie arbitration use the expanded dimensions.

Each captured spike has its own FIFO entry and arrival timestamp, including
simultaneous events and repeated events from one source. Service remains
oldest-first, with round-robin arbitration among sources having exactly equal
arrival timestamps. It asserts one row, waits **6 us**, issues one valid update,
and releases the row **50 ns** later. Reported neurone-result latency remains
30 ns as functional bookkeeping; this is not a measured device timing.
The FIFO capacity remains 4096 events. No events are merged or silently dropped.

A second change is needed for recurrent graphs: leakage continues while queued
traffic drains after the measurement window. The older feed-forward twin stopped
leak ticks at the observation boundary. Continuing leakage avoids artificially
preventing a recurrent circuit from relaxing. Observation counts still exclude
late activity. Overflow, failure to drain within the declared bounded horizon,
or exceeding the 50,000-row-service guard rejects a candidate map. The controller
never makes an unstable map appear stable by losing its spikes.

These are software-twin changes; no RTL was edited. In an FPGA prototype with
an internal emulated bank, added internal neurones need no additional external
spike-output pins. A future physical crossbar still needs an interface to its
expanded rows and columns; its pin count or multiplexing is separate from the
two-output-neurone interface.

## Training and bearing objective

Weights are trained by a bounded evolutionary search over discrete values
`-1,0,+1`, converted directly to the legal column pairs. Initial evolution uses
32 mirror-tied genes to encourage stimulus symmetry. A subsequent untied stage
can mutate any of the 64 connections; the final map need not be symmetric.
Neither stage constrains any neurone to have exclusively excitatory or
inhibitory outgoing connections.

The final search evaluates **both fixed threshold profiles with equal weight**.
A map that fails to service its traffic under either profile is rejected. Its
fitness is the average, across profiles, of:

```text
0.5 × global signed-bearing mean absolute error
+ 0.5 × within-hemisphere mean absolute error
```

The within-hemisphere term uses the true hemisphere only for a diagnostic
conditional decoder. It makes a left/right-only solution insufficient for a
strong training score. The global decoder receives no hemisphere information.
Reported operational bearing accuracy is the global error, not the conditional
one. There is no positive-slope constraint, assumed response orientation, or
reward for simply increasing spike rate.

Both decoders use **only the two output spike counts**. Gaussian template
likelihoods are fitted to labelled calibration trials, with a pooled 2×2 residual
covariance regularised by 0.25 count² on each diagonal. The estimated bearing is
the posterior mean over the calibration angle grid. This is an offline readout
for measuring the network's information; its real-valued calibration templates
are not connections in the ternary bank and are not fed to any neurone.
No output spike-timing features are used in this experiment.

Training fitness uses leave-one-schedule-out calibration, preventing a trial
from decoding itself. The final protocol has:

- 8 training schedules on 14 coarse angles covering both 5–60° branches;
- 24 new development schedules on a 5° grid for map selection;
- 32 separate calibration schedules on that same 5° grid;
- 64 new test schedules on a 1° grid from -60° to +60°.

The map is frozen before final calibration and testing. Bearing metrics exclude
|theta| < 5°. Every case gets a separate decoder fitted using the same calibration
schedules, to account fairly for its different output-count scale. Test labels
are used only to score predictions, never to reselect the map or readout.

## Controls and interpretation

The original ISCAS two-interneurone routing is evaluated under **both 6/3/1 and
6/6/6**, using this same simulator, stimulus, observation window and new test
schedules. This is a genuine original-routing control, not the previous
parameter optimiser's winner. The variable-size simulator reproduces the
existing two-interneurone, all-six-threshold twin's counts in regression tests.

A further control embeds the original map in the expanded eight-row bank with
four unused internal neurones. It uses the same output-neurone IDs/LFSR state
positions as the trained map. Comparing against this control isolates routing
changes from changes in those state positions.

Two preliminary searches targeted only 6/6/6. A sparse search left added hidden
nodes inactive; an active-feedback search produced a map that overflowed under
6/3/1. Their generated datasets and figures were discarded. That motivated
training and stability checks against both fixed profiles, with new final test
schedules. The lower internal threshold changes feedback-loop gain, so stability
under one profile is not sufficient evidence of stability under the other.

This is a finite search, not proof of a globally optimal memory map. Results
apply to the specified periodic ideal stimulus and count-based readout. They do
not establish broadband/noisy acoustic performance, spike-timing-based decoding,
FPGA capture correctness, RTL equivalence or physical ReRAM readout behaviour.

## Code and reproduction

From the EDF repository root, using Python, NumPy, Numba and Matplotlib:

```bash
python3 -m unittest discover -s studies/diana/ternary_six -p 'test_*.py' -v
python3 studies/diana/ternary_six/train.py --workers 6 --generations 150 --population 192
```

The source files are [model.py](model.py), [decoder.py](decoder.py) and
[train.py](train.py). The model reuses the binary integrator, leakage and stimulus
helpers from the earlier twin. [protocol.json](protocol.json) records all fixed
settings, schedules, seeds and the training procedure. [selected_map.json](selected_map.json)
contains the frozen signed map and its exact binary columns.
[memory_map.txt](memory_map.txt) is the compact, hand-copyable column-pair map;
[memory_columns.csv](memory_columns.csv) contains the actual 8×16 binary bank.

Only compact summaries, the selected map and two graphs are retained. Candidate
spike traces and trial count arrays are not saved. Reproduction may regenerate
full compressed training-score tables; unsuccessful-candidate data are disposable.
