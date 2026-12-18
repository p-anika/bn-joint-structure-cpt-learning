# R/: R scripts (bnlearn)

Run from the repo root with `Rscript R/<script>.R [arguments]`. Package versions are in
`docs/setup.md`.

| File | Job | Called by |
|---|---|---|
| `bnlearn_hc.R` | Hill-climbing structure with BIC (how the paper's structure was learned); writes `results/phase-1/bnlearn-hc-dag.csv` | `make phase-1` |
| `compare_structures.R` | Step 1.5.3: the GOBNILP and hc structures as CPDAGs; `shd()`, `hamming()`, `compare()`, per-edge table, figure; checks against GOBNILP's own DAG/CPDAG files | `make phase-1.5` |
| `score_bnlearn_bic.R` | Step 1.5.4: bnlearn's table-only BIC per node for both structures | `make phase-1.5` |
| `tests/test_compare_structures.R` | Tests of `compare_structures.R` on tiny networks with known answers | `make test` (via `tests/test_compare_structures_r.py`) |
| `convert_jirka_aug5.R` | Re-runs Jirka's Aug 5 conversion (his code, verbatim) on `preprocessed-data.csv` and checks it reproduces `BN-data.csv` | `make provenance` |

All are written by us, except the block in `convert_jirka_aug5.R` marked as verbatim from
Jirka's email.
