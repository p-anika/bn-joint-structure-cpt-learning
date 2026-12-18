# results/phase-1.5/1.5.4-bic-comparison/

Table-only BIC (every node a standard table) and two-stage BIC (each node's chosen CPT type)
of the GOBNILP and hc structures, with a per-family cross-check of three BIC implementations
(our Python, bnlearn, scoring2a). Write-up:
[`docs/reports/phase-1.5.md`](../../../docs/reports/phase-1.5.md#154-bic-comparison); concept:
[BIC explainer](../../../docs/explainers/bic.md).

Commands (both run by `make phase-1.5`):
`Rscript R/score_bnlearn_bic.R data/raw/BN-data.csv results/phase-1.5/1.5.3-cpdag-comparison results/phase-1.5/1.5.4-bic-comparison/bnlearn-bic-by-node.csv | tee results/phase-1.5/1.5.4-bic-comparison/bnlearn-log.txt`, then
`python scripts/compare_bic.py --gobnilp-summary results/phase-1.5/1.5.1-gobnilp-tie-fix/cpt-type-summary.csv --hc-summary results/phase-1.5/1.5.2-hc-vs-table2/cpt-type-summary-hc.csv --bnlearn results/phase-1.5/1.5.4-bic-comparison/bnlearn-bic-by-node.csv --bnsl data/processed/bn-data-44-bic-fixed.bnsl --gobnilp-log results/phase-1/gobnilp-std-run.log --varnames data/processed/bn-data-44-varnames.txt --out-dir results/phase-1.5/1.5.4-bic-comparison | tee results/phase-1.5/1.5.4-bic-comparison/comparison-log.txt`.
Made 2026-11-16 on branch `step-1.5.3` (working tree on `767019d`); the commit on `main` is the one for this step (`git log -- <this folder>` shows it).

| File | What it is | Status |
|---|---|---|
| `bnlearn-bic-by-node.csv` | `variable`, `bic_gobnilp`, `bic_hc`: bnlearn's table-only BIC per node (17 significant digits). Derived. | Current. Checked against Python by `tests/test_regression.py`. |
| `bnlearn-log.txt` | Console output of the R script (the two bnlearn totals). Derived. | Current. |
| `bic-comparison.csv` | One row per structure: table-only BIC by Python, bnlearn and scoring2a; families missing from scoring2a's file; two-stage BIC; two-stage gain; largest per-family differences. Derived. | Current. The four BICs are pinned by `tests/test_regression.py`. |
| `bic-crosscheck.csv` | One row per (structure, node): `parents`, `bic_python`, `bic_bnlearn`, `bic_scoring2a`, `diff_bnlearn`, `diff_scoring2a`. Derived. | Current. |
| `comparison-log.txt` | Console output of `compare_bic.py`, ending with the GOBNILP ≥ hc check. Derived. | Current. |
