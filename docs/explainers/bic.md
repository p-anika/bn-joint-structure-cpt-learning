# BIC: scoring a model by fit minus complexity

Terms used here (one-line definitions in the [glossary](../glossary.md)):
[log-likelihood](../glossary.md#log-likelihood), [free parameter](../glossary.md#free-parameter),
[family](../glossary.md#family), [local score](../glossary.md#local-score),
[CPT](../glossary.md#cpt), [STD](../glossary.md#std), [MLR](../glossary.md#mlr),
[OLR](../glossary.md#olr), [table-only BIC](../glossary.md#table-only-bic),
[two-stage BIC](../glossary.md#two-stage-bic), [cross-validation](../glossary.md#cross-validation).

## 1. Plain-words definition

The **Bayesian Information Criterion (BIC)** is one number that says how good a model is for
our data. It is a trade-off:

    BIC = log-likelihood − (log N / 2) × (number of free parameters)

- The **log-likelihood** measures fit. It is the logarithm of how probable the data are under
  the model's best-fitting parameters. With our data it is always negative, and closer to 0 is
  better.
- The **penalty** charges each free parameter log(N)/2. With N = 1661 rows and the natural log
  (ln), that is ln(1661)/2 = 3.70759 per parameter.
- **Higher BIC is better.** This is the sign convention of the Kybernetika paper (eq. 7/9). Some
  textbooks use −2 × this, where *lower* is better. Both rank models the same way.

A model with more parameters always fits at least as well. BIC asks whether the better fit is
worth the extra parameters.

**BIC adds up over families.** A Bayesian network's log-likelihood and its parameter count are
both sums over its nodes. So the network's BIC is the sum of one **local score** per family (a
node plus its parents). This is why scoring2a can score each family separately and GOBNILP can
then search over combinations of families.

## 2. Why it matters in this project

BIC is the yardstick for everything:

- **Choosing the structure.** GOBNILP finds the DAG with the highest BIC when every node uses a
  standard table (STD). bnlearn's hill-climbing tries to do the same greedily.
- **Choosing the CPT type.** The two-stage method compares the BIC of STD, MLR and OLR for each
  node ([CPT types](cpt-types.md)).
- **Comparing models.** The baseline verification compares four numbers: the table-only and the
  two-stage BIC for each of the two structures ([report](../reports/baseline-verification.md#bic-comparison-2026-11-16)).
- **Joint scoring**, the next topic, scores each candidate parent set with max(BIC_STD, BIC_MLR,
  BIC_OLR). The pruning rules the project is looking for are bounds on BIC.

## 3. Worked example with our data

**One family, a3 | a4** (a3 with parent a4, from the GOBNILP structure). The counts are in the
[CPDAG explainer](markov-equivalence-and-cpdags.md#3-worked-example-with-our-data-the-edge-between-a3-and-a4).

- Log-likelihood of a standard table: for each value of a4 (each row), add count × ln(count / row
  total). For example, the first cell gives 1118 × ln(1118 / 1369). Summed over all 9 cells this
  is **−1120.26278**.
- Free parameters: a3 has 3 states, so each of the 3 rows has 2 free probabilities (the third is
  1 minus the others): 2 × 3 = **6**.
- Penalty: 6 × 3.70759 = **22.24553**.
- BIC = −1120.26278 − 22.24553 = **−1142.50831**. Anika checked this by hand in a spreadsheet
  (2026-11-16). bnlearn, scoring2a and my Python code all give the same number
  ([BIC comparison](../reports/baseline-verification.md#bic-comparison-2026-11-16)).

**The same node with no parent** (as in hc, where a3 is a root): counts 1244 / 214 / 203, so the
log-likelihood is −1224.85361 with 2 parameters. The BIC is −1224.85361 − 7.41518 =
**−1232.26878**. Adding a4 as a parent improves the fit by 104.6 and costs 4 more parameters
(14.8), so a3 | a4 is better by about 89.8.

**Three CPT types, one family** (a1 | a19, a27 on the GOBNILP structure): STD has 2 × 3² = 18
parameters, MLR has 2 × (1 + 2 × 2) = 10, and OLR has 2 + 2 = 4. The BICs are −1410.60 (STD),
−1384.74 (MLR) and −1391.28 (OLR). MLR wins: it fits almost as well as STD with 8 fewer
parameters.

**Whole networks** (the BIC comparison, sums over the 44 nodes):

| Structure | Table-only BIC (all STD) | Two-stage BIC (each node's best type) |
|---|---|---|
| GOBNILP (exact) | −64837.74 | −64249.31 |
| hc (paper's structure) | −64907.53 | −64385.77 |

GOBNILP's table-only BIC is higher, as it must be: GOBNILP is *proven* best for standard tables,
and hc is one of the structures it considered. The two-stage BIC is higher than the table-only
BIC for both structures, because STD is always one of the choices at each node.

## 4. Where it appears in the code

- `src/bnjoint/cpt_scores.py`: `penalty_weight` (log(N)/2), `bic_std`, `bic_mlr`, `bic_olr`,
  and the parameter counts `n_params_*`. This is the one Python copy of the math
  ([code guide](../code-guide/cpt-scoring.md)).
- `src/bnjoint/network_scores.py`: `table_only_bic` and `two_stage_bic` sum the local scores of a
  network.
- `tools/scoring2a/scoring2a.c` computes STD BICs for all candidate parent sets
  ([code guide](../code-guide/scoring2a.md)). bnlearn's `score(..., type = "bic")` is used in
  `R/score_bnlearn_bic.R`.

## 5. Common confusions

- **"A BIC of −64837 is bad."** The absolute number means little. It grows with the number of
  rows and variables. Only *differences* between models on the same data matter.
- **"Our BIC should match the paper's Figure 4."** No. Jirka confirmed (Sep 28) that Figure 4's
  numbers come from **10-fold cross-validation**. The data are split into 10 parts, each model
  is fitted on 9 parts, and the results are combined. So each fit uses about 90 % of the rows,
  and the numbers are computed differently from our full-data BIC. Rough sizes may look similar,
  but a direct comparison would be meaningless (decision 20).
- **"Higher BIC means the model is true."** BIC only compares the models you give it. Roughly,
  a BIC difference D means the data favour the better model by a factor of about e^D. That is a
  large-sample approximation, not a probability that the model is true.
- **"Two-stage BIC is the best BIC possible."** No. The two-stage method fixes the structure
  first (learned for STD only) and then picks types. Learning both together (joint learning,
  the next topic) can only do at least as well, and that is the point of this project.
- **"log" means log base 10.** Everywhere in this project, log is the natural log (ln).

## 6. Check your understanding

1. A family has 2 parents. How many free parameters does each of STD, MLR and OLR have, and what
   is each one's BIC penalty with N = 1661?
2. Why can GOBNILP's table-only BIC never be below hc's, while the same is *not* guaranteed for
   the two-stage BIC?
3. a3 | a4 has BIC −1142.51 and a3 with no parents has −1232.27. Which is better, and by how
   much?
4. Why are our BIC values not comparable with the paper's Figure 4?
5. The network BIC is a sum of local scores. Name one thing in this project that depends on
   that.

### Answers

1. STD 18 (penalty 66.74), MLR 10 (37.08), OLR 4 (14.83).
2. GOBNILP maximizes exactly the table-only BIC over all DAGs (with at most 9 parents), and hc's
   DAG is one of them. The two-stage BIC was not what either search maximized. Here GOBNILP
   still wins (−64249.31 vs −64385.77), but no theorem guarantees it.
3. a3 | a4, by 89.76. Higher is better.
4. Figure 4 comes from 10-fold cross-validation (Jirka, Sep 28), not from one fit on all 1661
   rows.
5. Any of these: scoring2a scoring families separately; GOBNILP searching over combinations of
   local scores; `table_only_bic` and `two_stage_bic` summing per-node columns; joint learning
   taking the max over CPT types *per family*.
