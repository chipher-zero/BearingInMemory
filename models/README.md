# Device and system models

[Simscape models](simscape/README.md) include the dynamic ReRAM cell, referenced
array/routing subsystems, inference plant and physical connectivity matrix.
Keep the SLX files together so referenced subsystems resolve by name.

[Dynamic integration](../verification/cosim/README.md) supplies the runnable
plant/HDL harness; the [structure audit](../verification/cosim/check_model_structure.py)
checks cell parameters, topology, matrix, filtering and read-reference wiring.
