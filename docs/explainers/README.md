# Explainers: reading order for a beginner

Each explainer covers one concept for learning: plain definition, why it matters here, a worked
example with our data, where it is in the code, common confusions, and questions with answers.
Terms are defined in one line in the [glossary](../glossary.md); explainers link to it.
File names carry no numbers: the reading order lives only in this table.

Read 1–7 in order: each one builds on those before it (where one mentions a later idea, it
links ahead). Number 7 ties them together by
following one variable through the whole Phase 1 / 1.5 pipeline.

| Order | Explainer | Written in |
|---|---|---|
| 1 | [Bayesian networks: a joint distribution built from small tables](bayesian-networks.md) | step 1.5.7 |
| 2 | [BIC: scoring a model by fit minus complexity](bic.md) | step 1.5.4 |
| 3 | [The three CPT types: STD, MLR, OLR](cpt-types.md) | step 1.5.1 |
| 4 | [Why one-parent MLR and STD are the same model (and the tie rule)](one-parent-mlr-equals-std.md) | step 1.5.1 |
| 5 | [GOBNILP and exact search: finding the best structure, with a proof](gobnilp-and-exact-search.md) | step 1.5.7 |
| 6 | [Markov equivalence and CPDAGs: when is a reversed arrow a real difference?](markov-equivalence-and-cpdags.md) | step 1.5.3 |
| 7 | [The Phase 1 / 1.5 pipeline end to end: following one variable](pipeline-end-to-end.md) | step 1.5.7 |
| any time | [The repo's tools: Make, package, tests, ruff, line endings, checksums](repo-tools.md) | step 1.5.0b |

Explainers still to come, as the research plan reaches them: pruning parent sets, the
non-monotone joint score, and our pruning rules (Phases 2–4).
