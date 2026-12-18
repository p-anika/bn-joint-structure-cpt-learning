# BN Joint Structure + CPT-Type Learning

Learning a Bayesian network's structure and each node's CPT type (STD, MLR or OLR) together,
with safe pruning rules. Research project with Dr. Jiří Vomlel (UTIA, Prague).

The baseline ([Vomlel, Kybernetika 2026](docs/references.md#vomlel2026)) learns the structure with standard tables (STD) and
only then picks a CPT type per node. This project scores every candidate parent set with
max(BIC_STD, BIC_MLR, BIC_OLR) and lets GOBNILP find the optimal structure for that joint
score. The research contribution is new pruning rules that skip parent sets which cannot be
optimal. The step-by-step plan is [`docs/research-plan.md`](docs/research-plan.md).

**Where it stands:** Phase 1 (the two-stage baseline with an exact structure) and Phase 1.5
(checking that baseline against the paper and comparing the exact and hill-climbing
structures) are complete; their results are in the reports linked below. Phase 2 (joint
scoring) is next.

## Setup

Full instructions (WSL2, Python, R, SCIP, GOBNILP, scoring2a): [`docs/setup.md`](docs/setup.md).
Short version, once SCIP and GOBNILP are built:

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
make test            # all tests pass
make test-data24     # GOBNILP works: objective value -3411.597651
```

## How to run each phase

| Phase | Command | Output | Report |
|---|---|---|---|
| 1: two-stage baseline structures (exact GOBNILP structure, hc comparison) | `make phase-1` (~10–15 min from scratch; prints `objective value -64837.738627`). Rewrites the reported `results/phase-1/` files, so for a check run it into scratch: `make -B phase-1 PROCESSED=scratch/p OUT=scratch/r` (redirect both folders; the run then writes only inside `scratch/`, which git ignores, including its own scoring2a build, and a plain `make phase-1` afterwards still has nothing to do) | `results/phase-1/` | [`docs/reports/phase-1.md`](docs/reports/phase-1.md) |
| 1.5: checking the baseline (data provenance, tie rule, CPT types on the GOBNILP and hc structures, hc vs. the paper's Table 2, CPDAG / BIC / CPT-type comparison of the two structures) | `make phase-1.5` (~30 s; prints 16/24/4 for GOBNILP, 19/22/3 with 44/44 nodes matching Table 2, `TRUE` for both GOBNILP cross-checks, and `Check passed: table-only BIC of GOBNILP >= hc`). Needs R with bnlearn and igraph | `results/phase-1.5/` | [`docs/reports/phase-1.5.md`](docs/reports/phase-1.5.md) |
| later phases | added as each phase starts | | `docs/reports/phase-<n>.md` |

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
| [`results/`](results/README.md) | One folder per experiment |
| [`docs/`](docs/README.md) | Plan, setup, glossary, logs, code guides, explainers, reports, theory, reading notes, paper material ([which document does what](docs/README.md#which-document-does-what)) |

Files in this folder:

| File | What it is |
|---|---|
| `README.md` | This file |
| `CLAUDE.md` | Working rules for Claude Code in this repo (written by Anika) |
| `Makefile` | One target per pipeline stage (`make help`) |
| `pyproject.toml` | Declares the `bnjoint` package; ruff and pytest settings |
| `requirements.txt` | Pinned Python packages for the research code (+ the package itself) |
| `requirements-dev.txt` | `requirements.txt` + pytest and ruff |
| `.gitignore` | Files git never tracks (virtual environment, builds, scratch) |
| `.gitattributes` | Line-ending rules: LF for our files, Jirka's originals untouched |

Not in git: `.venv/` (Python environment), `scratch/` (throwaway outputs such as
`make provenance`'s rebuilt data copy), `docs/tasks/` (plans for steps awaiting approval),
`papers/` (local PDF copies of papers; never commit them, citations are in
[`docs/references.md`](docs/references.md)).

Start here if you are new: the [explainers](docs/explainers/README.md) in their reading order
(Bayesian networks → BIC → CPT types → exact search → CPDAGs → the whole pipeline), with the
[glossary](docs/glossary.md) for single terms; then
[`docs/code-guide/ARCHITECTURE.md`](docs/code-guide/ARCHITECTURE.md) for how the code fits
together.
