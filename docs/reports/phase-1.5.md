# Phase 1.5 report: checking the baseline

**Summary for Jirka.** We confirmed that `BN-data.csv` is exactly your conversion of the survey
data and that every Phase 1 number rebuilds from it, fixed a tie-breaking bug in the CPT-type
choice (16 STD / 24 MLR / 4 OLR on the exact structure, not the 10/30/4 reported in September),
and showed that our fitting code reproduces your Table 2 exactly on the hill-climbing structure
(19/22/3, the same type on all 44 nodes). The exact GOBNILP structure beats hill-climbing by
69.80 in table-only BIC (−64837.74 vs −64907.53) and by 136.46 in two-stage BIC (−64249.31 vs
−64385.77), and the two structures really differ: SHD 38 between the CPDAGs, and none of the 15
reversed arrows is a mere Markov-equivalent reversal. CPT types differ on 9 nodes, all of them
nodes whose parent sets differ, so the baseline is verified and every difference between the two
models comes from the structure search, which is what joint learning (Phase 2) changes.

Status: **complete.** Steps 1.5.0–1.5.5 (2026-11-15/16) are reported below. Steps 1.5.6–1.5.7
(README, cleanup, explainers; 2026-12-17) were documentation work, recorded in
[infrastructure.md](infrastructure.md) with the other repository work of this phase. Decisions:
entries 12–15, 45, 55–62 and 69–75 in `docs/decision-log.md`. Runs: `docs/experiment-log.md`.

## 1.5.0 Data and reproducibility

**Goal:** be sure the data is the paper's, and that every Phase 1 number can be rebuilt from it.

| Check | Result |
|---|---|
| `BN-data.csv` is 1661 × 44, columns a1–a30, d1–d14, values in {−1, 0, 1} | **Pass**, no missing values (`tests/test_io.py`) |
| Jirka's Aug 5 R code (verbatim, `R/convert_jirka_aug5.R`) applied to `preprocessed-data.csv` reproduces `BN-data.csv` | **Pass**: 0 of 73,084 values differ, column names identical, and the output is **byte-identical** (same SHA-256) when written with CRLF line endings, as `BN-data.csv` is. Command: `make provenance`; record in `results/data-provenance/README.md` |
| Checksums of the originals | `data/raw/README.md`, `tools/*/README.md`, `data/reference/README.md` |

### Rebuild from the raw data

`make -B phase-1 PROCESSED=<scratch>/p OUT=<scratch>/r`, with every derived file deleted and
scoring2a recompiled, compared with the committed files. Done four times: on 2026-11-15 (after
the repository reorganization, 12 min 45 s), twice on 2026-11-16 (after the Makefile change of
step 1.5.1, and after the code of steps 1.5.3–1.5.5), and on 2026-12-17 (at the end of the phase,
8 min 38 s). Every time:

| File | Result |
|---|---|
| `data/processed/bn-data-44.dat`, `bn-data-44-varnames.txt`, `bn-data-44-bic.scores`, `bn-data-44-bic-fixed.bnsl` | byte-identical |
| `results/phase-1/gobnilp-std-run.log` | objective **−64837.738627**, gap 0.00 %; all 44 `child:-{…}` lines identical. Only timings differ, so the reported log is kept. |
| `results/phase-1/bnlearn-hc-dag.csv`, `adjmat.*`, `pdagadjmat.*` | byte-identical (the adjmat files also match the copies first committed on Sep 6, `fd2b479`) |

GOBNILP smoke test (`make test-data24`): objective **−3411.597651**, adjmat/pdagadjmat files
byte-identical to those first committed in `de88a7e`.

## 1.5.1: GOBNILP structure

**Goal:** fix the CPT-type choice (scores within 1e-6 are tied; ties go to STD, then OLR, then
MLR), check that every MLR and OLR fit converged, and re-run on the exact structure. Expected
split: 16 STD / 24 MLR / 4 OLR.

