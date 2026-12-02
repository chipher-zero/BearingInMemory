# Event-driven binary DIANA neurones

This implementation follows EDF's **DIANA: stochastic leakage and noise,
physical-order rerun, 28 October 2026**, pages 1, 2 and 5. The selected
configuration is the stochastic alternative. A matched width check on
29 October supports an **8-bit LFSR default**; the 16-bit mode remains available
to reproduce the original study. See [the width comparison](../../../studies/diana/lfsr_width/README.md).
The archived deterministic
12/3/1, gain-1, 416-us configuration is a comparison, not the new RTL default.

## Selected parameters

| Parameter | Value |
| --- | --- |
| Auditory threshold: aL, aR | 3 |
| Internal threshold: N1 through N6 | 7 |
| Output threshold: OL, OR | 2 |
| Shared binary input contribution | 2 |
| Membrane representation | Signed 6-bit register (-32 to +31) |
| Initial membrane | 0 |
| Inhibitory floor | -16 |
| Leakage interval | 312 us |
| LFSR comparator threshold | 224 (hex E0), strict less-than; 57344 in 16-bit mode |
| Nominal probability | 224 / 256 = 0.875 |
| Active leak magnitude | 1 toward zero |
| LFSR width/taps | 8 bits; old bits 7,5,4,3 XOR into bit 0 |
| Reported spike latency | 60 ns after event acceptance |
| Raw spike duration | 20 ns |

All ten neurones share gain and leakage parameters. Thresholds differ by role;
the earlier identical-neurone experiment is not this selected configuration.
Distinct LFSR seeds do not imply statistically independent random streams.
The default nonzero LFSR traverses 255 states, repeating every 79.56 ms.
Its exact full-period leak fraction is 223/255 = 87.45098%, compared with
57343/65535 = 87.49981% and a 20.44692-s period for the 16-bit recurrence.
Changing width changes spike sequences; the width study checks application
performance rather than claiming exact equivalence between these two streams.

## Core behaviour and ports

`diana_event_neuron.vhd` accepts one E/I pair on **each** rising edge for which
`event_valid=1`. It has no busy state or input backpressure. Every asserted
cycle is a separate accepted event, including consecutive cycles. Hold E/I
stable for the normal synchronous setup/hold window. Inputs must be synchronous
binary values; asynchronous spike capture belongs upstream.

1. For an event, calculate `v + SYNAPTIC_GAIN * (exc - inh)` with one guard
   bit. Equal rails cancel; neither rail means zero contribution. Retain that
   guard bit through threshold subtraction and floor clamping before storing
   the six-bit result.
2. Test `value >= THRESHOLD` immediately on that event. If true, generate one
   spike and subtract the threshold once, retaining the remainder. Otherwise
   clamp values below `V_FLOOR` to the floor. There is no hard reset after a
   spike, bias, refractory interval or magnitude jitter.
3. If `leak_tick=1` on the same edge, compare the **old** unsigned LFSR word
   with `LEAK_PROB`. If smaller, move the updated membrane toward zero by
   `LEAK_STEP`, stopping at zero. A spike already generated is retained.
4. Advance the LFSR once per leak tick, including when membrane is zero and
   when the draw rejects leakage. Events alone never advance it. Idle leak
   ticks never generate spikes or `event_done`.

Thus events and leakage use independent enables. The membrane commits at the
accepting edge; `spike` and `event_done` appear after `RESULT_DELAY_CYCLES`
additional edges. Zero delay reports on the accepting edge. The default three
cycles at 50 MHz give a 60-ns reported latency. Output flags
remain valid for one clock per result; consecutive results may occupy adjacent
cycles, so downstream logic must count clock-valid events rather than detect
only rising transitions. At the selected controller spacing the flags are
separate pulses. The core accepts new events while earlier reports are pending.

