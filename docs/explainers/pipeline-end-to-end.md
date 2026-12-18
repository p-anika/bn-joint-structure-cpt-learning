# The Phase 1 / 1.5 pipeline end to end: following one variable from raw data to the report

Terms used here (one-line definitions in the [glossary](../glossary.md)):
[pipeline](../glossary.md#pipeline), [family](../glossary.md#family),
[local score](../glossary.md#local-score), [`.bnsl` file](../glossary.md#bnsl-file),
[scoring2a](../glossary.md#scoring2a), [GOBNILP](../glossary.md#gobnilp),
[greedy search](../glossary.md#greedy-search), [CPT](../glossary.md#cpt),
[tie rule](../glossary.md#tie-rule), [CPDAG](../glossary.md#cpdag),
[table-only BIC](../glossary.md#table-only-bic), [two-stage BIC](../glossary.md#two-stage-bic).
Read this last: it puts the other explainers ([reading order](README.md)) together.

## 1. Plain-words definition

A **pipeline** is a chain of programs in which each one's output is the next one's input. Ours
turns Jirka's data file into every number in the Phase 1 and Phase 1.5 reports. One command
runs each half: `make phase-1` builds the two structures, and `make phase-1.5` fits and compares
them. ([Make](repo-tools.md) only re-runs a stage whose inputs changed.)

The pipeline is the paper's **two-stage method**, run twice, once on each structure:

| Stage | What happens | Concept |
|---|---|---|
| 1. Convert | The data are rewritten in the format scoring2a reads | – |
| 2. Score | Every candidate parent set of every node gets its STD BIC | [BIC](bic.md) |
| 3. Header | Variable names are added so GOBNILP can read the scores | – |
| 4. Search | GOBNILP picks the best acyclic combination of parent sets | [exact search](gobnilp-and-exact-search.md) |
| 5. hc | bnlearn's hill-climbing learns the paper's structure, for comparison | [greedy search](gobnilp-and-exact-search.md#1-plain-words-definition) |
| 6. CPT types | On each structure, every node's family is scored as STD, MLR and OLR; the best wins | [CPT types](cpt-types.md), [tie rule](one-parent-mlr-equals-std.md) |
| 7. Compare | The two structures are compared as CPDAGs, by BIC, and by CPT type | [CPDAGs](markov-equivalence-and-cpdags.md) |

Stages 1–5 are `make phase-1`; stages 6–7 are `make phase-1.5` (steps 1.5.1–1.5.5).

## 2. Why it matters in this project

Every later phase reuses this chain and changes one link. Phase 2 replaces stage 2's STD score
with the best of STD, MLR and OLR, and then needs no separate stage 6. Phase 3–4 add pruning
between stages 2 and 3. Knowing what each link takes in and gives out tells you where a new
idea plugs in, and which numbers must stay the same when something changes (the regression
tests pin them).

## 3. Worked example with our data: variable a3 through every stage

1. **Raw data.** In `data/raw/BN-data.csv` the first respondent's answers start `1,-1,0,…`, so
   their a3 is 0.
2. **Convert** (`data/processed/bn-data-44.dat`). scoring2a wants states numbered from 0, so
   every value is shifted by +1: −1/0/+1 become 0/1/2. The file starts with the number of
   variables (44), the number of states of each (3), and the number of rows (1661). Our
   respondent's row starts `2 0 1 …`: a3 is now 1.
3. **Score** (`bn-data-44-bic.scores`). Of the 748,350,372 parent sets a3 could have with up to 9
   parents, scoring2a keeps **41**: no parents (BIC −1232.27), 33 with one parent and 7 with two.
   All others are pruned because they cannot be optimal. The best is a3 | a4 at −1142.508309; the
   runner-up is a3 | a2, a9 at −1169.14.
4. **Search** (`results/phase-1/gobnilp-std-run.log`). GOBNILP's answer contains the line
   `a3:-{a4} … (obj:-1142.508309)`: a3 gets its best parent set. That is not automatic: only
   21 of the 44 nodes get their own best one. If every node took its own best, the total would
   be −63670.80, but those choices contain cycles. The best acyclic total is −64837.74, so
   the no-cycle rule costs 1166.94.
5. **hc** (`results/phase-1/bnlearn-hc-dag.csv`). Hill-climbing points the arrow the other way:
   a3 has **no parents** and a4 | a3.
6. **CPT types.** GOBNILP structure, a3 | a4
   (`results/phase-1.5/1.5.1-gobnilp-tie-fix/cpt-type-summary.csv`): STD −1142.5083, MLR
   −1142.5083 (the same model with one parent), OLR −1159.89. STD and MLR tie, and the tie
   rule picks **STD**. hc structure, a3 without parents
   (`results/phase-1.5/1.5.2-hc-vs-table2/cpt-type-summary-hc.csv`): STD −1232.27, the same
   as Table 2 of the paper.
7. **Compare.**
   - *CPDAGs* (1.5.3): the edge a3–a4 is **compelled** (a4 → a3) in GOBNILP's CPDAG, because
     a4's parents a1 and a20 form a v-structure, and **undirected** in hc's. So it is a real
     difference, not just a reversal within one equivalence class.
   - *BIC* (1.5.4): a3 contributes −1142.51 to GOBNILP's table-only total and −1232.27 to hc's.
     bnlearn computes the same two numbers (`bnlearn-bic-by-node.csv`).
   - *CPT types* (1.5.5): a3 has different parents in the two structures but the same type
     (STD), as `cpt-type-diff.csv` shows.

The whole-network results of each stage (the four BICs, the CPT splits, the SHD) are in the
[Phase 1](../reports/phase-1.md) and [Phase 1.5](../reports/phase-1.5.md) reports.

## 4. Where it appears in the code

- The chain itself: the `Makefile` (one rule per stage, with comments), mapped in
  [ARCHITECTURE.md](../code-guide/ARCHITECTURE.md).
- Stages 1–5: [phase-1-pipeline.md](../code-guide/phase-1-pipeline.md); stage 2 in detail:
  [scoring2a.md](../code-guide/scoring2a.md).
- Stage 6: [cpt-scoring.md](../code-guide/cpt-scoring.md); stage 7:
  [structure-comparison.md](../code-guide/structure-comparison.md).
- How to install everything the pipeline calls: [setup.md](../setup.md).

## 5. Common confusions

- **"`make phase-1.5` re-learns the structures."** No. It reads the Phase 1 structures but
  never rebuilds them, so it can't rewrite the results reported to Jirka (decision 60).
- **"The CPT-type stage changes the structure."** No. In the two-stage method the structure is
  fixed after stage 4 (or 5). Changing the structure because of the CPT types is joint
  learning, Phase 2.
- **"scoring2a's pruning might have removed hc's parent sets, making the comparison unfair."**
  We checked: all 44 hc families are in the score file
  ([report](../reports/phase-1.5.md#154-bic-comparison)).
- **"The value 0 in the `.dat` file means a neutral answer."** No: in the `.dat` file, 0 is the
  original −1. Only the CSV uses −1/0/+1.
- **"Re-running `make phase-1` is a harmless check."** A forced run rewrites
  `results/phase-1/`. For a check, rebuild into a scratch folder
  (`make -B phase-1 PROCESSED=<scratch>/p OUT=<scratch>/r`) and compare.

## 6. Check your understanding

1. Which stages would you re-run if you changed the tie rule? And if you changed palim?
2. Why does a3 get its best parent set in the optimum, while 23 other nodes don't?
3. a3's table-only BIC differs by 89.76 between the two structures. Does that alone show that
   GOBNILP's structure is better?
4. What is a3's value for the first respondent in the CSV, and in the `.dat` file?
5. Where would a pruning rule for the joint score plug into this chain?

### Answers

1. Tie rule: stage 6 and what depends on it (the two-stage BICs in stage 7, the type diff).
   Palim: everything from stage 2 on; write to a new results folder so the Phase 1 files are
   kept.
2. Its best set, {a4}, creates no cycle with the sets the other nodes take. For the 23 others,
   their own best sets would create a cycle together, or would cost the other nodes more
   than they gain.
3. No. Only the total over all 44 nodes is a fair comparison: hc gives other nodes different
   parent sets. The totals do favour GOBNILP, by 69.80, and they must, because GOBNILP's total
   is proven optimal.
4. 0 in the CSV; 1 in the `.dat` file (shifted by +1).
5. Between scoring (stage 2) and the header/search (stages 3–4): the rule removes parent sets
   from the list, ideally before they are scored, because scoring is the slow part.