**What was done.** Tests first (`tests/test_cpt_scores.py`): MLR = STD for 0- and 1-parent
families (synthetic data, and all 18 such families of our structure); the tie rule picks STD over
a 1e-13 "win" (with the real a13 numbers); OLR beats MLR in a tie; the 1e-6 boundary; −∞
handling; convergence flags. Then `pick_winner` got the tolerance and order
(`config.TIE_TOLERANCE`, `config.TIE_ORDER`), MLR/OLR fits return statsmodels'
`mle_retvals["converged"]`, and the output CSV got the columns `parents`, `mlr_converged`,
`olr_converged` (decisions 55, 56). The regression tests now pin the BIC values to the numbers
reported in Phase 1 (decisions 58, 64).

**Results** (`results/phase-1.5/1.5.1-gobnilp-tie-fix/cpt-type-summary.csv`):

- **Split: 16 STD / 24 MLR / 4 OLR** (36 / 55 / 9 %), as expected.
- All three BIC columns are identical, to the last digit, to the CSV reported on Sep 7
  (`git show 9d80757:results/phase1/cpt-type-summary.csv`; test `test_scores_unchanged_from_phase1`).
  Only the winner rule changed.
- Exactly six winners changed, all MLR → STD; in each, MLR was "better" by 2.27e-13:

  | Node | Parents | BIC_STD | BIC_MLR − BIC_STD |
  |---|---|---|---|
  | a13 | a6 | −1583.719733998301 | 2.27e-13 |
  | a15 | d11 | −1585.6912713734384 | 2.27e-13 |
  | d6 | d1 | −1616.8639144069173 | 2.27e-13 |
  | d11 | (none) | −1816.2167982410447 | 2.27e-13 |
  | d12 | d7 | −1431.3744656508022 | 2.27e-13 |
  | d13 | d12 | −1524.9166516430732 | 2.27e-13 |

  The 1.5.0a audit had predicted the same six by re-reading the old scores.
- By number of parents: 0 parents 1 STD; 1 parent 15 STD + 2 OLR (d7, d10); 2 parents 24 MLR +
  2 OLR (a20, d8). Largest |BIC_STD − BIC_MLR| over all 0-/1-parent nodes: 4.5e-13.
- **Convergence: 44/44 MLR fits and 43/43 OLR fits converged** (d11 has no parents, so OLR is not
  fitted; `fit-log.txt`).

**Hand-check** (done by Anika, 2026-11-16): the STD BIC of a3 | a4 computed in a spreadsheet from
raw counts is −1142.50831, matching `bic_std` = −1142.5083085785432. Method: count table of
(a4, a3) (rows 1118/137/114, 58/61/30, 68/16/59), sum of count × ln(count / row total)
= −1120.26278, minus 6 × ln(1661)/2 = 22.24553.

## 1.5.2: hc structure vs. Table 2

**Goal:** fit the CPT types on the bnlearn hill-climbing structure, the method the paper used,
and compare node by node with Table 2 of [vomlel2026](../references.md#vomlel2026), p. 411
(`data/reference/kybernetika-table2.csv`). Expected: 19 STD / 22 MLR / 3 OLR, same type on every
node.

**What was done.** New module `bnjoint.structures` (reads bnlearn's adjacency matrix and Table 2;
compares parent *sets* and types per node), `fit_cpt_types.py --structure gobnilp|hc`, script
`compare_with_table2.py`, and the `make phase-1.5` target (decisions 57, 59, 60).

**Results** (`results/phase-1.5/1.5.2-hc-vs-table2/`):

- **Arcs first:** the hc structure (`results/phase-1/bnlearn-hc-dag.csv`, 66 arcs) has exactly
  Table 2's parent set on all 44 nodes (test `test_hc_structure_equals_table2`; `same_parents` is
  True on every row of `table2-comparison.csv`).
- **Split: 19 STD / 22 MLR / 3 OLR**, as in Table 2, with the **same CPT type on 44/44 nodes**
  (`table2-comparison.csv`, `comparison-log.txt`). The OLR nodes are a20 | a17, a28; d7 | a27;
  d8 | a28, as in the paper.