Synchronous active-high `rst` clears membrane and the result pipeline and
restores `LFSR_SEED`. A reset edge accepts neither events nor leakage and
discards pending reports. The seed must be nonzero; gain must not exceed the
threshold. The stochastic comparator generic is restricted to the study's
allowed nominal interval 0.125..0.875: thresholds 32..224 with eight bits or
8192..57344 with sixteen. Only `LFSR_BITS=8` and `16` are supported. The
16-bit recurrence uses old bits 15,13,12,10 XOR into bit 0. `LEAK_PROB` defaults
to 7/8 of the width's code range; explicitly supplied seeds must match its
width and be nonzero. Membrane and LFSR outputs are debug state at the
current edge, not historical state delayed with `event_done`.

The membrane and its output are **six bits**, while the default LFSR is eight.
For the selected parameters the stored membrane stays in -16..+6 and the
event intermediate stays in -18..+8. Thus the original int16 reference never
reaches saturation, and narrowing storage preserves its behaviour. Across ten
neurones this specifies 60 membrane state bits instead of 160; final mapped
cell/LUT savings depend on the implementation tools.

The configurable core now restricts thresholds, gains and leak steps to 1..31,
and the floor to -32..0. A seven-bit combinational intermediate safely handles
the full supported parameter range (including a floor-minus-gain excursion
below -32) before narrowing. This guard bit is not additional membrane state.

## Timer and ten-neurone wrapper

`diana_leak_timer.vhd` supplies a clock enable every `PERIOD_CYCLES` clocks.
It runs continuously, including while there are no input events. Phase zero
ticks on the first edge after reset is deasserted; phase P delays that first
tick by P clocks. Require `0 <= PHASE_CYCLES < PERIOD_CYCLES`. All ten neurones
share the same tick grid and phase, matching the software run.

`diana_localisation_bank.vhd` fixes the selected thresholds, gain, floor,
leak probability and step. Default timing assumes an externally supplied
**50-MHz clock**: 15600 clocks per leak interval, three clocks of report delay,
and a one-clock (20-ns) spike. There is no generated clock or implicit PLL.
The period, phase and report delay are exposed in cycles; changing the clock
requires an explicit timing conversion and changes pulse width. Timing closure
uses a separate placed-cell ASIC estimate; functional/synthesis checks are not timing signoff.

| Boundary | Ordering |
| --- | --- |
| `auditory_valid(0)`, `(1)` | Left and right raw binary Exc encoder events |
| `column_exc/inh` pair indices 0..7 | OL, N1, N2, N3, N6, N5, N4, OR |
| `spike/event_done` logical bits 0..9 | aL, aR, N1, N2, N3, N4, N5, N6, OL, OR |
| Membrane slice for logical ID j | Bits `6*j+5 downto 6*j` in a 60-bit bus |
| LFSR slice for logical ID j | Bits `LFSR_BITS*j+LFSR_BITS-1 downto LFSR_BITS*j`; 80-bit default bus |
| Feedback source rows 0..7 | aL, N1, N2, N3, N6, N5, N4, aR |

`column_valid` means a completed, settled read and updates all eight column
destinations exactly once. The wrapper does not hold or repeatedly integrate
crossbar levels during settling. Auditory inputs drive two additional
neurones; they are not already-thresholded aL/aR output spikes. Each auditory
input contributes +2 when its valid bit is set. OL and OR have no feedback row.

Seeds remain attached to logical IDs, using the software expression
`((BASE_SEED + 7919*j - 1) mod (2**LFSR_BITS-1)) + 1`. `BASE_SEED=44257` is a reproducible
default, not a seed selected by the study; its calibration/test schedules use
multiple seeds and leak phases. Configure those and select `LFSR_BITS=16`
when replaying an original trial. With the default base seed, node zero starts
at 142 (hex 8E) in eight-bit mode and 44257 (hex ACE1) in sixteen-bit mode.

## Controller and front-end contract

