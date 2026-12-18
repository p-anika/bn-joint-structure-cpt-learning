# Code guide: the baseline pipeline (`make baseline`)

**What it does.** Reproduces the two-stage baseline from `data/raw/BN-data.csv`:
(1) the exact BIC-optimal structure with STD tables (scoring2a + GOBNILP), (2) the best CPT
type per node on that structure, (3) the bnlearn hill-climbing structure for comparison.
`make baseline` runs stages 1–4 and 6; stage 5 is `make baseline-verification`, which writes to
`results/baseline-verification/`.
Results and their interpretation: [`docs/reports/baseline.md`](../reports/baseline.md).

## Data flow, stage by stage

The Make rules are in the `Makefile` under "baseline"; their numbers match these.

1. **Convert** — `scripts/convert_data.py` → `bnjoint.io.convert_bn_data`.
   Checks every value is −1/0/1, shifts them to 0/1/2 and writes `data/processed/bn-data-44.dat`
   (format in the `io` module docstring) and `bn-data-44-varnames.txt`.
2. **Score** — `tools/scoring2a/scoring2a bn-data-44.dat 1 9 prune 0 bic`. For each variable,
   computes the BIC of every parent set up to 9 parents that survives pruning, and writes them
   to `bn-data-44-bic.scores`. About 15 minutes; by far the slowest stage. How it works:
   [scoring2a.md](scoring2a.md). Argument meanings: `docs/setup.md` §6.
3. **Header** — `scripts/add_bnsl_header.sh` puts the variable names and `SCORES START` in
   front, giving `bn-data-44-bic-fixed.bnsl` (why: `docs/setup.md` §8).
4. **Search** — `gobnilp -f …bnsl -s tools/gobnilp/gobnilp.set`, run inside `results/baseline/2026-09-07-structures/`.
   GOBNILP turns "pick one parent set per variable, total score as high as possible, no
   cycles" into an integer linear program and solves it exactly with SCIP. The console output
   is saved as `gobnilp-std-run.log` (via `tee`, which shows output on screen and writes it to
   a file at once). GOBNILP also writes `adjmat.txt`/`.dot` (the DAG) and `pdagadjmat.txt`/`.dot`
   (its CPDAG) into the folder it runs in; in the matrices, row = parent and column = child.
5. **CPT types** — now `make baseline-verification`: `scripts/fit_cpt_types.py` reads the parent sets from
   the log (`bnjoint.gobnilp_io.parse_parent_sets`), fits STD, MLR and OLR per node with the
   tie rule (`bnjoint.cpt_scores.fit_cpt_types`; guide: [cpt-scoring.md](cpt-scoring.md)) and
   writes `results/baseline-verification/2026-11-16-cpt-types-exact/cpt-type-summary.csv`.
6. **hc** — `Rscript R/bnlearn_hc.R`: bnlearn `hc(score = "bic")` with `set.seed(1)`; writes the
   adjacency matrix `bnlearn-hc-dag.csv`.

The final line `make baseline` prints is GOBNILP's `objective value`; for the baseline it is
−64837.738627.

## Why it is designed this way

- **scoring2a + GOBNILP** rather than bnlearn alone: GOBNILP gives the *proven* optimum for
  the scores it is given; hill-climbing can stop at a local optimum. This exactness is what
  the project's joint learning builds on.
- **Parent sets read from the log**, not `bi.mat`: this GOBNILP never writes `bi.mat`
  (decision log entry 6). The parser checks that every variable appears exactly once.
- **Settings `1 9 prune 0 bic`**: decision log entry 5.
- **Run GOBNILP inside the output folder** so its automatic `adjmat.*` files land next to the
  log instead of cluttering the repo root.

## How to run

```bash
source .venv/bin/activate
make baseline                       # does only what is out of date
make baseline-verification         # CPT types (stage 5) on both structures + Table 2 check
make -B baseline                    # force everything in place (10-15 min; rewrites the reported log)
make -B baseline PROCESSED=/tmp/p OUT=/tmp/r   # check: rebuild everything elsewhere; the repo is not touched
make smoke-test                     # 5-second GOBNILP check on Jirka's small example
```

**Checking without touching the repo.** Redirect *both* `PROCESSED` and `OUT`. With `PROCESSED`
redirected, the Makefile also builds scoring2a inside it (`<PROCESSED>/bin/scoring2a`), so
`make -B` recompiles that copy and not `tools/scoring2a/scoring2a`. Recompiling the repo's copy
would make the repo's score file look out of date, and the next plain `make baseline` would
re-score and rerun GOBNILP in place ([repository entry 75](../repository.md#history-of-repository-changes)).

A forced run *in place* rewrites `results/baseline/2026-09-07-structures/gobnilp-std-run.log`.
Its timing numbers always differ from run to run; check that the objective and the `child:-{…}` lines are unchanged
(`git diff`), and don't commit a log whose only change is timings.

## How to change common things safely

- **Different palim or alpha**: change `PALIM`/`ALPHA` in the `Makefile` *and* write to a new
  results folder (`OUT=results/<new-experiment>` and a new `PROCESSED`), so the baseline files
  are not overwritten. Keep `config.py` in step.
- **A different data file**: pass `--csv`/`--dat` to `convert_data.py`; all variables must have
  3 states, or `K_STATES` and the `.dat` writer need generalizing.
- **A different GOBNILP build**: set `GOBNILP=/path/to/gobnilp` on the make command line.

## Problems met on the way

- **scoring2a's output is not a valid GOBNILP input on its own.** This GOBNILP build (commit
  `5441edf`) rejected the `.scores` file. Its reader needs two extra lines first: the variable
  names and `SCORES START`. I found this in GOBNILP's example `scores/chest_100_1_3.bnsl`, which
  Jirka pointed to on Aug 12, and in its reader's source. `scripts/add_bnsl_header.sh` writes
  them ([`setup.md` §8](../setup.md#8-the-bnsl-header-gobnilp-needs)).
- **Jirka's way of calling GOBNILP no longer works.** `gobnilp file.bnsl`, as in his
  `script-data24-1` for GOBNILP 1.6.3, fails on this version: the input needs `-f`. His
  `gobnilp.set` asks for an adjacency-matrix file, `bi.mat`, through a parameter this version
  doesn't know, so `bi.mat` is never written and the parent sets are read from the console log
  instead (decision 6; [`setup.md` §7d](../setup.md#7-scip-and-gobnilp-exact-structure-search)).
  I did not rebuild his GOBNILP 1.6.3 / SCIP 3.2.1, which is from 2016 and hard to build
  (decision 3).
- **A check rebuild touched the repository** (2026-12-17), and **editing a comment made make
  want to rebuild everything**: both are described in
  [`repository.md`](../repository.md#surprises).
