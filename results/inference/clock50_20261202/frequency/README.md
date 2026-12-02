# Adopted 50 MHz Gaussian-band frequency sweep

67 target centre frequencies, 220--880 Hz by 10 Hz; Gaussian power sigma 15 Hz;
four clean/20/10/0 dB conditions; 64 paired schedules and 181 angles. The
20 ns grid and 6.04 us minimum service interval use fresh unretuned count arrays.
Every frequency_NHz.npz contains `counts` (4 x 64 x 181 x 10, logical neurone
order) and `traffic`; the same-named JSON records waveform/envelope/background
hashes and spectral metadata. protocol.json records all seeds and settings.
All events are serviced: 94,156,848,700 reads, peak pending 166, max wait 997.38 us.

Reanalyse the saved checkpoints without simulation:

```sh
python3 verification/cosim/summarise_frequency_gaussian.py results/inference/clock50_20261202/frequency
```

This overwrites only derived summaries. Prefer copying the directory into
ignored build/ first to preserve accepted summary bytes. Replot in a disposable
copy of paper_figures using `python3 plot.py`. Slopes over +/-40 degrees are
descriptive curve statistics with paired pointwise 95% bootstrap intervals,
not an angular decoder. Raw nonlinear counts, variability and reversals remain
available. Full protocol and seed pairing are retained. Earlier data elsewhere
are historical and retain their original clock.
