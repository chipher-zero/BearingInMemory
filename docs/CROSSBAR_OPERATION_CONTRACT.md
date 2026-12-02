# Read operation contract

The production VHDL controller schedules an external 8 × 16 crossbar. Each
source spike requests one row; all sixteen columns provide eight live E/I
pairs. Weights remain in the crossbar. Neurones integrate once on the
controller's `column_valid` clock enable; no comparator-output latch is used.

| Setting | Value |
| --- | --- |
| System clock | 50 MHz / 20 ns |
| Bias | Held at 0.5 V across reads, breaks and biased idle |
| Route setup | 100 clocks / 2 µs |
| Observation | 100 clocks / 2 µs |
| Consumption | 50 clocks into observation; 3 µs after row selection |
| Row active | 4 µs |
| Programmed all-rows-off break | 100 clocks / 2 µs |
| Minimum service interval | 6.04 µs including handshake |
| Neuronal report delay | Three clocks / 60 ns |
| Leakage tick | 15600 clocks / 312 µs |
| Queue | 256 entries × 8 event-mask bits |
| Comparator supply | 1.8 V VREAD, continuously powered |
| Routing/selector supply | 3.3 V VDD |

Physical row order is aL, N1, N2, N3, N6, N5, N4, aR. Destination pair order
is OL, N1, N2, N3, N6, N5, N4, OR; column 2j is excitatory and 2j+1 inhibitory.
Oldest-first capture/service and round-robin same-time ties preserve repeated
spikes. Leakage runs independently of read service. Reset clears volatile
neuronal/queue state without erasing weights.

The external interface must provide stable synchronous E/I data at consumption.
SPICE SL/EN/FORWARD pins are normalised 0/1 V command representations; modelled
drivers translate them to physical 3.3 V controls. SENSE is a physical 1.8 V
output; Boolean READ/E/I bridges are test interfaces. Physical bias drivers,
level conversion and asynchronous capture require their own implementation.

Faults for overflow, invalid sense or missing acknowledgement invalidate a run.
The reader finishes row isolation safely and requires reset before further
faulted operation. See the [sequencer interface](../hardware/rtl/diana_crossbar/README.md)
for reset recovery, readiness, hold and fault semantics, and the
[native readout](../hardware/analog/sky130_8x16/README.md) for voltage criteria.
