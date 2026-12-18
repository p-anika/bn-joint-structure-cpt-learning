# results/baseline-verification/: baseline-verification experiments

One subfolder per experiment, named `<YYYY-MM-DD>-<experiment>` by the date of its run. Made by
`make baseline-verification`, except the data-provenance check (`make provenance`).
Write-up: [`docs/reports/baseline-verification.md`](../../docs/reports/baseline-verification.md).

| Folder | Experiment |
|---|---|
| [`2026-11-15-data-provenance/`](2026-11-15-data-provenance/README.md) | Check that Jirka's own R code reproduces `BN-data.csv` byte for byte. |
| [`2026-11-16-cpt-types-exact/`](2026-11-16-cpt-types-exact/README.md) | CPT types on the baseline GOBNILP structure, with the 1e-6 tie rule and convergence check. |
| [`2026-11-16-cpt-types-hc-vs-table2/`](2026-11-16-cpt-types-hc-vs-table2/README.md) | CPT types on the bnlearn hill-climbing structure, compared node by node with Table 2 of the Kybernetika paper. |
| [`2026-11-16-cpdag-comparison/`](2026-11-16-cpdag-comparison/README.md) | The GOBNILP and hc structures compared as CPDAGs: SHD, Hamming distance, `compare()`, a per-edge table and a figure. |
| [`2026-11-16-bic-comparison/`](2026-11-16-bic-comparison/README.md) | Table-only and two-stage BIC of both structures; per-family cross-check of Python, bnlearn and scoring2a. |
| [`2026-11-16-cpt-type-diff/`](2026-11-16-cpt-type-diff/README.md) | Parents and CPT type of every node in both structures, side by side. |
