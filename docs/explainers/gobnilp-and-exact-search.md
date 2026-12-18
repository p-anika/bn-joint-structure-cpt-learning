# GOBNILP and exact search: finding the best structure, with a proof

Terms used here (one-line definitions in the [glossary](../glossary.md)):
[structure learning](../glossary.md#structure-learning), [DAG](../glossary.md#dag),
[parent set](../glossary.md#parent-set), [family](../glossary.md#family),
[local score](../glossary.md#local-score), [exact search](../glossary.md#exact-search),
[greedy search](../glossary.md#greedy-search), [local optimum](../glossary.md#local-optimum),
[GOBNILP](../glossary.md#gobnilp), [integer linear program](../glossary.md#integer-linear-program),
[LP relaxation](../glossary.md#lp-relaxation), [cutting plane](../glossary.md#cutting-plane),
[cluster constraint](../glossary.md#cluster-constraint),
[optimality gap](../glossary.md#optimality-gap), [palim](../glossary.md#palim),
[pruning](../glossary.md#pruning), [scoring2a](../glossary.md#scoring2a).
Read [Bayesian networks](bayesian-networks.md) and [BIC](bic.md) first.

## 1. Plain-words definition

**Structure learning** means choosing the DAG of a Bayesian network from data. Here every DAG
gets a BIC, and you want the DAG with the highest one. Because the BIC is a sum of **local
scores**, one per family, the task is:

> Pick one parent set for every node, so that the total of the chosen local scores is as high
> as possible, **and the arrows form no cycle.**

Without the last condition every node would simply take its own best parent set. The no-cycle
condition is what makes it hard: there are 25 DAGs on 3 nodes, and about 7 × 10^331 on our 44.

- **Greedy search (hill-climbing)**, as in bnlearn's `hc()` and the Kybernetika paper: from some
  graph, keep making the single change (add, remove or reverse one arrow) that raises the
  score most, and stop when none does. Fast, but it can stop at a **local optimum**: a graph no
  single change improves, although a better one exists.
- **Exact search**, as in GOBNILP: find the best-scoring DAG **and prove** that no other DAG
  (with the allowed parent sets) scores higher.

**How GOBNILP does it** ([cussens2011](../references.md#cussens2011),
[cussens2017](../references.md#cussens2017)). It writes the task as an **integer linear
program (ILP)**, a problem with 0/1 variables, a linear objective and linear constraints, and
solves it with [SCIP](../glossary.md#scip):

- one 0/1 **family variable** per (node, candidate parent set), 1 meaning "this node takes this
  parent set";
- for each node, exactly one family variable is 1;
- the objective: maximize the sum of (local score × family variable);
- no cycles: for every group C of two or more nodes, at least one node in C has all its parents
  outside C (a **cluster constraint**, from [jaakkola2010](../references.md#jaakkola2010)). A
  cycle inside C would break this, because every node on it has a parent inside C.

There are about 2^44 cluster constraints, far too many to write down, so GOBNILP adds them as
**cutting planes**, only when needed. It solves the **LP relaxation** (variables may be
fractional, like 0.5), which is fast and gives an *upper bound*: no DAG can score higher. If the
fractional solution breaks a cluster constraint, that constraint is added and the LP is solved
again. Meanwhile, heuristics turn fractional solutions into real DAGs, which give *lower
bounds*. The **optimality gap** is the distance between the best DAG found and the upper bound;
at 0 % the DAG is **proven** optimal. If cutting planes alone don't close the gap, SCIP also
branches (fixes a variable to 0 in one sub-problem and to 1 in another).

(I checked this description against the GOBNILP manual, `manual/manual.tex` in
`~/tools/gobnilp/`, which names the family, arrow and edge variables and the cluster cutting
planes. The papers themselves are not in `papers/` and I have not read them.)

**Where the candidates come from.** GOBNILP does not compute scores. It reads them from a
`.bnsl` file written by [scoring2a](../code-guide/scoring2a.md), which scores parent sets of up
to `palim` = 9 parents and leaves out (**prunes**) those proven never to appear in an optimal
network ([decampos2011](../references.md#decampos2011)). So "proven optimal" means: optimal among
all DAGs with at most 9 parents per node, for the BIC with standard tables.

## 2. Why it matters in this project

- The Kybernetika paper learned its structure by hill-climbing; my baseline used exact search
  and found a structure with a higher BIC ([baseline report](../reports/baseline.md)).
- Joint scoring keeps GOBNILP unchanged and only changes the local scores it reads: each family
  gets max(BIC_STD, BIC_MLR, BIC_OLR). Because GOBNILP is exact, any improvement over the
  two-stage model is real, not luck of the search.
- GOBNILP's running time grows with the number of candidate parent sets, and scoring every set
  with MLR and OLR is slow too. That is why the project needs **safe pruning rules**: they
  shrink the list without changing the optimum.

## 3. Worked example with our data

**Exact search by hand on three nodes: a1, a3, a4.** The STD local scores (BIC) of every possible
parent set, from `bnjoint.cpt_scores.bic_std` on all 1661 rows (the `.bnsl` file agrees to 6
decimals):

| Node | no parents | one parent | | two parents |
|---|---|---|---|---|
| a1 | −1649.47 | a3: −1637.09 | a4: **−1595.74** | a3, a4: −1629.08 |
| a3 | −1232.27 | a1: −1219.89 | a4: **−1142.51** | a1, a4: −1175.85 |
| a4 | −982.05 | a1: −928.32 | a3: −892.29 | a1, a3: **−884.28** |

- Each node has 4 options: 4³ = 64 combinations, of which only 25 are acyclic.
- **Each node takes its best (bold):** a1 | a4, a3 | a4, a4 | a1, a3. Total −3622.53, but a4 → a1
  and a1 → a4 form a cycle. Not allowed.
- **The best acyclic choice** scores **−3720.30**, and three DAGs reach it: a1 → a4 → a3,
  a3 → a4 → a1, and a1 ← a4 → a3. They are the same chain with different directions, Markov
  equivalent, so they tie exactly ([CPDAG explainer](markov-equivalence-and-cpdags.md)). For
  example, a1 | a4 + a3 | a4 + a4 alone = −1595.74 − 1142.51 − 982.05 = −3720.30.
- The worst DAG, the empty graph, scores −3863.79.
- Hill-climbing from the empty graph also finds the optimum here (it adds a3 → a4, then
  a4 → a1). With 3 nodes there is little room to get stuck; with 44 there is.

The table also shows pruning: a1 | a3, a4 and a3 | a1, a4 are **not** in the `.bnsl` file. Each
scores worse than one of its own subsets (a1 | a4, a3 | a4), and dropping a parent can never
create a cycle, so such a set can never be in an optimal DAG. This is the simplest safe pruning
rule.

**The real run** (`results/baseline/2026-09-07-structures/gobnilp-std-run.log`,
`data/processed/bn-data-44-bic-fixed.bnsl`):

| | |
|---|---|
| Possible parent sets per node with up to 9 parents | 748,350,372 (sum of C(43, k), k = 0…9) |
| Candidates left after scoring2a's pruning | **3212** for all 44 nodes (44 empty, 1488 with one parent, 1680 with two; none larger); 22 to 261 per node |
| ILP size | 5444 binary variables = 3212 family + 1488 arrow + 744 edge variables (the last two are helpers; the edge variables are the `a1-a19 … 1` lines in the log) |
| First DAG found / first upper bound | −65083.03 / −64552.14 (gap 0.82 %) |
| Final | **−64837.738627**, gap **0.00 %**, 13.1 s, no branching (1 node) |
| hc's structure, same score | −64907.53: 69.80 worse ([report](../reports/baseline-verification.md#bic-comparison-2026-11-16)) |

So on our data hill-climbing stopped at a local optimum, and exact search proves by how much.

## 4. Where it appears in the code

- The run: stage 4 of `make baseline`, `gobnilp -f <file>.bnsl -s tools/gobnilp/gobnilp.set`,
  inside the results folder ([code guide](../code-guide/baseline-pipeline.md)). Building SCIP and
  GOBNILP: [`setup.md` §7](../setup.md#7-scip-and-gobnilp-exact-structure-search); the `.bnsl`
  header: `scripts/add_bnsl_header.sh` ([`setup.md` §8](../setup.md#8-the-bnsl-header-gobnilp-needs)).
- Reading the result: `bnjoint.gobnilp_io.parse_parent_sets` (the `a3:-{a4}` lines) and
  `parse_objective` (the `objective value:` line); reading scores: `read_bnsl_scores`.
- The candidate lists: [scoring2a code guide](../code-guide/scoring2a.md).

## 5. Common confusions

- **"Exact means GOBNILP found the true network."** No: the best-scoring network among those
  allowed (at most 9 parents, STD tables, BIC). Another score or more data could give another.
- **"GOBNILP computes the BIC."** No. It only adds up the numbers in the `.bnsl` file. Change
  them (as joint scoring will) and the same GOBNILP finds a different optimum.
- **"The dual bound is lower than the primal bound."** BIC is maximized, so in the log the dual
  bound (the LP's upper bound, e.g. −6.455e+04) is *higher* than the primal bound (the best DAG
  found, e.g. −6.508e+04). They move towards each other until they meet.
- **"Pruning makes the result approximate."** Only unsafe pruning does. scoring2a's rules are
  proven never to remove a parent set an optimal network uses. Proving such rules for the joint
  score is this project's research goal.
- **"13 seconds, so exact search is always fast."** Only 3212 parent sets survived here. The
  time grows quickly with the list size, which is the reason for pruning.

## 6. Check your understanding

1. Why can't GOBNILP just let every node take its best-scoring parent set?
2. In the three-node example, why do three different DAGs share the best score?
3. What does "gap 0.00 %" in the log prove?
4. Why can a parent set that scores worse than one of its subsets be removed safely?
5. Joint scoring gives GOBNILP different local scores. What in GOBNILP has to change?

### Answers

1. The chosen parent sets may form a cycle, and then they are not a DAG (in the example:
   a1 | a4 and a4 | a1, a3).
2. They have the same skeleton (a1 – a4 – a3) and no v-structure, so they are Markov
   equivalent, and Markov-equivalent DAGs have the same BIC with standard tables.
3. The upper bound from the LP equals the score of the best DAG found, so no allowed DAG can
   score higher.
4. Swapping it for the better subset keeps the graph acyclic (removing arrows cannot create a
   cycle) and raises the score, so an optimal network never needs it.
5. Nothing: only the `.bnsl` file changes. (A record of which CPT type won each family has to be
   kept too, because GOBNILP only sees the number.)
