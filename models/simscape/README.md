# Simscape source models

| File | Role |
| --- | --- |
| `NV_Memristor_SKY.slx` | Dynamic ReRAM cell and thermal/state equations |
| `SKY130_1T1R_ReadOut_Muxes.slx` | Transistor-built analogue mux/switch reference |
| `SKY130_1T1R_Array.slx` | 8 × 16 NMOS-selected cell array |
| `SKY130_1T1R_DriverReady.slx` | Transistor-selector array with driver/readout peripherals |
| `SKY130_8x16_AnalogueMuxes.slx` | Transistor-built analogue routing adaptation used by the SPICE port |
| `SKY130_1S1R_DriverReady.slx` | Switch-selector source with the selected initial weights |
| `SKY130_1S1R_InferenceReady.slx` | Separate dynamic-cell plant with delayed behavioural readout |
| `Switch.slx` | Referenced switch model |
| `sky130_localisation_matrix.json` | Selected physical row/pair order, binary weights and initial-state values |

The selected matrix initializes 38 LRS cells to 4.9 nm and 90 HRS cells to
3.3 nm at 300 K. This is initialization, not a programming-pulse demonstration.
The source models and the derived inference plant are distinct files.

From the repository root:

```bash
python3 verification/cosim/check_model_structure.py
python3 models/simscape/check_sky130_array.py
```

Use the [co-simulation launcher](../../verification/cosim/README.md) to prepare
an inspectable harness. The topology audit reads the supplied SLX packages without MATLAB.
