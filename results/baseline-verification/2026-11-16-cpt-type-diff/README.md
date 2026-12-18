# results/baseline-verification/2026-11-16-cpt-type-diff/

Parents and chosen CPT type of every node on the GOBNILP structure
(`../2026-11-16-cpt-types-exact/`) and the hc structure (`../2026-11-16-cpt-types-hc-vs-table2/`),
side by side. Write-up:
[`docs/reports/baseline-verification.md`](../../../docs/reports/baseline-verification.md#cpt-type-differences-2026-11-16).

Command (run by `make baseline-verification`):
`python scripts/diff_cpt_types.py --gobnilp-summary results/baseline-verification/2026-11-16-cpt-types-exact/cpt-type-summary.csv --hc-summary results/baseline-verification/2026-11-16-cpt-types-hc-vs-table2/cpt-type-summary-hc.csv --out results/baseline-verification/2026-11-16-cpt-type-diff/cpt-type-diff.csv | tee results/baseline-verification/2026-11-16-cpt-type-diff/diff-log.txt`.
Made 2026-11-16 on branch `step-1.5.3` (working tree on `767019d`); the commit on `main` is the one that added these files (`git log --follow -- <file>` shows it).

| File | What it is | Status |
|---|---|---|
| `cpt-type-diff.csv` | `variable`, `parents_gob`, `parents_hc` (";"-separated), `type_gob`, `type_hc`, `same_parents` (yes/no; compared as sets), `same_type` (yes/no). Derived. | Current. Checked byte for byte by `tests/test_regression.py`. |
| `diff-log.txt` | Console output: the 2 × 2 count of same/different parents vs. type, and every node whose type differs. Derived. | Current. |
