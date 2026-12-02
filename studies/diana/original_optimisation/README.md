# Reproduce configuration selection

This package supplies the numerical selection of the 38-connection routing map
and neurone parameters. [Task instructions](PROMPT.md) give verified verbatim
excerpts defining the optimisation problem. The scripts and protocols specify
the executable objectives, bounds, search budget and random seeds. Running them
requires no language-model service or GPU.

```sh
python3 -m pip install -r verification/cosim/requirements-logical.txt
python3 studies/diana/original_optimisation/reproduce.py --verify
python3 studies/diana/original_optimisation/reproduce.py --workers 6
```

Each invocation creates a new directory under `build/original_optimisation/`.
`--output build/NAME` selects a new location; existing directories are refused.
The launcher streams stage progress and saves logs, comparison.json and
recovered_configuration.json. Reference versions are Python 3.13.9, NumPy 2.3.5,
Numba 0.62.1 and Matplotlib 3.10.6.

## Search specification

1. `linear_bank.py` jointly searches mirror-constrained ternary routing and
   seven neurone parameters. Seed 20261028800, population 96 and 80 generations
   plus local refinement give 7,828 distinct reference candidates. Initial maps
   and warm-start protocols are explicit in `inputs/`; the target selection in
   `reference/` is not copied into the search workspace as input.
2. `optimise_stochastic_noise.py` fixes that routing and tunes parameters across
   four clean broadband scenes. Seed 20261029000 and 1,024 initial candidates
   give 1,269 candidates including refinement. Noise/echo scenes are evaluated
   after selection. Thresholds are 3/7/2, gain 2, leak period 312000 ns,
   probability threshold 57344/65536 and leak step 1.

The objectives combine opponent-response consistency, symmetry, dominance and
reversal penalties with slope-normalised errors. These are selection criteria,
not the paper's acoustic accuracy metric. No global optimum is claimed.

Selection uses sixteen-bit state and the timing recorded in the supplied search
protocols. The reported implementation uses six-bit membranes, eight-bit LFSRs
(threshold 224), physical-order arbitration and the 50 MHz read schedule.
Those implementation settings are evaluated with fixed selected weights:

```sh
python3 verification/cosim/check_bearing_logical.py --full --workers 6 --output build/fixed_weight_evaluation
```

`manifest.json` checks every package file. The launcher compares both routing/
parameter selections, seed protocols and complete response-summary CSVs byte for
byte with `reference/`; summary objects are compared excluding elapsed time.
It also permutes the recovered routing into the physical 8 × 16 order and checks
it against `models/simscape/sky130_localisation_matrix.json`.