The integrated `diana_crossbar_inference` top uses the external read sequencer:
2 us setup, 2 us observation, one qualified integration 3 us after selection,
then a programmed 2 us all-rows-off break. At 50 MHz these phases use 100/100/100
clocks with a 50-clock offset inside the observation window. The minimum
row-selection spacing is 6.04 us including handshake; spike reporting takes
three clocks (60 ns). The separate fixed-timing wrapper remains a test/reference
mode and is not the physical reader. See the
[read sequencer](../diana_crossbar/README.md) for reset, hold and fault behaviour.

The waveform encoder emits raw Exc events every 12.5 us while the input is
positive, restarting at each positive-going zero crossing. Negative excursions
emit none. This is the model's front end, not a microphone/ADC implementation.

The bank itself contains no crossbar memory, row controller, capture logic,
queue, arbitration, feedback loop, PWM shaper, count-window decoder, pin
assignment or board clock constraint. The separate inference wrapper supplies
capture/queuing, arbitration, row-read timing and feedback. aL/aR and N1..N6
spikes traverse that controller and the externally programmed crossbar before
producing column events.
The production queue holds 256 pending events. The adopted broadband sweep
peaks at 135 and the frequency sweep at 166; all evaluated traffic drains.
These workload observations are not a universal overflow guarantee.

## Verification and source provenance

From the EDF root:

```bash
python3 hardware/rtl/diana_event/tb/check_model.py
```

Requires GHDL, Python, NumPy and Numba. It imports the actual EDF
`consume`, `decay`, and `advance_lfsr` functions and checks the selected JSON
parameters/mapping. Temporary vectors/netlists remain outside the repositories.

- 12,366 core cycles in eight-bit mode and 77,646 in sixteen-bit mode,
  with immediate and three-cycle results across four
  parameter sets, including the three selected roles and a six-bit-limit case.
  Includes a full 255/65535-state LFSR traversal, strict-comparator boundary seeds,
  excitation/inhibition/both/invalid inputs, idle decay, simultaneous events
  and leakage, back-to-back updates and reset with pending reports. Checks
  against the unchanged int16 Python reference exercise every stored membrane
  value in each selected role and the -32/+30 boundary-case values.
- 66,000 bank cycles per width for each of two leak phases (0 and 17), checking all ten
  membrane/LFSR states and result flags every clock. Uses the actual 15600-clock
  period, selected physical destination mapping and distinct logical seeds.
- GHDL synthesis of the core, timer and complete bank for both widths, checking
  six-bit membrane and 8/16-bit LFSR signals in the synthesized core.
- Matched acoustic comparison: mean absolute bearing error 14.297315 degrees
  with 16 bits and 14.295105 degrees with eight. Largest condition-level
  increase: 0.053648 degree; all captured events serviced. These are reused
  synthetic trial schedules, not a fresh independent validation set.

These are functional and synthesis checks. They do not establish acoustic
system equivalence, physical sensor behaviour, FPGA timing closure or ASIC
sign-off. Replaying the full acoustic model additionally requires the matching
controller, event timing and queue semantics. Integer-nanosecond software
arrivals must be quantized/captured explicitly in the hardware clock domain.

Authoritative software inputs in this EDF checkout:

- `studies/diana/ternary_six/stochastic_noise/symmetric_order/selected_setup.json`
- `studies/diana/ternary_six/stochastic_noise/symmetric_order/output/pdf/diana_stochastic_leak_noise_study.pdf`
- `studies/diana/identical_neurones/model.py`: state operations and timing defaults
- `studies/diana/ternary_six/model.py`: event-before-leak engine order
- `studies/diana/ternary_six/optimise_activity.py`: selected role vector/call path

EDF contains no previous neurone HDL source files to relocate. Its old generated
Vivado/XSim outputs were already archived under `build/legacy/hdl/DIANA/` during
the 28 October reorganisation and remain there. They are recovery artifacts,
not a reproducible source build. Other repositories are outside this change.
