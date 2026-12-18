# Code guide: comparing the two structures (steps 1.5.3–1.5.5)

What this stage does: it takes the two Phase 1 structures, the exact optimum (GOBNILP) and
bnlearn's hill-climbing (hc), plus the CPT types fitted on each in steps 1.5.1–1.5.2. It then
answers three questions:

1. **1.5.3** How do the structures differ, once differences that are only Markov-equivalent
   reversals are discounted? (CPDAGs, SHD, an edge table, a figure.)
2. **1.5.4** How do their BICs differ, as table-only (all STD) and as two-stage (best type per
   node)? Do three independent BIC programs agree?
3. **1.5.5** Where do the chosen CPT types differ, and is it only where the parent sets differ?

Results: [phase-1.5.md, 1.5.3–1.5.5](../reports/phase-1.5.md#153-cpdag-comparison). Concepts:
[Markov equivalence and CPDAGs](../explainers/markov-equivalence-and-cpdags.md),
[BIC](../explainers/bic.md). The exact arguments of every function are in the docstrings and
comments of the files named below.

## Data flow (`make phase-1.5`)

```mermaid
flowchart TD
    log["results/phase-1/gobnilp-std-run.log"]
    hcdag["results/phase-1/bnlearn-hc-dag.csv"]
    exp["scripts/export_model_strings.py<br/>→ gobnilp_io + structures"]
    ms["1.5.3-cpdag-comparison/<br/>gobnilp-modelstring.txt, hc-modelstring.txt"]
    gobfiles["results/phase-1/adjmat.txt, pdagadjmat.txt<br/>(GOBNILP's own DAG and CPDAG)"]
    rcmp["R/compare_structures.R<br/>(bnlearn cpdag, shd, hamming, compare; igraph figure)"]
    o153["structure-metrics.csv, cpdag-diff.csv,<br/>figures/cpdag-comparison.png/.pdf"]
    raw["data/raw/BN-data.csv"]
    rbic["R/score_bnlearn_bic.R<br/>(bnlearn score, by node)"]
    bnl["1.5.4-bic-comparison/bnlearn-bic-by-node.csv"]
    c151["1.5.1 cpt-type-summary.csv"]
    c152["1.5.2 cpt-type-summary-hc.csv"]
    bnsl["data/processed/bn-data-44-bic-fixed.bnsl<br/>(scoring2a scores)"]
    pbic["scripts/compare_bic.py<br/>→ network_scores + gobnilp_io"]
    o154["bic-comparison.csv, bic-crosscheck.csv"]
    pdiff["scripts/diff_cpt_types.py<br/>→ structures.diff_cpt_types"]
    o155["1.5.5-cpt-type-diff/cpt-type-diff.csv"]

    log --> exp
    hcdag --> exp --> ms --> rcmp --> o153
    gobfiles --> rcmp
    ms --> rbic
    raw --> rbic --> bnl --> pbic
    c151 --> pbic
    c152 --> pbic
    bnsl --> pbic
    log --> pbic --> o154
    c151 --> pdiff
    c152 --> pdiff --> o155
```

Each step writes into its own folder `results/phase-1.5/<step>-<experiment>/`, and `make` saves
each script's console output next to it as a `*-log.txt` file.

## Walkthrough of the key pieces

### 1.5.3: from parent sets to CPDAGs

- `bnjoint.structures.to_bnlearn_modelstring` writes a structure in bnlearn's text format,
  `[child|parent1:parent2]` per node, e.g. `[a3|a4][a4|a1:a20]…`.
  `scripts/export_model_strings.py` writes one file per structure. R reads it with
  `model2network()`.
- `R/compare_structures.R`:
  - `classify_edges(dag_a, dag_b)` loops over every pair of nodes joined in *either* DAG. For
    each pair it records how each DAG and each CPDAG joins them (`a4->a3`, `a3-a4` =
    undirected, or `none`). From that it decides the `status`: same, reversed-equivalent
    (undirected in both CPDAGs), reversed-compelled (at least one CPDAG fixes the direction),
    only-gobnilp, only-hc. It also records `compelled_in` (both / gobnilp / hc), i.e. which
    CPDAG fixes the direction of a reversed edge, and `cpdag_same`.
  - `structure_metrics()` collects arc counts, the number of v-structures, `shd()` on CPDAGs
    (bnlearn's default) and on the DAGs, `hamming()` (skeletons only), and `compare()` on both
    DAGs and CPDAGs. In `compare(target, current)` we pass GOBNILP as `target`, so `fp` means
    "only in hc" and `fn` means "only in GOBNILP". Neither model is the truth.
  - `plot_cpdags()` draws both CPDAGs with the **same node positions**. The layout is computed
    once on the union of both skeletons by igraph's Kamada–Kawai algorithm, with a fixed seed.
    Edges are coloured by status, and an arrowhead means compelled.
  - `main()` first cross-checks two things, and stops if either fails: the DAG we built from the
    GOBNILP log equals GOBNILP's own `adjmat.txt`, and bnlearn's `cpdag()` equals GOBNILP's own
    `pdagadjmat.txt`.

### 1.5.4: the four BICs

- `R/score_bnlearn_bic.R` computes bnlearn's table-only BIC per node for both structures
  (`score(dag, data, type = "bic", by.node = TRUE)`). It writes the values with 17 significant
  digits so that no precision is lost on the way to Python.
- `bnjoint.network_scores`: `table_only_bic` is the sum of `bic_std`, and `two_stage_bic` is the
  sum of each node's winning BIC. `crosscheck_std_bic` puts the Python, bnlearn and scoring2a
  values of every family side by side. scoring2a's values come from the `.bnsl` file via
  `gobnilp_io.read_bnsl_scores`.
- `scripts/compare_bic.py` writes `bic-comparison.csv` (one row per structure) and
  `bic-crosscheck.csv` (one row per structure and node). It then **exits with an error if
  GOBNILP's table-only BIC is below hc's**. That cannot happen if everything is right, because
  GOBNILP is optimal for standard tables.

### 1.5.5: the CPT-type diff

- `bnjoint.structures.diff_cpt_types` joins the two CPT-type CSVs by variable and compares
  parent sets as *sets*. `scripts/diff_cpt_types.py` writes the CSV and prints a 2 × 2 count of
  same/different parents against same/different type.

## Why it is designed this way (and what was rejected)

- **Python reads the GOBNILP log; R only reads model strings.** The log parser exists once, in
  `bnjoint.gobnilp_io`, with tests. Rejected: a second parser in R (two copies that could
  drift), and building the R network from GOBNILP's `adjmat.txt` (that file has no variable
  names, and the hc structure has no such file, so the two structures would come in by
  different routes). `adjmat.txt` is still used, as an independent cross-check.
- **CPDAGs from bnlearn, checked against GOBNILP's own CPDAG.** bnlearn is what the paper
  used, and GOBNILP's `pdagadjmat.txt` is an independent implementation. Their agreement is
  checked on every run.
- **Node order from the variable-names file.** bnlearn sorts nodes alphabetically (a1, a10,
  a11, …), but GOBNILP's matrices and our CSVs use the data order (a1, a2, …). Every matrix in
  the R script is indexed by name in the data order. The first version used bnlearn's order and
  failed the GOBNILP cross-check ([report](../reports/phase-1.5.md#what-we-tried-that-didnt-work)).
- **igraph is not attached with `library()`.** igraph has its own `compare()`, which would hide
  bnlearn's. Its functions are called as `igraph::name`. bnlearn's `graphviz.compare()` was
  rejected because it needs the Bioconductor package Rgraphviz, which is not installed. igraph
  was already installed.
- **Status `reversed-compelled` plus a `compelled_in` column**, rather than more statuses. The
  five statuses are the ones the plan asked for. `compelled_in` keeps apart a reversal that
  both classes fix in opposite directions from one that only one class fixes
  ([explainer](../explainers/markov-equivalence-and-cpdags.md#3-worked-example-with-our-data-the-edge-between-a3-and-a4)).
- **No `results/structure-comparison.md`.** The research plan suggested one, but results are
  written up only in the phase report (CLAUDE.md, "where numbers live"). The results folder
  keeps the CSVs, the figure and the console logs.
- **The `.bnsl` score file is read but is not a Make prerequisite**, like the Phase 1
  structures (decision 60): listing it could make `make phase-1.5` rerun the 15-minute scoring.

## How to run it

```bash
make phase-1.5        # everything in Phase 1.5; re-runs only stages whose inputs changed
# or one step at a time (defaults are the paths above):
.venv/bin/python scripts/export_model_strings.py
Rscript R/compare_structures.R
Rscript R/score_bnlearn_bic.R
.venv/bin/python scripts/compare_bic.py      # last line: "Check passed: table-only BIC of GOBNILP >= hc"
.venv/bin/python scripts/diff_cpt_types.py
make test             # includes the R tests (tests/test_compare_structures_r.py)
```

Expected console results: `R/compare_structures.R` prints `TRUE` for both GOBNILP cross-checks.
`compare_bic.py` ends with "Check passed".

## How to change common things safely

- **Compare a different pair of structures** (e.g. a Phase 2 joint structure against hc): write
  its parent sets with `to_bnlearn_modelstring`, then call
  `Rscript R/compare_structures.R <model-string dir> <phase-1 dir> <varnames> <out dir>`. The
  script expects the file names `gobnilp-modelstring.txt` and `hc-modelstring.txt`. To compare
  other pairs, make the file names arguments rather than renaming files. The GOBNILP
  cross-check only applies to a GOBNILP structure that has its own `adjmat.txt`.
- **Change the figure** (colours, layout): edit `STATUS_STYLE` and `plot_cpdags()`. The tests do
  not compare the figure, only the CSVs.
- **Change a status definition**: change `classify_edges()`, then update
  `R/tests/test_compare_structures.R` and the expected counts in
  `tests/test_compare_structures_r.py`. A changed count is a changed result: it needs a decision
  log entry and a History line in the report.
