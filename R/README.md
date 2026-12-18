# R/: R scripts (bnlearn)

Run from the repo root with `Rscript R/<script>.R [arguments]`. Package versions are in
`docs/setup.md`.

| File | Job | Called by |
|---|---|---|
| `bnlearn_hc.R` | Hill-climbing structure with BIC (how the paper's structure was learned); writes `results/baseline/2026-09-07-structures/bnlearn-hc-dag.csv` | `make baseline` |
| `compare_structures.R` | CPDAG comparison: the GOBNILP and hc structures as CPDAGs; `shd()`, `hamming()`, `compare()`, per-edge table, figure; checks against GOBNILP's own DAG/CPDAG files | `make baseline-verification` |
| `score_bnlearn_bic.R` | BIC comparison: bnlearn's table-only BIC per node for both structures | `make baseline-verification` |
| `tests/test_compare_structures.R` | Tests of `compare_structures.R` on tiny networks with known answers | `make test` (via `tests/test_compare_structures_r.py`) |
| `convert_jirka_aug5.R` | Re-runs Jirka's Aug 5 conversion (his code, verbatim) on `preprocessed-data.csv` and checks it reproduces `BN-data.csv` | `make provenance` |

All are written by me, except the block in `convert_jirka_aug5.R` marked as verbatim from
Jirka's email.
