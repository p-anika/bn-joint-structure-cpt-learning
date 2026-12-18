# The repository: how it works and how it got this way

No research results here. This page says how the repository keeps every result reproducible
and traceable, and records, one line each, how it changed. The rules themselves are in
[`CONTRIBUTING.md`](../CONTRIBUTING.md). The research checks that came out of this work (data
provenance, full rebuilds from the raw data) are in the
[baseline-verification report](reports/baseline-verification.md#data-and-reproducibility-2026-11-15).

## How it works now

- **Original data are read-only and checksummed.** Jirka's files sit in `data/raw/` exactly as
  received, each with its email date and SHA-256 in `data/raw/README.md`. `.gitattributes`
  stops git from converting their Windows (CRLF) line endings, which would change their bytes.
- **One command per stage.** `make baseline` and `make baseline-verification` rebuild every
  result from the raw data; make re-runs only the stages whose inputs changed.
- **Checks never touch what they check.** `make -B baseline PROCESSED=<scratch>/p
  OUT=<scratch>/r` rebuilds everything into a scratch folder, including its own scoring2a
  binary, so it can be compared byte for byte with the committed files. Every rebuild so far
  has been byte-identical ([report](reports/baseline-verification.md#rebuild-from-the-raw-data)).
- **Reported numbers are pinned by tests.** `tests/test_regression.py` checks that the code
  still produces the reported CSVs byte for byte and the reported BICs to the last digit (one
  check reads the September CSV from git). `make test` also runs the R tests.
- **Every tracked file is documented.** `make inventory` lists any tracked file that its
  folder's README does not mention.
- **Programs from other people** (scoring2a, GOBNILP's settings) are kept as source in `tools/`;
  GOBNILP and SCIP are built outside the repository, in `~/tools/` ([setup](setup.md)). No
  compiled binaries are committed. Compiling `scoring2a.c` here gives the same SHA-256
  (`2be2f069…`) as the binary that was committed in September, so the build is deterministic on
  this machine. Jirka's own compiled `scoring2a` differs (`3dc618b6…`); its checksum is kept in
  `data/raw/README.md`.

## Old and new names

Until December 2026 the work was named by the phases and steps of my research plan. Since
2026-12-17 it is named by topic and date (`CONTRIBUTING.md`, "Naming"). The experiment log and
the decision log keep the old names; this table translates them.

| Old name | New name |
|---|---|
| Phase 1 | `baseline` |
| Phase 1.5 (steps 1.5.0–1.5.7) | `baseline-verification` |
| Phases 2–6 of the plan | `joint-scoring`, `pruning-theory`, `pruning-experiments`, `heuristic-fallback`, `second-dataset` |
| step 1.5.0 (data and reproducibility) | report section "Data and reproducibility" |
| step 1.5.1 | "CPT types on the exact structure" |
| step 1.5.2 | "CPT types on the hill-climbing structure vs. Table 2" |
| step 1.5.3 | "CPDAG comparison" |
| step 1.5.4 | "BIC comparison" |
| step 1.5.5 | "CPT-type differences" |
| steps 1.5.6–1.5.7 | documentation work (README, cleanup, explainers); recorded here |
| `results/phase1/`, then `results/phase-1/` | `results/baseline/2026-09-07-structures/` |
| `results/phase1.5/`, then `results/phase-1.5/` | `results/baseline-verification/` |
| `…/1.5.1-gobnilp-tie-fix/` | `…/2026-11-16-cpt-types-exact/` |
| `…/1.5.2-hc-vs-table2/` | `…/2026-11-16-cpt-types-hc-vs-table2/` |
| `…/1.5.3-cpdag-comparison/` | `…/2026-11-16-cpdag-comparison/` |
| `…/1.5.4-bic-comparison/` | `…/2026-11-16-bic-comparison/` |
| `…/1.5.5-cpt-type-diff/` | `…/2026-11-16-cpt-type-diff/` |
| `results/data-provenance/` | `results/baseline-verification/2026-11-15-data-provenance/` |
| `results/test-data24/` | `results/setup-checks/2026-08-18-gobnilp-smoke-test/` |
| `docs/reports/phase-1.md`, `phase-1.5.md` | `docs/reports/baseline.md`, `baseline-verification.md` |
| `docs/reports/infrastructure.md` | this file |
| `docs/code-guide/phase-1-pipeline.md` | `docs/code-guide/baseline-pipeline.md` |
| `make phase-1`, `make phase-1.5`, `make test-data24` | `make baseline`, `make baseline-verification`, `make smoke-test` |
| `config.PHASE1_*`, `config.STEP15x_*` | `config.BASELINE_*`, `config.CPT_EXACT_*`, `CPT_HC_*`, `CPDAG_*`, `BIC_*`, `TYPE_DIFF_*` |

The run logs inside the results folders (`fit-log.txt`, `comparison-log.txt`, …) print the
folder names of the run that wrote them.

## History of repository changes

One line per repository or process decision. The numbers continue the decision log's
numbering; the full text of entries up to 75 is in `git show 4388bb0:docs/decision-log.md`.

| # | Date | What changed | Why |
|---|---|---|---|
| 1 | Aug 2026 | Work in WSL2 Ubuntu | scoring2a and GOBNILP/SCIP are documented and tested on Linux |
| 4 | 2026-08-18 | A variable-names line and `SCORES START` added to every score file (`scripts/add_bnsl_header.sh`) | This GOBNILP's reader requires them; Jirka confirmed the format (Aug 12, pointing to `chest_100_1_3.bnsl`) |
| 14 | 2026-11-15 | Jirka's program files in `tools/` (scoring2a source and notes, `gobnilp.set`) | They are tools, not data |
| 16, 39 | 2026-11-15 | GOBNILP source taken out of the repo; built in `~/tools/gobnilp/`, `~/.local/bin/gobnilp` re-pointed | It is someone else's git repository; nested, it became a broken submodule pointer |
| 17 | 2026-11-15 | pytest and ruff pinned in `requirements-dev.txt` | Keeps tools apart from what the research code needs |
| 18 | 2026-11-15 | `docs/setup.md` is the only setup guide, written from what actually worked | Old guides had GOBNILP commands that fail with this build |
| 22 | 2026-11-15 | Old baseline notes moved to the baseline report (superseded in part by 63) | Reports live in `docs/reports/` |
| 23–27 | 2026-11-15 | Old plan files deleted (`project-task-list.md`, `phase-0/1-detailed-steps.md`, `docs/bnsl_header.md`, `docs/prompts/`); what was still correct moved to the decision log, `setup.md` and the scoring2a code guide | One plan, one setup guide |
| 28 | 2026-11-15 | Local work branches, one squash commit per piece of work on `main` | GitHub shows only `main`; unapproved work can be thrown away |
| 29, 36 | 2026-11-15 | No compiled binaries in git; scoring2a built from source (`make scoring2a`) | Binaries can't be read or diffed; the rebuild has the old binary's SHA-256 |
| 30, 46 | 2026-11-15 | Every tracked file listed in its folder's README; `make inventory` checks it | Every file is intentional and explained |
| 31 | 2026-11-15 | Repository moved to the current layout with `git mv` | Originals can't be confused with derived files |
| 32, 33 | 2026-11-15 | One results folder per experiment; GOBNILP's own DAG and CPDAG files kept | Later work adds folders instead of mixing files; the CPDAG comparison cross-checks against GOBNILP's files |
| 34, 35, 37 | 2026-11-15 | Duplicates deleted (a `.jkl` copy, untracked copies in `data/raw/`) and `run_gobnilp_pipeline.sh` replaced by the Makefile | One copy of each file; one way to run each stage |
| 38 | 2026-11-15 | `docs/tasks/` git-ignored | Plans waiting for approval are scratch |
| 40 | 2026-11-15 | Python code split into the package `src/bnjoint/` plus thin scripts; numbers kept bit-identical | One tested copy of the math |
| 41, 42 | 2026-11-15 | Package installed in editable mode; only imported packages pinned | `import bnjoint` works everywhere; no 100 unused pins |
| 43 | 2026-11-15 | `.gitattributes`: LF for our files, bytes never changed for Jirka's | His files are CRLF; converting them would change their checksums |
| 44 | 2026-11-15 | Makefile output folders can be redirected | Check rebuilds go to scratch, never over reported files |
| 47 | 2026-11-15 | No `docs/archive/`, no results notes outside reports | Outdated documents are deleted, not archived |
| 48, 49 | 2026-11-15 | Setup facts and software versions only in `setup.md` | One source of truth |
| 50 | 2026-11-15 | `make provenance` writes its rebuilt data copy to the git-ignored `scratch/` | Regenerated data copies are never committed |
| 51 | 2026-11-15 | Empty untracked `notebooks/` folder removed | No unused folders |
| 54 | 2026-11-15 | Paper PDFs in the git-ignored `papers/`; citations once in `references.md` and `.bib`, with how each was verified | The repo is public and the PDFs are copyrighted |
| 57 | 2026-11-16 | Results of the verification work in their own folders; `results/phase1/` frozen as the record of what Jirka was sent (superseded in part by 63) | Never silently rewrite a reported result |
| 59 | 2026-11-16 | `bnjoint.structures` and `fit_cpt_types.py --structure gobnilp\|hc` | One fitting script for any structure |
| 60 | 2026-11-16 | The verification rules read the baseline structures without listing them as Make prerequisites | Otherwise make could rebuild and rewrite the reported files |
| 61 | 2026-11-16 | Explainers for CPT types and one-parent MLR = STD | Requested with the tie-rule work |
| 62 | 2026-11-16 | Steps 1.5.1–1.5.2 merged as one commit | They share code and tests |
| 63 | 2026-11-16 | Documents describe the current state; git keeps old versions; logs and History sections keep the history. The September CPT-type CSV (10/30/4) deleted, last at `9d80757`. Jirka had not looked closely at the September report and did not mind it being edited. | Documents full of correction notes were hard to read |
| 64 | 2026-11-16 | The regression tests read the September CSV from git | Keeps the check on the reported BICs without keeping a superseded file |
| 65 | 2026-11-16 | One report per stage plus a housekeeping report | Results were hard to find in reports per work session |
| 66 | 2026-11-16 | One spelling of stage names; explainers without numbers in their file names; reading notes named by reference key | Mixed spellings; numbered explainers forced renumbering |
| 67, 68 | 2026-11-16 | Decision log split into method and repository parts; rules for where numbers live, document jobs, glossary, theory folder, reading notes | Method decisions were buried; the same numbers were in eight files |
| 71, 72 | 2026-11-16 | Code layout of the structure comparisons (Python writes model strings, R reads them); R tests run from pytest | One tested GOBNILP-log parser; one command for all tests |
| 73 | 2026-11-16 | CPDAG figure drawn with igraph (one Kamada–Kawai layout, seed 1, for both panels; colour-blind-safe colours plus dashed lines); igraph functions called as `igraph::…` | bnlearn's `graphviz.compare()` needs Rgraphviz, which is not installed; attaching igraph hides bnlearn's `compare()` |
| 74 | 2026-12-17 | Cleanup and explainers: stale text fixed, 30 missing docstrings added, three new explainers, `jaakkola2010` reference | End of the verification work |
| 75 | 2026-12-17 | A redirected check builds its own scoring2a in the scratch folder | With `-B`, a check had recompiled the repo's binary, which made the next plain `make` re-score inside the repo (caught and stopped, see Surprises) |
| 76 | 2026-12-17 | Documentation reorganized around three readers (research record, progress updates, explanations); names by topic and date instead of phase numbers; repository decisions condensed into this page; project rules moved to `CONTRIBUTING.md`; the research plan kept locally only | Each reader gets one place to look; phase numbers pointed to a plan that is not in the repo; the repository decisions buried the method decisions |

## Deleted files

To read one: `git show <commit>:<path>`.

| File | Last commit | What happened to its content |
|---|---|---|
| `project-task-list.md`, `phase-0-detailed-steps.md`, `phase-1-detailed-steps.md`, `docs/bnsl_header.md`, `docs/prompts/phase-1.5-prompts.md` | `6a38593` | Merged into the decision log, `setup.md` and the scoring2a code guide; the prompts file was a personal working file |
| `data/data24-training-1-bic.jkl`, `scripts/run_gobnilp_pipeline.sh`, `src/scoring2a` (binary), `src/gobnilp` (gitlink) | `a183df9` | Duplicate; replaced by the Makefile; rebuilt from source; built outside the repo |
| `results/phase1/cpt-type-summary.csv` (the September 10/30/4 result) | `9d80757` | Superseded by the tie-rule result; History in the [baseline report](reports/baseline.md#history) |
| `docs/reports/1.5.0a.md` | `fe269d3` | Merged into the housekeeping report (now this page) |
| The repository part of `docs/decision-log.md` (52 entries) and `docs/reports/infrastructure.md` | `4388bb0` | Condensed into this page |
| The old working-rules file in the repository root, and `docs/research-plan.md` (both untracked, kept locally) | `4388bb0` | Rules moved to `CONTRIBUTING.md`; the project goal and planned stages to the README's roadmap |

The old baseline notes (`docs/baseline_reproduction_notes.md`) became the baseline report. The
audit of 2026-11-15 found seven errors in them: the repository name, the reading of the paper's
Figure 4, the tie bug behind 10/30/4, an unfinished sentence on parameter counts, "STD can never
beat MLR", "STD winners have 0 or 1 parent", and the list of discrepancies. The report states
the correct facts.

Git does not detect the reports as renames where their content was rewritten, so
`git log --follow` stops there. The earlier history is under the old paths, e.g.
`git log -- docs/reports/1.5.1-1.5.2.md docs/reports/1.5.0b.md docs/reports/phase-1.5.md`.

## What I tried that didn't work

- **GOBNILP inside the repository** (`src/gobnilp/`): git stored it as a broken submodule
  pointer. Moved outside (entries 16, 39).
- **A Bash pipeline script** (`run_gobnilp_pipeline.sh`): it always re-ran everything and needed
  `cd src`. Replaced by the Makefile (entry 35).
- **Committing compiled binaries:** they can't be read or diffed and depend on the machine
  (entries 29, 36).
- **Dated correction notes inside documents:** after two weeks the baseline report had 14 of
  them and was hard to read. Replaced by the current-state rule (entry 63).
- **Reports per work session** (`1.5.0a.md`, `1.5.0b.md`, `1.5.1-1.5.2.md`): finding a result
  required knowing which session produced it (entry 65).
- **Numbered explainer files:** adding two explainers forced a renumbering (entry 66).
- **Phase and step numbers as names:** they pointed to a plan that is not in the repository and
  said nothing about the content (entry 76).

## Surprises

- **Jirka's files have Windows (CRLF) line endings** (`BN-data.csv`, `preprocessed-data.csv`,
  `data24-training-1.dat`, `scoring2a.c`, `gobnilp.set`). Harmless for every program used here,
  but it is why `.gitattributes` exempts the originals from line-ending conversion.
- **The 44-variable DAG and CPDAG files existed before:** committed as `src/adjmat.*` in
  `fd2b479` and removed in `c97da60`; the regenerated files are byte-identical to them.
- The `gobnilp.set` warning goes to stderr, so `tee` doesn't save it; SCIP's static libraries
  are built by GOBNILP's own `make` (`make -C scip libs`). Both are in `setup.md` §7.
- **The documented check command touched the repository** (2026-12-17). `make -B` with redirected
  folders still recompiled `tools/scoring2a/scoring2a`. The new binary was newer than the
  committed score file, so the next plain `make` started re-scoring inside the repository and
  would have rerun GOBNILP and rewritten the log reported to Jirka. I caught it while it was
  re-scoring and stopped it; the score file was restored from git, no file content changed, and
  entry 75 fixed the cause the same day. I proved the fix the same day: a timestamp snapshot of
  every file before and after a forced check showed no change in the repository, and a plain
  `make` afterwards ran nothing (experiment log, 2026-12-17).
- **Editing a comment can make make rebuild everything** (2026-12-17). make compares
  timestamps, not contents, so changing a docstring in `src/bnjoint/io.py` made the whole
  baseline chain look out of date. After the reorganization of entry 76, I rebuilt everything
  into scratch, confirmed it byte-identical to the committed files, and then reset the
  timestamps of the committed files in dependency order.
