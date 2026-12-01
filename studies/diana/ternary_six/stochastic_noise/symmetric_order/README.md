# Physical-order rerun

The pictured memory layout is used by the simulator, including controller
addresses and feedback routing:

- Rows 0-7: `aL, N1, N2, N3, N6, N5, N4, aR`.
- Column pairs: `OL, N1, N2, N3, N6, N5, N4, OR`.
- Each pair is `(Exc, Inh)`; `10` excites, `01` inhibits, `00` disconnects.

All 64 named connections and all selected neurone parameters are unchanged.
LFSR states remain attached to logical neurone identities. Oldest-first service
is retained, with round-robin arbitration of exact timestamp ties following
the new physical row order, initially pointing at row 0. The stored matrix
has exact 180-degree rotational symmetry.

The same 32 calibration samples per clean band and 64 test samples per each of
eight acoustic conditions were rerun over -90 to +90 degrees. This is a matched
ordering comparison, not a new independent validation set or an optimisation.
Raw trial arrays are not retained.

| Configuration | Previous MAE | New-order MAE | Maximum queue |
| --- | ---: | ---: | ---: |
| Deterministic | 20.8967 degrees | 20.8778 degrees | 4 |
| Stochastic | 14.3028 degrees | 14.2973 degrees | 136 |

These differences are not evidence of a meaningful bearing improvement.
Some fine-scale count changes arise from physical tie arbitration. The full
range remains nonlinear and some mean curves have reversals. Stochastic maximum
queue wait is 816.77 us and mean controller utilisation is 73.65%; every captured
source event was serviced. The simulator retains its 4096-entry queue capacity.

The [report](output/pdf/diana_stochastic_leak_noise_study.pdf) includes the
coloured physical matrix, mapping, comparison, R-L trial SD error bars and
limitations. `selected_setup.json` is the physical map; its logical row/column
mapping arrays are required for simulation. The unpermuted prior experiment and
deterministic archive are preserved.

From `studies/diana/ternary_six`, using a Python environment with NumPy,
Numba and Matplotlib, and ReportLab for the PDF:

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python rerun_symmetric_order.py --workers 6
python report_stochastic_noise.py --data stochastic_noise/symmetric_order
```
