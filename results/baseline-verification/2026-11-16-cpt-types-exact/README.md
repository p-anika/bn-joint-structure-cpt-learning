# results/baseline-verification/2026-11-16-cpt-types-exact/

CPT types (STD / MLR / OLR) per node on the exact GOBNILP structure of the baseline, with the tie
rule of CONTRIBUTING.md (BICs within 1e-6 are tied; ties go to STD, then OLR, then MLR) and a
convergence check of every MLR and OLR fit. Write-up and numbers:
[`docs/reports/baseline-verification.md`](../../../docs/reports/baseline-verification.md).

Command: `make baseline-verification` (rule `$(CPT_EXACT)`), i.e.
`python scripts/fit_cpt_types.py --structure gobnilp --structure-file results/baseline/2026-09-07-structures/gobnilp-std-run.log --varnames data/processed/bn-data-44-varnames.txt --out results/baseline-verification/2026-11-16-cpt-types-exact/cpt-type-summary.csv`.
Made 2026-11-16 on branch `step-1.5.1` (working tree on `cc1d09d`); the commit on `main` is
the one that added these files (`git log --follow -- <file>` shows it).

| File | What it is | Status |
|---|---|---|
| `cpt-type-summary.csv` | One row per node: `variable`, `n_parents`, `parents` (`;`-separated), `bic_std`, `bic_mlr`, `bic_olr` (−inf = OLR not fitted, node has no parents), `mlr_converged`, `olr_converged` (empty = not fitted), `winner`. Derived. | Current. Same BIC values, to the last digit, as the CSV reported on Sep 7 (`git show 9d80757:results/phase1/cpt-type-summary.csv`); some winners differ because of the tie rule (History in `docs/reports/baseline.md`). Checked byte for byte by `tests/test_regression.py`. |
| `fit-log.txt` | Console output of the command: structure size, convergence counts, any non-converged fit, the split. Derived. | Current. |
