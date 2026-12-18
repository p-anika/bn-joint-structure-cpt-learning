"""Run the R side of the CPDAG comparison from pytest, so `make test` covers it too.

1. `R/tests/test_compare_structures.R`: the edge classification and metrics on tiny networks
   whose answers are known (it prints "OK" and exits with code 0 when every check passes).
2. The real comparison, re-run into a temporary folder: its CSVs must equal the saved ones in
   results/baseline-verification/2026-11-16-cpdag-comparison/ byte for byte, and the edge counts
   must be the reported ones (docs/reports/baseline-verification.md, section "CPDAG comparison").

The figure is not compared: a PDF stores its creation time, so it differs on every run.
Needs R with bnlearn and igraph (docs/setup.md). Takes a few seconds.
"""

import subprocess

import pandas as pd

from bnjoint import config


def _rscript(*args: str) -> subprocess.CompletedProcess:
    """Run `Rscript <args>` from the repo root; check=True fails the test on a non-zero exit."""
    return subprocess.run(
        ["Rscript", *args], cwd=config.REPO_ROOT, capture_output=True, text=True, check=True
    )


def test_r_unit_tests_pass() -> None:
    """The R unit tests on tiny hand-made networks all pass (the R script prints OK)."""
    assert _rscript("R/tests/test_compare_structures.R").stdout.strip().endswith("OK")


def test_r_comparison_reproduced(tmp_path) -> None:
    """Re-running the R comparison reproduces the committed CPDAG-comparison CSVs byte for byte."""
    _rscript(
        "R/compare_structures.R",
        str(config.CPDAG_DIR),
        str(config.BASELINE_DIR),
        str(config.VARNAMES_FILE),
        str(tmp_path),
    )
    for name in ("structure-metrics.csv", "cpdag-diff.csv"):
        assert (tmp_path / name).read_bytes() == (config.CPDAG_DIR / name).read_bytes(), name
    diff = pd.read_csv(tmp_path / "cpdag-diff.csv", keep_default_na=False)
    assert diff["status"].value_counts().to_dict() == {
        "same": 44,
        "reversed-compelled": 15,
        "only-gobnilp": 10,
        "only-hc": 7,
    }
