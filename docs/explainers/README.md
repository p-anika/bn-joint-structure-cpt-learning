# Explainers: reading order for a beginner

Each explainer covers one concept for learning: plain definition, why it matters here, a worked
example with our data, where it is in the code, common confusions, and questions with answers.
Terms are defined in one line in the [glossary](../glossary.md); explainers link to it.
File names carry no numbers: the reading order lives only in this table.

Read 1–7 in order: each one builds on those before it (where one mentions a later idea, it
links ahead). Number 7 ties them together by
following one variable through the whole baseline pipeline.

| Order | Explainer | Written |
|---|---|---|
| 1 | [Bayesian networks: a joint distribution built from small tables](bayesian-networks.md) | 2026-12-17 |
| 2 | [BIC: scoring a model by fit minus complexity](bic.md) | 2026-11-16 |
| 3 | [The three CPT types: STD, MLR, OLR](cpt-types.md) | 2026-11-16 |
| 4 | [Why one-parent MLR and STD are the same model (and the tie rule)](one-parent-mlr-equals-std.md) | 2026-11-16 |
| 5 | [GOBNILP and exact search: finding the best structure, with a proof](gobnilp-and-exact-search.md) | 2026-12-17 |
| 6 | [Markov equivalence and CPDAGs: when is a reversed arrow a real difference?](markov-equivalence-and-cpdags.md) | 2026-11-16 |
| 7 | [The baseline pipeline end to end: following one variable](pipeline-end-to-end.md) | 2026-12-17 |
| any time | [The repo's tools: Make, package, tests, ruff, line endings, checksums](repo-tools.md) | 2026-11-15 |

Explainers still to come, as the research plan reaches them: pruning parent sets, the
non-monotone joint score, and my pruning rules (joint scoring and the pruning topics).
