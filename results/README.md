# results/: outputs, one dated folder per experiment, grouped by topic

Folders are named `<topic>/<YYYY-MM-DD>-<experiment>/`, dated by the run that produced the
committed files, so they sort in time order (`CONTRIBUTING.md`, "Naming"). Each folder has a
README saying which command and commit made each file. A corrected result gets a new folder; the
superseded one is deleted (git keeps it), and the report's History section names the commit
that holds it. The folders were renamed on 2026-12-17; the run logs inside them (`*-log.txt`)
still print the folder names of the run that wrote them. Old and new names:
[`docs/repository.md`](../docs/repository.md#old-and-new-names).

| Topic folder | What it holds | Report |
|---|---|---|
| [`setup-checks/`](setup-checks/README.md) | Checks that the tools work (not research results) | – |
| [`baseline/`](baseline/README.md) | The two baseline structures: exact (GOBNILP) and bnlearn hill-climbing | [`baseline.md`](../docs/reports/baseline.md) |
| [`baseline-verification/`](baseline-verification/README.md) | Data provenance, CPT types on both structures, Table 2 check, CPDAG / BIC / CPT-type comparison | [`baseline-verification.md`](../docs/reports/baseline-verification.md) |