- By number of parents: 0 parents 1 STD (a3); 1 parent 18 STD + 2 OLR; 2 parents 22 MLR + 1 OLR.
- **Convergence: 44/44 MLR and 43/43 OLR fits converged** (`fit-log.txt`).
- So our fitting (MLR dummy-coded with −1 as reference, OLR with raw parent values, statsmodels,
  tie rule) reproduces the published model exactly. This is strong evidence for decision 8 (how
  OLR codes its parents).
- The paper's Section 4.3 says "17 standard CPTs", but Table 2 lists 19 and we reproduce 19
  ([phase-1.md](phase-1.md#comparison-with-the-paper)).

**Margins.** Every winner beats the runner-up by far more than 1e-6. The closest calls: d5 | d11
on the hc structure (STD beats OLR by 0.168) and a12 (MLR beats OLR by 0.332, both structures).
On every 1-parent node of the GOBNILP structure the margin is at least 1.01 (a29). Any tolerance
between about 1e-12 and 0.1 gives the same winners.

## 1.5.3: CPDAG comparison

**Goal:** compare the GOBNILP and hc structures as equivalence classes (CPDAGs), so that arrows
which are only reversed within a Markov equivalence class do not count as differences
([explainer](../explainers/markov-equivalence-and-cpdags.md)). Report `shd()`, `hamming()`,
`compare()`, a per-edge classification and a figure.

**What was done.** `scripts/export_model_strings.py` writes both structures as bnlearn model
strings; `R/compare_structures.R` builds them with `model2network()`, computes `cpdag()`,
the metrics, the edge table and the figure (decisions 69, 71, 73;
[code guide](../code-guide/structure-comparison.md)). Tests first: R unit tests on tiny
networks with known answers (`R/tests/test_compare_structures.R`), run by `make test`.

**Cross-checks (both pass, every run).** The DAG built from the GOBNILP log equals GOBNILP's own
`results/phase-1/adjmat.txt`, and bnlearn's `cpdag()` of it equals the CPDAG GOBNILP wrote itself
(`pdagadjmat.txt`), two independent implementations.

**Results** (`results/phase-1.5/1.5.3-cpdag-comparison/`, `structure-metrics.csv`,
`cpdag-diff.csv`, `comparison-log.txt`):

| | GOBNILP | hc |
|---|---|---|
| Arcs in the DAG | 69 | 66 |
| CPDAG: compelled (directed) / undirected | 66 / 3 | 59 / 7 |
| v-structures | 19 | 14 |

| Metric (bnlearn) | Value | Meaning |
|---|---|---|
| `shd()` (on CPDAGs, the default) | **38** | edges marked differently in the two CPDAGs |
| `shd(..., cpdag = FALSE)` (on DAGs) | 32 | = 17 skeleton differences + 15 reversals |
| `hamming()` (skeletons) | 17 | 10 edges only in GOBNILP + 7 only in hc |
| `compare(GOBNILP, hc)` on DAGs: tp / fp / fn | 44 / 22 / 25 | fp = in hc only, fn = in GOBNILP only (reversals count in both) |
| `compare()` on CPDAGs: tp / fp / fn | 38 / 28 / 31 | |

Edge classification (76 pairs of nodes joined in either DAG):

| Status | Edges | |
|---|---|---|
| same direction | 44 | 6 of them are compelled in one CPDAG and undirected in the other (a4–a9, a15–a29, a15–d11, a27–d7, d7–d12, d12–d13) |
| reversed but equivalent (undirected in both CPDAGs) | **0** | |
| reversed and compelled | **15** | compelled in both CPDAGs, in opposite directions: 11 (a1–a19, a7–a11, a14–a22, a17–a21, a17–d10, a18–a28, a26–a27, a27–d11, d1–d3, d3–d5, d8–d10); only in GOBNILP's: 3 (a1–a4, a1–a27, a3–a4); only in hc's: 1 (a18–d11) |
| only in GOBNILP | 10 | a9→a2, a23→a2, a20→a4, d3→a11, a18→a26, a18→d8, a26→a19, a28→a21, a26→a22, d11→d1 |
| only in hc | 7 | a4→a2, a18→a2, a4→a28, a25→a14, a19→a15, a27→a18, a28→d8 |

Checks of consistency: 44 + 15 = 59 shared edges; 59 + 10 = 69 and 59 + 7 = 66 arcs;
SHD 38 = 17 + 15 + 6.

Figure: `figures/cpdag-comparison.png` (and `.pdf`): the two CPDAGs side by side with the same
node positions; grey = same, orange = reversed and compelled, dashed green = only in this
model; an arrowhead means compelled, a plain line undirected.

![CPDAG comparison](../../results/phase-1.5/1.5.3-cpdag-comparison/figures/cpdag-comparison.png)

**What it means.** Every one of the 32 DAG-level differences is also a CPDAG-level difference:
none of the reversals can be explained away as Markov equivalence. In 11 of the 15 reversals the
two models make opposite, compelled claims. The a3–a4 reversal, which looked like the textbook
case of an equivalent reversal, is not one: a4 → a3 is compelled in GOBNILP by the v-structure
a1 → a4 ← a20, whose arc a20 → a4 exists only in GOBNILP; hc's class allows either direction
([worked example](../explainers/markov-equivalence-and-cpdags.md#3-worked-example-with-our-data-the-edge-between-a3-and-a4)).

**Hand-check** (done by Anika, 2026-12-17), by reasoning about the graph rather than from the
code's output. In the GOBNILP DAG, a4's parents are a1 and a20, which are not adjacent, so
a1 → a4 ← a20 is a v-structure. Meek rule 1 (if a → b, b – c is undirected, and a and c are not
adjacent, then orient b → c) then forces a4 → a3. In the hc DAG, no v-structure points into
a3 or a4, so a3 → a4 stays undirected. This matches the `compelled_in` column of
`cpdag-diff.csv` for a3–a4.

## 1.5.4: BIC comparison

**Goal:** four numbers (table-only and two-stage BIC for GOBNILP and hc); cross-check the
table-only BIC with bnlearn `score()` and our Python code; check that GOBNILP's table-only BIC
is at least hc's ([BIC explainer](../explainers/bic.md)).

**What was done.** `R/score_bnlearn_bic.R` (bnlearn `score(type = "bic", by.node = TRUE)`),
`bnjoint.network_scores` and `scripts/compare_bic.py`, with tests first
(`tests/test_network_scores.py`). Table-only = sum of the STD BICs; two-stage = sum of each
node's winning BIC from the 1.5.1/1.5.2 CSVs (decision 70). As a third, independent
implementation, scoring2a's BIC of every family was looked up in the score file GOBNILP searched.

**Results** (`results/phase-1.5/1.5.4-bic-comparison/bic-comparison.csv`, `bic-crosscheck.csv`,
`comparison-log.txt`):

| Structure | Table-only BIC | Two-stage BIC | Two-stage gain |
|---|---|---|---|
| GOBNILP (exact) | **−64837.738627** | **−64249.309655** | 588.43 |
| hc (paper's structure) | **−64907.534259** | **−64385.772999** | 521.76 |
| GOBNILP − hc | **69.80** | **136.46** | |

- **Check passed:** table-only BIC of GOBNILP ≥ hc's (by 69.795631).
- **Cross-check, per family (88 families):** Python vs bnlearn: largest difference 6.8e-13
  (rounding). Python vs scoring2a: largest 4.9e-7, which is scoring2a printing 6 decimals. The
  totals: bnlearn equals Python to 1e-11; scoring2a's sum differs by 2.3e-7 (GOBNILP) and
  1.3e-6 (hc), its 6-decimal rounding added up over 44 families. The GOBNILP total also
  equals GOBNILP's reported objective −64837.738627. So there is no difference to explain: the three programs use the same BIC
  (log-likelihood − (log N / 2) × (r − 1) r^n, natural log, all parent configurations counted).
- All 44 hc families are in scoring2a's score file, i.e. none was removed by scoring2a's pruning.
- The two-stage values for GOBNILP equal the Phase 1 report's −64249.31.

**Comparison with the paper.** None is made. The paper's Figure 4 values (about −58,500 to
−59,000) come from 10-fold cross-validation (Jirka, Sep 28; decision 20), so each fit uses
about 90 % of the rows and the numbers measure something different from our full-data BIC.
They are not comparable, and we do not force a comparison.

## 1.5.5: CPT-type differences

**Goal:** list per node the parents and CPT type in each structure, and answer: do CPT-type
differences happen only where parent sets differ?

**What was done.** `bnjoint.structures.diff_cpt_types` and `scripts/diff_cpt_types.py`
(tests first, `tests/test_structures.py`), joining the 1.5.1 and 1.5.2 CSVs.

**Results** (`results/phase-1.5/1.5.5-cpt-type-diff/cpt-type-diff.csv`, `diff-log.txt`):

| | same type | different type | total |
|---|---|---|---|
| same parent set | 22 | **0** | 22 |
| different parent set | 13 | **9** | 22 |

The 9 nodes with different types:

| Node | Parents GOBNILP | Parents hc | Type GOBNILP | Type hc |
|---|---|---|---|---|
| a1 | a19, a27 | a4 | MLR | STD |
| a4 | a1, a20 | a3 | MLR | STD |
| a7 | a11, a19 | a19 | MLR | STD |
| a15 | d11 | a19, d11 | STD | MLR |
| a18 | d11 | a27, a28 | STD | MLR |
| a27 | a26, d11 | a1 | MLR | STD |
| d5 | d3, d11 | d11 | MLR | STD |
| d10 | a17 | d8 | OLR | STD |
| d11 | (none) | a18, a27 | STD | MLR |

**Answer: yes.** CPT types differ only where parent sets differ (9 of the 22 such nodes); on
the 22 nodes with the same parent set the type is always the same, and all three BICs are
bit-identical, as they must be (same family, same data, deterministic fit). Within the 22 nodes
with different parents, what matters is mostly the **number** of parents: 8 of the 10 nodes
whose parent count changes between ≤ 1 and 2 also change type, always STD (≤ 1 parent) ↔ MLR
(2 parents); the two exceptions are a3 (1 vs 0 parents, STD both) and d8 (2 vs 1, OLR both).
Of the 12 nodes with a different parent set of the same size, only d10 changes type (OLR with
parent a17, STD with parent d8). This follows from the pattern of
[step 1.5.1](#151-gobnilp-structure): with ≤ 1 parent STD and MLR are the same model (a tie,
given to STD), and with 2 parents STD's 18 parameters never pay off on this data.

## What we tried that didn't work

- **Keeping the old regression test** (1.5.1). It required the new CSV to be byte-identical to
  the Phase 1 CSV, which had to fail once the winner rule changed on purpose. Replaced by
  stricter tests that pin the BIC values and allow exactly the six expected winner changes
  (decision 58).
- **Listing the Phase 1 structures as Make prerequisites of `phase-1.5`** (1.5.2). A dry run
  showed that, after a fresh checkout, this would rebuild the whole Phase 1 chain and rewrite the
  reported GOBNILP log. They are read without being prerequisites (decision 60).
- **Checking the "17 standard CPTs" sentence by machine.** No PDF text tool is installed; Anika
  checked it by hand.
- **Indexing the R matrices in bnlearn's node order** (1.5.3). bnlearn sorts nodes
  alphabetically (a1, a10, a11, …); GOBNILP's `adjmat.txt` is in data order (a1, a2, …). The
  first run therefore failed its cross-check against GOBNILP's own files (the script stopped, as
  designed). Fixed by indexing every matrix by name in the order of the variable-names file.
- **Loading igraph with `library()`** (1.5.3). igraph's own `compare()` hid bnlearn's, and
  `compare()` failed with an R error. igraph functions are now called as `igraph::…`.
- **bnlearn's `graphviz.compare()` for the figure** (1.5.3). It needs the Bioconductor package
  Rgraphviz, which is not installed; the figure is drawn with igraph instead (decision 73).
- **Reconstructing Jirka's R conversion from its description** (1.5.0). Replaced by his verbatim
  code from the Aug 5 email, which reproduces `BN-data.csv` byte for byte (decision 45).

## Surprises

- **No reversed edge is an equivalent reversal** (1.5.3). The research plan expected that some
  reversals, such as a3/a4, might "not be a real difference". On this data none is: every one of
  the 15 reversals is compelled in at least one CPDAG. The a3–a4 reversal is compelled only on
  GOBNILP's side, because of a v-structure created by an arc (a20 → a4) that only GOBNILP has.
- **The exact structure's advantage doubles after the CPT-type stage** (1.5.4): 69.80 in
  table-only BIC, 136.46 in two-stage BIC. Nothing guarantees this: GOBNILP optimizes only the
  table-only score. It is a first hint that a better STD structure also gives the logistic CPTs
  more to work with; joint learning (Phase 2) will test it properly.
- In the hc structure the arc between a3 and a4 points the other way (a3 is the root, a4 | a3),
  so the hand-check family a3 | a4 exists only in the GOBNILP structure.
- Jirka's files have Windows (CRLF) line endings. No number is affected (pandas and R read them;
  scoring2a reads our LF `.dat`), but it is why `.gitattributes` exempts the originals
  ([infrastructure.md](infrastructure.md)).

## History

No number reported in this phase has changed.

## Open questions

- **Markov equivalence with mixed CPT types (for Phase 2).** Equivalent DAGs have equal BIC with
  standard tables, but not necessarily once MLR/OLR are allowed, because the CPT type depends
  on which variables are parents. So in joint learning, reversing an "undirected" CPDAG edge
  may change the score, and CPDAGs of joint structures need care when compared. Not checked
  yet; worth asking Jirka whether the IJAR 2023 work met this.
- **Which SHD to quote to Jirka.** bnlearn's default (on CPDAGs) is 38; on the DAGs it is 32. We
  propose 38, the standard definition ([tsamardinos2006](../references.md#tsamardinos2006), as cited by bnlearn), with the
  edge table for detail.

- **For Jirka (Email #3): OLR parent coding.** Our OLR uses the parents' raw values −1/0/1 with
  one slope each (decision 8). The exact Table 2 match supports this, and so does the paper's
  Example 3.2 (parent values enter the linear term directly; a shift of the values is absorbed
  by the cut-points; [reading note](../reading-notes/vomlel2026.md)), but Jirka has not
  confirmed it.
- **To watch in Phase 2: the absolute 1e-6 tolerance.** Fine for BICs of order 10³ with rounding
  noise of 10⁻¹³. In Phase 2 (thousands of families, some with zero-count cells where MLR cannot
  converge exactly) check the convergence flags and the STD−MLR gaps of 0-/1-parent families
  before relying on it.
- The "17 vs 19 standard CPTs" inconsistency in the paper: mention it to Jirka? It affects no
  result.

## Riskiest assumptions in the code

Steps 1.5.1–1.5.2:

1. **OLR parent coding** (above).
2. **The absolute 1e-6 tolerance** (above): a non-converged MLR could fall just outside 1e-6
   below STD. It would then lose correctly, but the flag must be watched.
3. **statsmodels' convergence flag is trusted as is.** For BFGS (OLR) it means the gradient norm
   fell below statsmodels' default threshold within the default iteration limit; we do not
   re-check the gradient ourselves.

Steps 1.5.3–1.5.5:

4. **bnlearn's `cpdag()` is correct.** Mitigated: it equals GOBNILP's independent CPDAG for
   the GOBNILP structure on every run. For the hc structure there is no second implementation.
5. **The meaning of "reversed and compelled".** We count an edge as compelled if *at least
   one* CPDAG fixes its direction (decision 69), so 4 of the 15 are compelled on one side only;
   the column `compelled_in` keeps them apart. A stricter reading ("compelled in both") would
   give 11.
6. **Two-stage BIC = sum of the tie-rule winners.** A tied winner is within 1e-6 of the best,
   so this differs from "sum of the best BIC per node" by at most 44 × 1e-6.
