# Architecture: how the pieces connect

This is the map. Each stage has its own guide with the details:
[baseline-pipeline.md](baseline-pipeline.md), [scoring2a.md](scoring2a.md),
[cpt-scoring.md](cpt-scoring.md) (the CPT types on both structures) and
[structure-comparison.md](structure-comparison.md) (the structure comparisons, with their own
data-flow diagram). The function-level "how" is in the docstrings.

## Data flow of the baseline (`make baseline`)

```mermaid
flowchart TD
    raw["data/raw/BN-data.csv<br/>(Jirka, values -1/0/1)"]
    conv["scripts/convert_data.py<br/>→ bnjoint.io"]
    dat["data/processed/bn-data-44.dat<br/>+ bn-data-44-varnames.txt"]
    s2a["tools/scoring2a/scoring2a<br/>alpha 1, palim 9, prune, bic"]
    scores["data/processed/bn-data-44-bic.scores"]
    hdr["scripts/add_bnsl_header.sh"]
    bnsl["data/processed/bn-data-44-bic-fixed.bnsl"]
    gob["gobnilp -f … -s tools/gobnilp/gobnilp.set<br/>(built in ~/tools/gobnilp)"]
    log["results/baseline/2026-09-07-structures/gobnilp-std-run.log<br/>+ adjmat.* / pdagadjmat.*"]
    hc["R/bnlearn_hc.R"]
    hcout["results/baseline/2026-09-07-structures/bnlearn-hc-dag.csv"]

    raw --> conv --> dat --> s2a --> scores --> hdr --> bnsl --> gob --> log
    raw --> hc --> hcout
```

## Data flow of the baseline verification (`make baseline-verification`)

```mermaid
flowchart TD
    raw["data/raw/BN-data.csv"]
    log["results/baseline/2026-09-07-structures/gobnilp-std-run.log<br/>(read only)"]
    hcout["results/baseline/2026-09-07-structures/bnlearn-hc-dag.csv<br/>(read only)"]
    fit["scripts/fit_cpt_types.py --structure gobnilp | hc<br/>→ gobnilp_io / structures + cpt_scores"]
    c151["results/baseline-verification/2026-11-16-cpt-types-exact/<br/>cpt-type-summary.csv"]
    c152["results/baseline-verification/2026-11-16-cpt-types-hc-vs-table2/<br/>cpt-type-summary-hc.csv"]
    t2["data/reference/kybernetika-table2.csv"]
    cmp["scripts/compare_with_table2.py<br/>→ bnjoint.structures"]
    out["…/table2-comparison.csv"]

    s345["structure comparisons: export_model_strings.py → R/compare_structures.R,<br/>R/score_bnlearn_bic.R → compare_bic.py, diff_cpt_types.py"]
    o345["2026-11-16-cpdag-comparison/, 2026-11-16-bic-comparison/,<br/>2026-11-16-cpt-type-diff/"]

    raw --> fit
    log --> fit --> c151
    hcout --> fit --> c152
    c152 --> cmp
    t2 --> cmp --> out
    c151 --> s345
    c152 --> s345
    log --> s345
    hcout --> s345 --> o345
```

The detailed flow of the structure comparisons is in [structure-comparison.md](structure-comparison.md#data-flow-make-baseline-verification).

The baseline structures are inputs only: the Makefile reads them without listing them as
prerequisites, so `make baseline-verification` never rebuilds (rewrites) them
([repository entry 60](../repository.md#history-of-repository-changes)).

In words: the data is converted to scoring2a's format; scoring2a computes the BIC of every
candidate parent set (assuming STD tables); GOBNILP picks the best-scoring acyclic network
from those scores; the Python code then re-scores each chosen family with STD, MLR and OLR
and picks a type per node (the "two-stage" method of the [Kybernetika paper](../references.md#vomlel2026)). Separately,
bnlearn's hill-climbing learns the structure the paper used, for comparison.

## Where things live

| Layer | Folder | Rule |
|---|---|---|
| Original data | `data/raw/`, `data/reference/` | Read-only |
| Derived data | `data/processed/` | Rebuilt by `make` |
| Reusable Python | `src/bnjoint/` | All logic; one copy of each formula |
| Entry points | `scripts/` (Python, Bash), `R/` | Thin: parse arguments, call the package, print a summary |
| Other people's programs | `tools/` (source + settings); builds in `~/tools/` | Not edited; binaries not committed |
| Tests | `tests/` (R tests in `R/tests/`, run from pytest) | One file per module, plus regression tests on reported numbers |
| Outputs | `results/<topic>/<YYYY-MM-DD>-<experiment>/` | One folder per experiment, with a README; a superseded result is deleted and named in the report's History |
| Orchestration | `Makefile` | One target per stage |

## Python modules and who uses them

| Module | Used by | Depends on |
|---|---|---|
| `bnjoint.config` | everything | nothing |
| `bnjoint.io` | `convert_data.py`, `fit_cpt_types.py`, tests | `config` |
| `bnjoint.gobnilp_io` | `fit_cpt_types.py`, `export_model_strings.py`, `compare_bic.py`, tests | nothing |
| `bnjoint.structures` | `fit_cpt_types.py` (`--structure hc`), `compare_with_table2.py`, `export_model_strings.py`, `diff_cpt_types.py`, tests | pandas |
| `bnjoint.network_scores` | `compare_bic.py`, tests | pandas |
| `bnjoint.cpt_scores` | `fit_cpt_types.py`, tests | `config`, statsmodels |

## Make targets

`make help` lists them. `baseline` (the structures above), `baseline-verification` (CPT types
with the tie rule on both structures, the Table 2 comparison, and the CPDAG / BIC / CPT-type
comparison of the two structures), `smoke-test` (GOBNILP smoke test),
`provenance` (Jirka's R conversion check), `scoring2a` (compile), `test`, `lint`, `format`,
`inventory`. Make only re-runs a stage when one of its inputs changed; the dependency list of
each rule is in the `Makefile`, with comments.

## Why it is organized this way

- **Package + thin scripts** (rather than one long script per task): later phases score
  thousands of parent sets with the same STD/MLR/OLR code, so the math must be importable and
  tested, not copy-pasted. Rejected: keeping `fit_cpt_types.py` as one file (couldn't test or
  reuse it).
- **Makefile** (rather than a Bash pipeline script): it records the dependencies, so a changed
  input re-runs exactly the stages after it, and the 15-minute scoring step isn't repeated
  needlessly. Rejected: `run_gobnilp_pipeline.sh` (always re-ran everything, used `cd src`).
- **Editable install** (`pip install -e .`, rather than setting `PYTHONPATH`): `import bnjoint`
  then works from scripts, tests and notebooks without extra setup.
- **GOBNILP outside the repo**: it is someone else's 42 MB git repository; nesting it made a
  broken "submodule" pointer (repository entry 16).

## How to change common things safely

- **Add a new pipeline stage**: put the logic in a `src/bnjoint/` module with tests, add a thin
  script, add a Make rule with its inputs as prerequisites, write outputs to a new
  `results/<experiment>/` folder with a README.
- **Change a formula**: change it only in `cpt_scores.py`, run `make test`. If
  `test_regression.py` fails, a reported number changed. Find out why first; if the
  change is right, it needs a decision log entry, a new results folder and a History line in the
  report that reported the number (CONTRIBUTING.md).
- **Move a file**: `git mv`, update `config.py`/Makefile paths, update the folder READMEs, run
  `make inventory` and `make test`.
