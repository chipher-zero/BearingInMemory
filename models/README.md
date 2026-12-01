# Device and system models

[simscape/](simscape/README.md) contains the preserved source SLX models,
selected localisation matrix, native construction scripts and topology audits.
The models remain together so referenced subsystems resolve by name.

The repository reorganisation does not change SLX bytes, weights or equations.
The current executable co-simulation workflow is in
[verification/cosim/](../verification/cosim/README.md). Earlier construction
checks can require the sibling CBRAM_Crossbar checkout and original local
build checkpoints; their dependency is documented with those tools.
