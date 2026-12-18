# results/baseline-verification/2026-11-16-cpdag-comparison/

The exact GOBNILP structure and the bnlearn hill-climbing (hc) structure compared as CPDAGs
(Markov equivalence classes). Write-up:
[`docs/reports/baseline-verification.md`](../../../docs/reports/baseline-verification.md#cpdag-comparison-2026-11-16); concept:
[explainer](../../../docs/explainers/markov-equivalence-and-cpdags.md); code:
[code guide](../../../docs/code-guide/structure-comparison.md).

Commands (both run by `make baseline-verification`):
`python scripts/export_model_strings.py --gobnilp-log results/baseline/2026-09-07-structures/gobnilp-std-run.log --hc-csv results/baseline/2026-09-07-structures/bnlearn-hc-dag.csv --varnames data/processed/bn-data-44-varnames.txt --out-dir results/baseline-verification/2026-11-16-cpdag-comparison`, then
`Rscript R/compare_structures.R results/baseline-verification/2026-11-16-cpdag-comparison results/baseline/2026-09-07-structures data/processed/bn-data-44-varnames.txt results/baseline-verification/2026-11-16-cpdag-comparison | tee results/baseline-verification/2026-11-16-cpdag-comparison/comparison-log.txt`.
Made 2026-11-16 on branch `step-1.5.3` (working tree on `767019d`); the commit on `main` is the one that added these files (`git log --follow -- <file>` shows it).

| File | What it is | Status |
|---|---|---|
| `gobnilp-modelstring.txt`, `hc-modelstring.txt` | The two structures as bnlearn model strings (`[child\|parent1:parent2]…`), input of the R scripts. Derived. | Current. Checked by `tests/test_regression.py`. |
| `structure-metrics.csv` | `metric`, `value`: arc counts, CPDAG directed/undirected counts, v-structures, `shd()` on CPDAGs and DAGs, `hamming()`, `compare()` tp/fp/fn on DAGs and CPDAGs (GOBNILP = target, hc = current). Derived. | Current. Checked byte for byte by `tests/test_compare_structures_r.py`. |
| `cpdag-diff.csv` | One row per pair of nodes joined in either DAG: `node_u`, `node_v`, `gobnilp_dag`, `hc_dag`, `gobnilp_cpdag`, `hc_cpdag` (`u->v`, `u-v` = undirected, or `none`), `status` (same / reversed-equivalent / reversed-compelled / only-gobnilp / only-hc), `compelled_in` (both / gobnilp / hc, for reversed-compelled edges), `cpdag_same`. Derived. | Current. Checked byte for byte by `tests/test_compare_structures_r.py`. |
| `figures/cpdag-comparison.png`, `figures/cpdag-comparison.pdf` | The two CPDAGs side by side, same node positions, edges coloured by status. Derived. | Current. Not byte-checked (a PDF stores its creation time). |
| `comparison-log.txt` | Console output of the R script (cross-checks, metrics, counts, every non-"same" edge). Derived. | Current. |
