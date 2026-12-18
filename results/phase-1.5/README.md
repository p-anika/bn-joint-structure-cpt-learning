# results/phase-1.5/: Phase 1.5 experiments

One subfolder per experiment, named `<step>-<experiment>`. Made by `make phase-1.5`.
Write-up: [`docs/reports/phase-1.5.md`](../../docs/reports/phase-1.5.md).

| Folder | Experiment |
|---|---|
| [`1.5.1-gobnilp-tie-fix/`](1.5.1-gobnilp-tie-fix/README.md) | CPT types on the Phase 1 GOBNILP structure, with the 1e-6 tie rule and convergence check. |
| [`1.5.2-hc-vs-table2/`](1.5.2-hc-vs-table2/README.md) | CPT types on the bnlearn hill-climbing structure, compared node by node with Table 2 of the Kybernetika paper. |
| [`1.5.3-cpdag-comparison/`](1.5.3-cpdag-comparison/README.md) | The GOBNILP and hc structures compared as CPDAGs: SHD, Hamming distance, `compare()`, a per-edge table and a figure. |
| [`1.5.4-bic-comparison/`](1.5.4-bic-comparison/README.md) | Table-only and two-stage BIC of both structures; per-family cross-check of Python, bnlearn and scoring2a. |
| [`1.5.5-cpt-type-diff/`](1.5.5-cpt-type-diff/README.md) | Parents and CPT type of every node in both structures, side by side. |
