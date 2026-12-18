# Project conventions

How this repository is organized and maintained: the layout, the naming, the documentation
system, the git workflow and the rules every change follows. The project itself is described
in the [README](README.md).

## Repository layout

```
README.md  CONTRIBUTING.md  requirements.txt  requirements-dev.txt  pyproject.toml
Makefile  .gitignore  .gitattributes
data/raw/            Jirka's original files, exactly as received. Read-only.
data/processed/      files derived by scripts (.dat, .scores, .bnsl). Regenerable.
data/reference/      tables typed in from papers (e.g. Table 2 of the Kybernetika paper)
src/bnjoint/         the Python package: all reusable code
scripts/             thin command-line entry points that call src/bnjoint; one job per script
R/                   R scripts (bnlearn: hill-climbing, CPDAGs, BIC); tests in R/tests/
tools/scoring2a/     de Campos's scoring2a.c and notes; tools/gobnilp/gobnilp.set
tests/               pytest tests, one file per module plus regression tests
results/<topic>/<YYYY-MM-DD>-<experiment>/   one folder per experiment, with a README
docs/                documentation (see "Documentation" below)
papers/              local PDF copies of papers. Git-ignored: never committed (public repo,
                     copyrighted). Cite through docs/references.md.
```

External builds (SCIP, GOBNILP) live outside the repo (`~/tools/`); `docs/setup.md` says how to
build them.

## Naming

- **Topics** name the stages of the project: `baseline` (Aug–Sep 2026),
  `baseline-verification` (Nov–Dec 2026), then `joint-scoring`, `pruning-theory`,
  `pruning-experiments`, `heuristic-fallback` (only if needed) and `second-dataset`. The same
  topic name is used for the report (`docs/reports/<topic>.md`), the results folder
  (`results/<topic>/`) and the Make target (`make <topic>`).
- **Dates** show when: results folders are `results/<topic>/<YYYY-MM-DD>-<experiment>/`, dated
  by the run that produced the committed files; progress updates are
  `docs/updates/<YYYY-MM-DD>-email-<n>.md`. YYYY-MM-DD sorts in time order.
- Explainers and reading notes have no numbers in their names; reading notes are named by
  their key in `docs/references.md`. Python module and test names use underscores.
