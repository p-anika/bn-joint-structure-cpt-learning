# BN Joint Structure + CPT-Type Learning

Learning a Bayesian network's structure and each node's CPT type (STD, MLR or OLR) together,
with safe pruning rules. Research project by Anika with Dr. Jiří Vomlel (UTIA, Prague).

[Vomlel (Kybernetika 2026)](docs/references.md#vomlel2026) learns a network's structure with
standard tables (STD) only, and then picks the best CPT type per node: a standard table,
multinomial logistic regression (MLR) or ordinal logistic regression (OLR). This project learns
the structure and the CPT types **jointly**: every candidate parent set is scored with
max(BIC_STD, BIC_MLR, BIC_OLR), and GOBNILP finds the structure that is optimal for that score.
The research contribution is new **safe pruning rules**: rules that skip parent sets that cannot
be optimal, so that the joint score can be used with larger parent sets.

## Roadmap

| Topic | Goal | Status |
|---|---|---|
| `baseline` (Aug–Sep 2026) | Reproduce the paper's two-stage method on its data, with the structure learned by exact search (scoring2a + GOBNILP) instead of hill-climbing | Done: [report](docs/reports/baseline.md) |
| `baseline-verification` (Nov–Dec 2026) | Check the baseline: data provenance, a tie-breaking fix, reproducing the paper's Table 2, and comparing the exact and hill-climbing structures (CPDAGs, BIC, CPT types) | Done: [report](docs/reports/baseline-verification.md) |
| `joint-scoring` | Score parent sets of up to 2–3 parents with the best of STD, MLR and OLR, and let GOBNILP pick structure and types together. With at most 2 parents the two-stage model is one of the candidates, so any gain over it is a proven improvement. Also measure how the number of parent sets and the time grow with the parent limit. | Next |
| `pruning-theory` | Find and prove at least one new rule that safely skips MLR/OLR fits, or whole groups of parent sets, before they are scored. This is an open problem: [Vomlel, Kratochvíl & Kratochvíl (IJAR 2023)](docs/references.md#vomlel2023), Sec. 5, did joint learning for noisy-OR models and could not find such rules. | Planned |
| `pruning-experiments` | Use the rules while enumerating parent sets, reach larger parent limits with exact optimality kept, and measure sets evaluated, fits skipped, runtime and optimal BIC | Planned |
| `heuristic-fallback` | Only if the rules are too weak: a heuristic search with a guarantee | If needed |
| `second-dataset` | Evidence beyond one dataset: a second dataset, cross-validation, synthetic data | Planned |

The paper is written with Jirka at the end, from the research record in `docs/` (see
[the documentation map](docs/README.md)).

## Setup

Full instructions (WSL2, Python, R, SCIP, GOBNILP, scoring2a): [`docs/setup.md`](docs/setup.md).
Short version, once SCIP and GOBNILP are built:

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
make test          # all tests pass
make smoke-test    # GOBNILP works: objective value -3411.597651
```

## How to reproduce each result

| Topic | Command | Output | Report |
|---|---|---|---|
| `baseline`: the exact (GOBNILP) and hill-climbing structures | `make baseline` (10–15 min from scratch; prints `objective value -64837.738627`) | `results/baseline/` | [`baseline.md`](docs/reports/baseline.md) |
| `baseline-verification`: CPT types on both structures, Table 2 check, CPDAG / BIC / CPT-type comparison | `make baseline-verification` (about 30 s; prints 16/24/4 for GOBNILP, 19/22/3 with 44/44 nodes matching Table 2, `TRUE` for both GOBNILP cross-checks, and `Check passed: table-only BIC of GOBNILP >= hc`). Needs R with bnlearn and igraph | `results/baseline-verification/` | [`baseline-verification.md`](docs/reports/baseline-verification.md) |

**Checking without touching the committed files.** `make -B baseline` would rewrite the
reported files in `results/baseline/`. To check that everything rebuilds, redirect both
folders into the git-ignored `scratch/`:
`make -B baseline PROCESSED=scratch/p OUT=scratch/r`. The run then writes only inside
`scratch/`, including its own scoring2a build, and a plain `make baseline` afterwards still has
nothing to do.

`make help` lists all targets. Other checks: `make provenance` (Jirka's R code reproduces
`BN-data.csv`), `make lint`, `make inventory` (every tracked file is documented).

## Repository map

| Path | What it is |
|---|---|
| [`data/`](data/README.md) | `raw/` Jirka's originals (read-only), `processed/` derived files, `reference/` tables from papers |
| [`src/bnjoint/`](src/bnjoint/README.md) | The Python package: all reusable code |
| [`scripts/`](scripts/README.md) | Thin command-line entry points |
| [`R/`](R/README.md) | R scripts (bnlearn) |
| [`tools/`](tools/README.md) | scoring2a source and GOBNILP settings (builds live outside the repo) |
| [`tests/`](tests/README.md) | pytest tests |
| [`results/`](results/README.md) | One dated folder per experiment, grouped by topic |
| [`docs/`](docs/README.md) | Research record, progress updates and explanations ([documentation map](docs/README.md)) |

Files in this folder:

| File | What it is |
|---|---|
| `README.md` | This file |
| `CONTRIBUTING.md` | Project conventions: layout, naming, documentation, routine, git, rules |
| `Makefile` | One target per pipeline stage (`make help`) |
| `pyproject.toml` | Declares the `bnjoint` package; ruff and pytest settings |
| `requirements.txt` | Pinned Python packages for the research code (+ the package itself) |
| `requirements-dev.txt` | `requirements.txt` + pytest and ruff |
| `.gitignore` | Files git never tracks (virtual environment, builds, scratch) |
| `.gitattributes` | Line-ending rules: LF for my files, Jirka's originals untouched |

Not in git: `.venv/` (Python environment), `scratch/` (throwaway outputs, such as check
rebuilds), `docs/tasks/` (plans waiting for approval), `papers/` (local PDF copies of papers;
never commit them, citations are in [`docs/references.md`](docs/references.md)).

New here? Read the [explainers](docs/explainers/README.md) in their reading order (Bayesian
networks → BIC → CPT types → exact search → CPDAGs → the whole pipeline), using the
[glossary](docs/glossary.md) for single terms, then
[`docs/code-guide/ARCHITECTURE.md`](docs/code-guide/ARCHITECTURE.md) for how the code fits
together.
