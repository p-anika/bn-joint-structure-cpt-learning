# docs/: the project's documentation

Three kinds of documentation, each with one reader and one job (the rules for each are in
[`CONTRIBUTING.md`](../CONTRIBUTING.md#documentation)). Each fact lives in one place; everything
else links to it.

## 1. Research record: everything needed to write the paper

For me, and for Jirka when he wants the detail. Written in the first person; the paper material
in "we".

| Path | What it holds |
|---|---|
| [`reports/`](reports/) | One report per topic: what I did, results with exact numbers and the file each comes from, what didn't work, surprises, history of changed numbers, open questions. [`baseline.md`](reports/baseline.md) (Aug–Sep 2026), [`baseline-verification.md`](reports/baseline-verification.md) (Nov–Dec 2026). |
| [`decision-log.md`](decision-log.md) | Every method decision: what, why, alternatives, who decided. Append-only. |
| [`experiment-log.md`](experiment-log.md) | Every run that produced a number: date, commit, command, inputs, output, result. Append-only. |
| [`paper-material/methods-notes.md`](paper-material/methods-notes.md) | Paper-style paragraphs saying exactly what was done (data, settings, software, procedure). No results. |
| [`paper-material/paper-claims.md`](paper-material/paper-claims.md) | Each sentence for the paper, with its numbers, a link to the evidence and its status. |
| [`theory/`](theory/README.md) | Statements and proofs. |
| [`reading-notes/`](reading-notes/README.md) | One page per paper this project builds on. |
| [`references.md`](references.md), [`references.bib`](references.bib) | Every paper and software package relied on: citation, use, how it was verified (BibTeX with the same keys). |
| [`setup.md`](setup.md) | How to rebuild the environment, and the software versions in use (the only place for them). |

The results themselves are in [`../results/`](../results/README.md).

## 2. Progress updates: what was done since the last email

For Jirka, and for me to catch up. One page per email, frozen once sent.

| Path | What it holds |
|---|---|
| [`updates/`](updates/README.md) | One update per email, named by date: `2026-12-17-email-3.md`, … |

## 3. Explanations: concepts and code for a beginner

For me.

| Path | What it holds |
|---|---|
| [`explainers/`](explainers/README.md) | One concept each, with a worked example from our data; reading order in the README. Start here. |
| [`glossary.md`](glossary.md) | One-line definitions of every term, linking to where it is explained. |
| [`code-guide/ARCHITECTURE.md`](code-guide/ARCHITECTURE.md) | Map of how modules, scripts, Make targets and data connect. |
| [`code-guide/baseline-pipeline.md`](code-guide/baseline-pipeline.md) | The baseline pipeline (`make baseline`): converting, scoring, GOBNILP, hill-climbing. |
| [`code-guide/scoring2a.md`](code-guide/scoring2a.md) | What de Campos's `scoring2a.c` does, including its pruning. |
| [`code-guide/cpt-scoring.md`](code-guide/cpt-scoring.md) | STD/MLR/OLR scoring, the tie rule and the Table 2 check. |
| [`code-guide/structure-comparison.md`](code-guide/structure-comparison.md) | Comparing the two structures: CPDAGs, BICs, CPT types. |

The exact details (arguments, formulas, examples) are in the docstrings, next to the code.

## The repository itself

[`repository.md`](repository.md): how the repository keeps results reproducible, the table of
old and new names, and a one-line history of repository changes and deleted files.

Not in git: `tasks/` (plans waiting for approval), `research-plan.md` (my local plan), and the
paper PDFs in `../papers/` (never committed: the repo is public and most are copyrighted).