- The old names (Phase 1, Phase 1.5, step 1.5.3, …) still appear in the experiment and decision
  logs, which keep the names of their time. The table in
  [`docs/repository.md`](docs/repository.md#old-and-new-names) maps them to the new ones.

## Documentation

Three kinds of documentation, each with one reader and one job. Each fact lives in one place,
and other documents link to it.

| Kind | Reader | Files | Voice |
|---|---|---|---|
| **Research record**: everything needed to write the paper without going back | Anika, and Jirka when he wants detail | `docs/reports/<topic>.md`, `docs/decision-log.md` (method decisions), `docs/experiment-log.md`, `docs/paper-material/` (`methods-notes.md`, `paper-claims.md`), `docs/theory/`, `docs/reading-notes/`, `docs/references.md` + `.bib`, `docs/setup.md` (software versions), `results/` | First person ("I"); "we" in `paper-material/`, because the paper is co-authored |
| **Progress updates**: what was done since the last email | Jirka; Anika to catch up | `docs/updates/<date>-email-<n>.md` | First person |
| **Explanations**: concepts and code for a beginner | Anika | `docs/explainers/`, `docs/code-guide/`, `docs/glossary.md`, docstrings and comments | Second person ("you") in explainers |

Plus [`docs/repository.md`](docs/repository.md): how the repository works, and a one-line
history of its changes.

**What each document holds**

- **Report** (one per topic, its date range in the title): a 3-sentence summary; one section per
  piece of work, titled by what was done, with its date (e.g. "CPDAG comparison (2026-11-16)"):
  goal, what I did, results with exact numbers and the file each comes from, figures; then
  "What I tried that didn't work", "Surprises", "History" (reported numbers that changed: old
  value, why, `git show` command), "Open questions" and "Assumptions to confirm". A closing
  section with nothing to say says so in one line, or points to the report that holds it.
  Research dead ends belong here; coding problems belong in the code guide of that stage, and
  setup and build lessons in `docs/setup.md`.
- **Decision log**: method decisions only (data, scoring, fitting, structure learning, pruning,
  Jirka's confirmations). Each entry: date, decision, why, alternatives considered, decided by.
  Append-only; numbers are never reused; a replaced entry gets a Status line.
- **Repository history** (`docs/repository.md`): one table row per repository or process change
  (files, tools, tests, git, documentation): number, date, what changed, why. Its numbers and
  the decision log's come from one sequence: a new entry in either takes the next number after
  the highest in both.
- **Experiment log**: one row per run that produced a number, including failed runs: date,
  commit, exact command, inputs, output folder, headline result, notes. Append-only.
- **Progress update**: at most about 600 words: the date range, what I did, the key results
  (each linked to its report section), problems and how I solved them, decisions, questions for
  Jirka, next steps. **Frozen once sent**: never edited afterwards; a correction goes in the next
  update.
- **Methods notes**: paper-style paragraphs saying exactly what was done (data, parameters,
  software, procedure). No results.
- **Paper claims**: each sentence for the paper, with its numbers, a link to the evidence, and a
  status (draft / checked by Anika / agreed with Jirka).
- **Explainer** (one concept, at most about 1200 words): plain definition; why it matters here;
  a worked example with real numbers from our data; where it is in the code; common confusions;
  3–5 questions with answers. It starts with a line linking its terms to the glossary. The
  reading order lives only in `docs/explainers/README.md`.
- **Code guide** (one per pipeline stage, plus `ARCHITECTURE.md`): what the stage does, how data
  flows, the key functions, why it is built this way and what was rejected, how to run it, how
  to change it safely, and coding problems met on the way.
- **Docstrings**: every module (purpose, inputs, outputs, how to run, the math with paper
  equation numbers when known for sure) and every function (arguments, return value, an
  example); comments on any line a beginner would not understand.
- **Reading notes**: one page per paper, written from the paper itself: the problem, the key
  result in plain words, what this project reuses or extends.
- **Glossary**: a one-line definition of every term, linking to where it is explained.

**Where numbers live.** Result numbers appear only in reports, the experiment log, progress
updates (frozen snapshots), tests, `paper-claims.md`, explainers' worked examples, and as the
expected output printed next to a check command. Everywhere else, link to the report.

**Writing.** Plain, complete sentences; first person in the research record and the updates.
As few bold labels and parenthetical cross-references as possible. Every number traceable to a
file. Documents describe the current state, with no "update:" notes; git keeps old versions,
and the logs and History sections keep the history. Never invent results, citations or equation
numbers; if something is unverified, say so.

## The routine

**Every piece of work**
- Tests first for any scoring, fitting, structure or pruning code.
- Docstrings and comments in every file touched; the code guide updated when code changed.
- One experiment-log row per run that produced a number.
- A report section, in the first person.
- A decision-log entry only for a method decision. A repository change gets one line in
  `docs/repository.md`.
- `methods-notes.md` and `paper-claims.md` only when the work adds a method or a claim.
- An explainer only for a new concept; new glossary terms.
- READMEs of every folder whose contents changed.
- Checks: `make test`, `make lint`, `make inventory`, and `make baseline` (it must print
  −64837.738627) whenever pipeline code changed. If any result differs from what is expected,
  stop and find out why before going further; never "fix" a surprising number without
  understanding it.
- One independent hand-check of every new headline number: recompute it a different way (from
  raw counts in a spreadsheet, from the paper, or by reasoning on a small example).

**Before every email**
- One progress update in `docs/updates/`, linking to the report sections.
- Commit it, tag the commit `email-<n>`, and use links to that tag in the email, so they keep
  showing what Jirka was sent.

**End of every topic**
- The report's summary; the inventory check (`make inventory`).

## Git

- Work on a local branch named after the task (e.g. `cpdag-comparison`); branches are never
  pushed, so unapproved work can be thrown away.
- After review: `git merge --squash` into `main`, one commit per piece of work, with a message
  saying what was done; push `main`; delete the branch.
- GitHub shows only `main`, plus the `email-<n>` tags.

## Code

- Reusable logic lives in `src/bnjoint/`, never copied between scripts. One copy of the math:
  STD/MLR/OLR scoring lives in `src/bnjoint/cpt_scores.py`.
- Scripts take command-line arguments (argparse) and contain no absolute paths; shared paths
  and constants live in `src/bnjoint/config.py`.
- Small, single-purpose functions with clear names, type hints and docstrings.
- Python is formatted with `ruff format` and checked with `ruff check`; R kept tidy and
  commented.
- Python dependencies pinned in `requirements.txt`; R package versions recorded in
  `docs/setup.md`.
- One Make target per pipeline stage, so any result can be reproduced with one command.
- Every results folder has a `README.md` saying which command and commit produced it.
- When reorganizing, re-run the affected pipeline and confirm the numbers are unchanged before
  merging.

## Conventions

- BIC (paper eq. 7/9): BIC = LL − (log N / 2) × params. Higher is better. Natural log.
- Parameters with k = 3 states and n parents: STD (k−1)k^n, MLR (k−1)(1 + n(k−1)), OLR
  (k−1) + n.
- CPT-type ties: scores within 1e-6 are tied; ties go to STD, then OLR, then MLR.
- Data: `BN-data.csv`, 44 variables (a1–a30, d1–d14), 1661 rows, values −1/0/1.
- Languages: Python (data, scoring, fitting, pruning), R with bnlearn (structure comparison,
  CPDAGs, inference), Bash and Make (pipelines); C only if Python is too slow.
- Environment: WSL2 Ubuntu, Python virtual environment `.venv/`, GOBNILP on the PATH. Run GOBNILP
  as `gobnilp -f <file>.bnsl -s tools/gobnilp/gobnilp.set`; score files need the header added by
  `scripts/add_bnsl_header.sh`.

## Rules

- Never modify `data/raw/`. It holds Jirka's original files exactly as received, with a README
  listing each file, the email it came from and its SHA-256 checksum. Derived files go to
  `data/processed/` or `results/`.
- Never weaken, skip or delete a test to make it pass. If a test fails, report it.
- Never call a pruning rule "safe" unless a test shows the pruned list gives the same GOBNILP
  optimum as the unpruned list.
- Ask before installing packages, deleting files, or changing the research plan.
- No compiled binaries in git. Never commit a regenerated copy of a data file just to prove it
  matches: write it to a git-ignored scratch folder and record the SHA-256 match in a README.
- Every tracked file is intentional and listed in its folder's README: what it is, where it
  came from, and whether it is an original, a derived file (with the command that regenerates
  it) or a historical record. Derived files that are not needed are deleted, and so are
  superseded results; the report's History names the commit that holds them.
- One source of truth per topic. No outdated notes or duplicate guides: merge what is still
  correct into the current document and delete the rest. Record every deleted file in
  `docs/repository.md` with the last commit where it existed.
- Research history is never deleted: what was tried, what failed, dead ends, bugs found,
  surprising results and why the approach changed live in the experiment log, the decision log,
  and each report's "What I tried that didn't work".
- When a number that was reported to Jirka or in a committed report changes, add one line to
  that report's History section (old value, why it changed, the `git show` command for the old
  version) and a decision-log entry.
