"""Tests for `bnjoint.network_scores` (BIC comparison): whole-network BIC from per-node results,
and the per-node cross-check between implementations.

Run with `make test` (or `pytest tests/test_network_scores.py -v`). The small examples are
made up; the last tests read the real CPT-type CSVs of both structures.
"""

import math

import pandas as pd
import pytest

from bnjoint import config
from bnjoint import network_scores as ns


@pytest.fixture
def summary() -> pd.DataFrame:
    """Two nodes, in the format of `cpt_scores.fit_cpt_types` (only the columns used)."""
    return pd.DataFrame(
        {
            "variable": ["x", "y"],
            "parents": ["", "x"],
            "bic_std": [-10.0, -20.0],
            "bic_mlr": [-10.0, -18.5],
            "bic_olr": [-math.inf, -19.0],
            "winner": ["STD", "MLR"],
        }
    )


def test_table_only_bic_is_sum_of_std(summary) -> None:
    """Table-only BIC is the sum of the bic_std column (-10 + -20 = -30)."""
    assert ns.table_only_bic(summary) == -30.0


def test_two_stage_bic_is_sum_of_winners(summary) -> None:
    """Two-stage BIC is the sum of each node's winning BIC (-10 + -18.5 = -28.5)."""
    assert ns.two_stage_bic(summary) == -28.5


def test_two_stage_never_below_table_only(summary) -> None:
    """STD is always one of the candidates, so choosing per node can only raise the total."""
    assert ns.two_stage_bic(summary) >= ns.table_only_bic(summary)


def test_crosscheck_table(summary) -> None:
    """The three-way cross-check table has the right columns, differences and missing values."""
    table = ns.crosscheck_std_bic(
        summary,
        bnlearn={"x": -10.0 + 1e-10, "y": -20.0},
        scoring2a={("x", frozenset()): -10.0000004},  # y's family missing (pruned)
    )
    assert table.columns.tolist() == [
        "variable",
        "parents",
        "bic_python",
        "bic_bnlearn",
        "bic_scoring2a",
        "diff_bnlearn",
        "diff_scoring2a",
    ]
    assert table.loc[0, "diff_bnlearn"] == pytest.approx(1e-10)
    assert table.loc[0, "diff_scoring2a"] == pytest.approx(-4e-7)
    assert math.isnan(table.loc[1, "bic_scoring2a"])  # not in the score file -> NaN


def test_real_two_stage_totals() -> None:
    """The CPT-type CSVs of both structures give the reported two-stage total (-64249.31) for
    GOBNILP,
    and table-only(GOBNILP) >= table-only(hc), as it must: GOBNILP is optimal for STD."""
    gob = pd.read_csv(config.CPT_EXACT_SUMMARY, keep_default_na=False)
    hc = pd.read_csv(config.CPT_HC_SUMMARY, keep_default_na=False)
    assert ns.table_only_bic(gob) == pytest.approx(-64837.738627, abs=1e-5)
    assert ns.two_stage_bic(gob) == pytest.approx(-64249.31, abs=0.005)
    assert ns.table_only_bic(gob) >= ns.table_only_bic(hc)
