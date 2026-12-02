# Reproduce the selected DIANA crossbar configuration

This package repeats the original numerical selection of the 38-connection matrix and neurone generics used in the acoustic results. It preserves the historical source bytes and input protocols and provides a commented launcher that writes to a fresh directory under `build/`. It does not replace accepted data, edit the manuscript, or require MATLAB, SPICE, a language-model service or a GPU.

## Run

From the repository root, install the logical dependencies if needed, check the preserved bundle, then launch:

```bash
python3 -m pip install -r verification/cosim/requirements-logical.txt
python3 studies/diana/original_optimisation/reproduce.py --verify
python3 studies/diana/original_optimisation/reproduce.py --workers 6
```

Progress remains visible in the terminal and is also saved to `stage1.log` and `stage2.log`. Each invocation creates a new timestamped directory under `build/original_optimisation/`; an explicit `--output build/NAME` must also be new. Existing directories are refused, including stopped or unsuccessful attempts. A failure retains its workspace, logs and metadata. Normal completion writes `comparison.json` and `recovered_configuration.json`, including the physical 8 × 16 binary matrix and all seven historical neurone parameters. Cache files stay in the new run directory. Different software versions can affect numerical reproducibility; reference versions are Python 3.13.9, NumPy 2.3.5, Numba 0.62.1 and Matplotlib 3.10.6.

## What is being reproduced

1. `linear_bank.py` jointly evolves a mirror-constrained ternary routing map and seven neurone parameters. The original seed is 20261028800, population setting 96 and generation count 80, followed by local parameter refinement: 7,828 distinct candidates in the reference execution. The initial population includes reference and random maps plus mirrored projections of an earlier asymmetric exploratory map. That warm start is supplied in `inputs/`; this is reproduction of the recorded procedure, not blind discovery without previous connectivity. The target mirrored matrix is kept separately in `reference/` and is not copied into the search workspace as an input.
2. `optimise_stochastic_noise.py` freezes the newly generated routing and tunes the neurone parameters across four clean broadband scenes. Seed 20261029000 and 1,024 initial candidates produce 1,269 candidates including local refinement. Noise and echo conditions are tested after selection. The selected auditory/hidden/output thresholds are 3/7/2, gain 2, leakage period 312000 ns, probability threshold 57344/65536 and leakage step 1.

The source engine has SHA-256 `adaacc670f7ada6d5adcc9b82e04ee4603036986aeea211622242444b726874e`, matching both historical summaries. It and its frontend/helpers were restored from the preserved deterministic archive. Reversing only the later optional physical-mapping arguments in the noise source recovers its exact historical hash, `83f5fda3a89aa4bb7627c539b9e6f1ad7fddbf9dc02e453e6df3667078f6a13a`. Historical files retain their original formatting and comments so their hashes remain verifiable; the new launcher documents the orchestration and output safeguards. `manifest.json` records the complete bundle's hashes.

The original objectives favour a consistent opponent response, symmetry and correct dominance while penalising reversals, using slope-normalised errors. They are retained as historical selection criteria, not the paper's acoustic accuracy metric. This finite search makes no global-optimum claim. The original selection uses sixteen-bit state and earlier read timing. Later six-bit membranes, eight-bit LFSRs (leakage threshold 224), physical-order arbitration and revised service timing are distinct verification stages; no optimisation is repeated when applying those stages.

## Verified execution

The [24 November evidence](evidence/20261124/run_record.json) records the completed repeat. Both selected configurations, both seed protocols and both complete response-summary CSVs match their historical references byte for byte. Both full summary objects match after excluding elapsed time. The canonical routing, permuted to the physical row/destination order, exactly matches Figure 2 and the selected matrix in `models/simscape/`.

A separate full replay with the then-current [logical runner](../../../verification/cosim/check_bearing_logical.py) and its recorded timing reproduced every integer neurone count in the retained data: 92,672 test trials and 4,736 calibration trials. The [comparison](evidence/20261124/comparison.json), execution logs, new historical summaries and [current replay report](evidence/20261124/current_paper_replay_results.json) are preserved. The replay's raw arrays are identical to the existing [accepted archive](../../../results/inference/logical_bearing_full/trial_counts.npz), so this package does not store another copy of those arrays. Full live outputs remain under the original ignored build directory in the working research checkout.

The searches above reproduce historical selection. To evaluate the selected fixed weights with today's 50 MHz production timing into a new location (fresh counts are expected):

```bash
python3 verification/cosim/check_bearing_logical.py --full --workers 6 --output build/current_configuration_replay
```

The current response evidence is the raw OL/OR counts, nonlinear OR−OL response, variability and reversals. These are logical simulations, separate from dynamic Simscape integration and native transistor-level SPICE. Reproducing the numerical search does not recover the original conversational prompt or establish an independent blind agent result.
