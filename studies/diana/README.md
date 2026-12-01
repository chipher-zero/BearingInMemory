# DIANA design studies

These preserved studies explain the selected map and arithmetic. Their saved
results use earlier controller timing. The current full nonlinear response is
in [results/inference](../../results/inference/README.md); reproduction is in
[verification](../../verification/README.md).


The latest verification is the [6-bit membrane / 8-bit LFSR rerun](miniaturised/README.md)
of the final physical-order stochastic experiment. It preserves the original
waveform schedules, map, role thresholds and controller timing, and includes
a comparison report and plots. Original result files remain intact.

## Earlier identical-neurone experiment

The earlier [positive-slope constrained experiment](identical_neurones/positive_slope/README.md)
uses the original six-identical-neurone topology.
It requires positive slopes for both R-L branch fits on the original signed
angle axis. Both slopes pass fresh validation, but fine bearing discrimination
remains weak. The [earlier unconstrained run](identical_neurones/README.md)
is retained as the comparison.
It optimises bearing discrimination within each hemisphere, from 5 to 60
degrees. Every neurone uses the same threshold, internal input gain and leakage
law. Excitation and inhibition remain binary rails. The ISCAS connection matrix
and 6 us controller readout are fixed.

Earlier simulations used different thresholds for the input, interneurone and
output roles. They violated the identical-neurone constraint and are not valid
evidence for this design. Their generated data, plots, reports and obsolete
experiment code have been deleted. The paper/sketch reference images are retained
in [reference](reference).

Run the selected configuration from the EDF repository root:

```bash
python3 studies/diana/identical_neurones/model.py --config studies/diana/identical_neurones/positive_slope/selected.json --angle 30
```

The experiment records its selection protocol, compact candidate scores, shared
parameters, validation summary and two figures. It does not retain large event
traces or per-candidate trial data. See its README for reproduction and limits.

The historical experiment referenced the separate `CBRAM_Crossbar` repository.
The current implementation is included under [hardware](../../hardware/README.md).
This earlier software experiment changes no RTL. Its event-driven integration and independently scheduled leakage
represent the agreed functional architecture, rather than equivalence to the
legacy RTL that tick-gates the complete update.

The [acoustic application](../../applications/acoustic_localisation/README.md)
and [objectives](../../docs/OBJECTIVES.md) define the application context.

The [original optimisation reproduction](original_optimisation/README.md) preserves the exact two-stage selection, required warm start, safe launcher and completed verification evidence. It recovers the selected physical matrix and neurone generics without a language-model service or electrical simulator.
