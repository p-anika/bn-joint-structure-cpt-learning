"""Shared file paths and constants, so no script hard-codes them.

Every path is built from `REPO_ROOT`, the folder that holds this repository. It is found from
the location of this file (`src/bnjoint/config.py` is two folders below the root), so the code
works wherever the repo is cloned. Scripts use these as the *defaults* of their command-line
arguments; you can always point a script at other files instead.

Example
-------
>>> from bnjoint import config
>>> config.BN_DATA_CSV.name
'BN-data.csv'
"""

from pathlib import Path

# parents[0] = src/bnjoint, parents[1] = src, parents[2] = the repository root
REPO_ROOT: Path = Path(__file__).resolve().parents[2]

# ---- data folders (see data/*/README.md) ----
DATA_RAW: Path = REPO_ROOT / "data" / "raw"  # Jirka's originals, read-only
DATA_PROCESSED: Path = REPO_ROOT / "data" / "processed"  # files our scripts derive
DATA_REFERENCE: Path = REPO_ROOT / "data" / "reference"  # typed-in tables from papers
RESULTS: Path = REPO_ROOT / "results"

# ---- the 44-variable data set ----
BN_DATA_CSV: Path = DATA_RAW / "BN-data.csv"
DAT_FILE: Path = DATA_PROCESSED / "bn-data-44.dat"  # scoring2a input
VARNAMES_FILE: Path = DATA_PROCESSED / "bn-data-44-varnames.txt"
# scoring2a's local BIC scores with the header GOBNILP needs (made by `make baseline`)
BNSL_FILE: Path = DATA_PROCESSED / "bn-data-44-bic-fixed.bnsl"

# ---- baseline results (Aug-Sep 2026): the two learned structures ----
BASELINE_DIR: Path = RESULTS / "baseline" / "2026-09-07-structures"
BASELINE_GOBNILP_LOG: Path = BASELINE_DIR / "gobnilp-std-run.log"
# The CPT-type CSV reported to Jirka on Sep 7, 2026 (old winner rule; History in
# docs/reports/baseline.md). It is no longer in the working tree; git keeps it at this commit,
# and the regression tests read it with `git show <REPORTED_CPT_SUMMARY_GIT>` to check that the
# BIC values never change. The path is the folder name of that time.
REPORTED_CPT_SUMMARY_GIT: str = "9d80757:results/phase1/cpt-type-summary.csv"
BASELINE_HC_DAG_CSV: Path = BASELINE_DIR / "bnlearn-hc-dag.csv"  # bnlearn hill-climbing structure

# ---- baseline-verification results (Nov-Dec 2026): one dated folder per experiment ----
VERIFICATION_DIR: Path = RESULTS / "baseline-verification"
# CPT types on the exact (GOBNILP) structure, with the tie rule and convergence check
CPT_EXACT_DIR: Path = VERIFICATION_DIR / "2026-11-16-cpt-types-exact"
CPT_EXACT_SUMMARY: Path = CPT_EXACT_DIR / "cpt-type-summary.csv"
# CPT types on the hill-climbing structure, compared with Table 2 of the paper
CPT_HC_DIR: Path = VERIFICATION_DIR / "2026-11-16-cpt-types-hc-vs-table2"
CPT_HC_SUMMARY: Path = CPT_HC_DIR / "cpt-type-summary-hc.csv"
TABLE2_COMPARISON: Path = CPT_HC_DIR / "table2-comparison.csv"
# CPDAG comparison of the two structures (Python writes the model strings, R the rest)
CPDAG_DIR: Path = VERIFICATION_DIR / "2026-11-16-cpdag-comparison"
GOBNILP_MODELSTRING: Path = CPDAG_DIR / "gobnilp-modelstring.txt"
HC_MODELSTRING: Path = CPDAG_DIR / "hc-modelstring.txt"
# the four network BICs and the cross-check of three BIC implementations
BIC_DIR: Path = VERIFICATION_DIR / "2026-11-16-bic-comparison"
BNLEARN_BIC_BY_NODE: Path = BIC_DIR / "bnlearn-bic-by-node.csv"
# CPT types per node on the two structures, side by side
TYPE_DIFF_DIR: Path = VERIFICATION_DIR / "2026-11-16-cpt-type-diff"
TYPE_DIFF_CSV: Path = TYPE_DIFF_DIR / "cpt-type-diff.csv"

# ---- published reference tables (data/reference/README.md) ----
KYBERNETIKA_TABLE2: Path = DATA_REFERENCE / "kybernetika-table2.csv"  # Vomlel 2026, Table 2

# ---- model constants ----
K_STATES: int = 3  # every variable has 3 states (-1, 0, 1); paper Sec. 4.1
DATA_VALUES: tuple[int, ...] = (-1, 0, 1)  # the values allowed in BN-data.csv

# ---- CPT-type winner rule (CONTRIBUTING.md conventions; decision log entry 55) ----
# Two BIC scores closer than TIE_TOLERANCE count as equal. 1e-6 is far above floating-point
# noise in a sum of ~1661 terms (about 1e-12) and far below any real difference between types
# (margins: docs/reports/baseline-verification.md, section on the hill-climbing structure).
TIE_TOLERANCE: float = 1e-6
# Among tied types, the first in this list wins: the simplest model first. STD before OLR
# before MLR, because a tie means the data cannot tell them apart (explainer `cpt-types.md`).
TIE_ORDER: tuple[str, ...] = ("STD", "OLR", "MLR")

# ---- scoring2a settings used for the baseline (decision log entry 5) ----
# Kept here for documentation and for Python code that needs them; the Makefile passes the
# same values to scoring2a on its command line (ALPHA and PALIM there).
SCORING_ALPHA: int = 1  # 1 = the true BIC penalty (scoring-how-to-use-it.txt)
SCORING_PALIM: int = 9  # maximum number of parents per node
