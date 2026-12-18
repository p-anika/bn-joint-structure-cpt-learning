# Explainers: reading order for a beginner

Each explainer covers one concept for learning: plain definition, why it matters here, a worked
example with our data, where it is in the code, common confusions, and questions with answers.
Terms are defined in one line in the [glossary](../glossary.md); explainers link to it.
File names carry no numbers: the reading order lives only in this table.

| Order | Explainer | Status |
|---|---|---|
| 1 | Bayesian networks | planned, step 1.5.7 |
| 2 | [BIC: scoring a model by fit minus complexity](bic.md) | written (1.5.4) |
| 3 | [The three CPT types: STD, MLR, OLR](cpt-types.md) | written (1.5.1) |
| 4 | [Why one-parent MLR and STD are the same model (and the tie rule)](one-parent-mlr-equals-std.md) | written (1.5.1) |
| 5 | GOBNILP and exact search | planned, step 1.5.7 |
| 6 | [Markov equivalence and CPDAGs: when is a reversed arrow a real difference?](markov-equivalence-and-cpdags.md) | written (1.5.3) |
| 7 | Pruning parent sets | planned (research plan) |
| 8 | The non-monotone joint score | planned (research plan) |
| 9 | Our pruning rules | planned (research plan) |
| 10 | Running the pipeline | planned (research plan) |
| any time | [The repo's tools: Make, package, tests, ruff, line endings, checksums](repo-tools.md) | written (1.5.0b) |

Until the planned explainers exist, the closest material is the [glossary](../glossary.md),
`docs/code-guide/` and [`docs/reports/phase-1.md`](../reports/phase-1.md).
