# results/baseline-verification/2026-11-16-cpt-types-hc-vs-table2/

CPT types per node on the bnlearn hill-climbing (hc) structure (`results/baseline/2026-09-07-structures/bnlearn-hc-dag.csv`,
the method the Kybernetika paper used), with the same tie rule and convergence check as on the exact structure, compared node by node with Table 2 of
[Vomlel, Kybernetika 62(3) 2026](../../../docs/references.md#vomlel2026), p. 411
(`data/reference/kybernetika-table2.csv`). Write-up:
[`docs/reports/baseline-verification.md`](../../../docs/reports/baseline-verification.md).

Commands (both run by `make baseline-verification`):
`python scripts/fit_cpt_types.py --structure hc --structure-file results/baseline/2026-09-07-structures/bnlearn-hc-dag.csv --varnames data/processed/bn-data-44-varnames.txt --out results/baseline-verification/2026-11-16-cpt-types-hc-vs-table2/cpt-type-summary-hc.csv`, then
`python scripts/compare_with_table2.py --ours results/baseline-verification/2026-11-16-cpt-types-hc-vs-table2/cpt-type-summary-hc.csv --reference data/reference/kybernetika-table2.csv --out results/baseline-verification/2026-11-16-cpt-types-hc-vs-table2/table2-comparison.csv`.
Made 2026-11-16 on branch `step-1.5.1` (working tree on `cc1d09d`); the commit on `main` is
the one that added these files (`git log --follow -- <file>` shows it).

| File | What it is | Status |
|---|---|---|
| `cpt-type-summary-hc.csv` | Same columns as `../2026-11-16-cpt-types-exact/cpt-type-summary.csv`, for the hc structure. Derived. | Current. Checked byte for byte by `tests/test_regression.py`. |
| `table2-comparison.csv` | One row per node: `variable`, `parents_ours`, `parents_ref`, `same_parents`, `type_ours`, `type_ref`, `same_type` (parent sets compared as sets). Derived. | Current. |
| `fit-log.txt` | Console output of the fitting command (convergence counts, split). Derived. | Current. |
| `comparison-log.txt` | Console output of the comparison (both splits, number of matching nodes, any node that differs). Derived. | Current. |
