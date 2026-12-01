# SKY130 1T1R array wiring

The topology follows the existing single-cell circuit in
`SKY130_1T1R_ReadOut_Muxes.slx` and the user's explicit array definition:

```text
WL[row] -> memristor top electrode
           memristor bottom -> selector drain
SL[row] -> selector gate
           selector source -> BL[column] -> downstream sensing
```

| Electrical ports | Numbers | Exact shared connection |
| --- | --- | --- |
| `WL0`–`WL7` | 1–8 | The 16 memristor top electrodes across each row |
| `SL0`–`SL7` | 9–16 | The 16 selector gates across each row |
| `BL0`–`BL15` | 17–32 | The 8 selector sources down each column |

The model exposes 16 left electrical ports (WL followed by SL) and 16 right
ports (BL). Each memristor bottom connects only to its own selector drain.
The original 128 cell models, parameters, initial states, and body ground
connections are preserved. One Solver Configuration block is included.

Rows, top to bottom: `aL, N1, N2, N3, N6, N5, N4, aR`. Column pairs, left
to right: `OL, N1, N2, N3, N6, N5, N4, OR`, excitatory then inhibitory.
These labels do not program the synaptic matrix into initial states.

`wire_sky130_array.m` generates this wiring from the unwired array. The original
is retained in `build/sky130_array/SKY130_1T1R_Array.original.slx`. The optional
source-file argument supports rebuilding from a copy of that original with
the valid model filename `SKY130_1T1R_Array.slx`.

Check the saved topology and unchanged device parameters:

```bash
python models/simscape/check_sky130_array.py --original build/sky130_array/SKY130_1T1R_Array.original.slx
```

The checker requires exact membership of all 288 electrical nets and the
specified 32-port interface. Checks from the earlier, incorrect topology do
not validate this corrected array.

`check_sky130_array_read.m` builds a temporary electrical harness using a
0.1 V word-line drive on row 0, select-line gate drive changing from 0 to
3 V on row 0, and downstream current sensors on the bit lines. It limits
simulation time and rejects incomplete runs. The corrected topology has
not yet been qualified by a biased transient simulation. Programming,
read margins, and the controller's 6 us read timing remain unvalidated.
