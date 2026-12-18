# results/phase-1.5/1.5.5-cpt-type-diff/

Parents and chosen CPT type of every node on the GOBNILP structure (step 1.5.1) and the hc
structure (step 1.5.2), side by side. Write-up:
[`docs/reports/phase-1.5.md`](../../../docs/reports/phase-1.5.md#155-cpt-type-differences).

Command (run by `make phase-1.5`):
`python scripts/diff_cpt_types.py --gobnilp-summary results/phase-1.5/1.5.1-gobnilp-tie-fix/cpt-type-summary.csv --hc-summary results/phase-1.5/1.5.2-hc-vs-table2/cpt-type-summary-hc.csv --out results/phase-1.5/1.5.5-cpt-type-diff/cpt-type-diff.csv | tee results/phase-1.5/1.5.5-cpt-type-diff/diff-log.txt`.
Made 2026-11-16 on branch `step-1.5.3` (working tree on `767019d`); the commit on `main` is the one for this step (`git log -- <this folder>` shows it).

| File | What it is | Status |
|---|---|---|
| `cpt-type-diff.csv` | `variable`, `parents_gob`, `parents_hc` (";"-separated), `type_gob`, `type_hc`, `same_parents` (yes/no; compared as sets), `same_type` (yes/no). Derived. | Current. Checked byte for byte by `tests/test_regression.py`. |
| `diff-log.txt` | Console output: the 2 × 2 count of same/different parents vs. type, and every node whose type differs. Derived. | Current. |
