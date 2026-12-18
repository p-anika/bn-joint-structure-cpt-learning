"""Regression tests for the CPT-type results on both baseline structures and for the structure
comparisons (model strings, the four BICs, the CPT-type diff).

Three questions, each answered by comparing with a saved, reported file:

1. Did the scores stay the same? The tie rule (Nov 2026) changed only the WINNER rule, so the
   three BIC
   columns must equal, to the last digit, those of the CPT-type CSV reported to Jirka on
   Sep 7, 2026. That file is no longer in the working tree; it is read from git
   (`config.REPORTED_CPT_SUMMARY_GIT`, i.e. `git show 9d80757:results/phase1/cpt-type-summary.csv`).
2. Did exactly the expected winners change? The tie rule turns the six nodes where MLR won by
   rounding noise (~1e-13) into STD: 10/30/4 becomes 16/24/4 (STD/MLR/OLR).
3. Does the code still produce the saved CPT-type CSVs of both structures byte for byte, and
   does the hc result match Table 2 of the paper (19/22/3, same type on every node)?
4. Do the structure comparisons still give the reported numbers? (The R part of the CPDAG
   comparison is checked by
   tests/test_compare_structures_r.py.)

If a test fails, a code change altered a number: stop and investigate, never edit the CSVs.
Takes about 30-40 seconds (about 175 logistic-regression fits).
"""

import io
import subprocess

import pandas as pd
import pytest

from bnjoint import config
from bnjoint import structures as st
from bnjoint.cpt_scores import fit_cpt_types
from bnjoint.gobnilp_io import parse_parent_sets
from bnjoint.io import read_bn_data

SCORE_COLUMNS = ["variable", "n_parents", "bic_std", "bic_mlr", "bic_olr"]
FLIPPED_BY_TIE_RULE = ["a13", "a15", "d6", "d11", "d12", "d13"]  # MLR -> STD


@pytest.fixture(scope="module")
def data() -> tuple[pd.DataFrame, list[str]]:
    """The real data and the variable names, loaded once for all tests in this file."""
    return read_bn_data(config.BN_DATA_CSV), config.VARNAMES_FILE.read_text().split()


@pytest.fixture(scope="module")
def gobnilp_summary(data) -> pd.DataFrame:
    """CPT types on the baseline GOBNILP structure, computed now by the current code."""
    df, varnames = data
    parents = parse_parent_sets(config.BASELINE_GOBNILP_LOG.read_text(), varnames)
    return fit_cpt_types(df, parents, varnames)


@pytest.fixture(scope="module")
def hc_summary(data) -> pd.DataFrame:
    """CPT types on the bnlearn hill-climbing structure, computed now by the current code."""
    df, varnames = data
    parents = st.read_adjacency_csv(config.BASELINE_HC_DAG_CSV, varnames)
    return fit_cpt_types(df, parents, varnames)


def _read_exact(path_or_buffer) -> pd.DataFrame:
    """Read a CSV so that every number is exactly the float that was written.

    Example: _read_exact(config.CPT_EXACT_SUMMARY) -> the 44-row data frame.
    """
    # "round_trip" parses each number to exactly the float that was written (the default
    # parser may be off in the last bit, which would make an exact comparison fail wrongly)
    return pd.read_csv(path_or_buffer, float_precision="round_trip", keep_default_na=False)


@pytest.fixture(scope="module")
def reported_cpt_summary() -> pd.DataFrame:
    """The CPT-type CSV reported on Sep 7, read from git (`git show <commit>:<path>` prints a
    file as it was in that commit). check=True makes the test fail loudly if git can't find it."""
    text = subprocess.run(
        ["git", "show", config.REPORTED_CPT_SUMMARY_GIT],
        cwd=config.REPO_ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    return _read_exact(io.StringIO(text))


def test_scores_unchanged_from_reported(gobnilp_summary, reported_cpt_summary) -> None:
    """All three BIC columns equal, bit for bit, the CSV reported to Jirka on Sep 7, 2026."""
    old = reported_cpt_summary
    new = gobnilp_summary[SCORE_COLUMNS]
    pd.testing.assert_frame_equal(new, old[SCORE_COLUMNS].astype(new.dtypes), check_exact=True)


def test_tie_rule_changes_exactly_six_winners(gobnilp_summary, reported_cpt_summary) -> None:
    """The tie rule changes exactly the six expected winners, all from MLR to STD."""
    old = reported_cpt_summary
    changed = gobnilp_summary["winner"] != old["winner"]
    assert gobnilp_summary.loc[changed, "variable"].tolist() == FLIPPED_BY_TIE_RULE
    assert (old.loc[changed, "winner"] == "MLR").all()
    assert (gobnilp_summary.loc[changed, "winner"] == "STD").all()


def test_gobnilp_split_16_24_4(gobnilp_summary) -> None:
    """The GOBNILP structure gives 16 STD / 24 MLR / 4 OLR."""
    assert gobnilp_summary["winner"].value_counts().to_dict() == {"MLR": 24, "STD": 16, "OLR": 4}


def test_all_fits_converged(gobnilp_summary, hc_summary) -> None:
    """Every MLR and OLR fit on both structures converged (OLR of a root node is not fitted)."""
    for summary in (gobnilp_summary, hc_summary):
        assert summary["mlr_converged"].eq(True).all()
        olr = summary.loc[summary["n_parents"] > 0, "olr_converged"]
        assert olr.eq(True).all()


def test_gobnilp_output_file_reproduced(gobnilp_summary, tmp_path) -> None:
    """Re-fitting the GOBNILP structure reproduces the committed CPT-type CSV byte for byte."""
    out = tmp_path / "cpt.csv"
    gobnilp_summary.to_csv(out, index=False)
    assert out.read_bytes() == config.CPT_EXACT_SUMMARY.read_bytes()


def test_hc_matches_kybernetika_table2(hc_summary) -> None:
    """hc structure vs Table 2: same parent set and same CPT type on all 44 nodes; 19/22/3."""
    ref = st.read_reference_table(config.KYBERNETIKA_TABLE2)
    cmp = st.compare_with_reference(hc_summary, ref)
    assert cmp["same_parents"].all()
    assert cmp[~cmp["same_type"]]["variable"].tolist() == []
    assert hc_summary["winner"].value_counts().to_dict() == {"MLR": 22, "STD": 19, "OLR": 3}


def test_hc_output_file_reproduced(hc_summary, tmp_path) -> None:
    """Re-fitting the hc structure reproduces the committed hc CPT-type CSV byte for byte."""
    out = tmp_path / "cpt.csv"
    hc_summary.to_csv(out, index=False)
    assert out.read_bytes() == config.CPT_HC_SUMMARY.read_bytes()


# ---------------------------------------------------------------- structure comparisons
def test_model_strings_reproduced(data) -> None:
    """CPDAG comparison: the model strings R reads are exactly what the package writes now."""
    _, varnames = data
    gob = parse_parent_sets(config.BASELINE_GOBNILP_LOG.read_text(), varnames)
    hc = st.read_adjacency_csv(config.BASELINE_HC_DAG_CSV, varnames)
    for parents, path in [
        (gob, config.GOBNILP_MODELSTRING),
        (hc, config.HC_MODELSTRING),
    ]:
        assert st.to_bnlearn_modelstring(parents, varnames) + "\n" == path.read_text()


def test_four_bics(gobnilp_summary, hc_summary) -> None:
    """BIC comparison: the four network BICs (docs/reports/baseline-verification.md, section
    "BIC comparison"), and
    table-only GOBNILP >= table-only hc (GOBNILP is optimal for standard tables)."""
    from bnjoint.network_scores import table_only_bic, two_stage_bic

    assert table_only_bic(gobnilp_summary) == pytest.approx(-64837.738627, abs=1e-6)
    assert table_only_bic(hc_summary) == pytest.approx(-64907.534259, abs=1e-6)
    assert two_stage_bic(gobnilp_summary) == pytest.approx(-64249.309655, abs=1e-6)
    assert two_stage_bic(hc_summary) == pytest.approx(-64385.772999, abs=1e-6)
    assert table_only_bic(gobnilp_summary) >= table_only_bic(hc_summary)


def test_bnlearn_agrees_with_python(gobnilp_summary, hc_summary) -> None:
    """BIC comparison: bnlearn's per-node table-only BIC (saved CSV) equals our bic_std to 1e-9."""
    bnl = pd.read_csv(config.BNLEARN_BIC_BY_NODE, float_precision="round_trip")
    assert bnl["variable"].tolist() == gobnilp_summary["variable"].tolist()
    assert (bnl["bic_gobnilp"] - gobnilp_summary["bic_std"]).abs().max() < 1e-9
    assert (bnl["bic_hc"] - hc_summary["bic_std"]).abs().max() < 1e-9


def test_cpt_type_diff_reproduced(gobnilp_summary, hc_summary, tmp_path) -> None:
    """CPT-type differences: the saved diff is reproduced byte for byte; types differ only where
    parent
    sets differ (9 nodes), never where they are the same (22 nodes)."""
    diff = st.diff_cpt_types(gobnilp_summary, hc_summary, labels=("gob", "hc"))
    out = tmp_path / "diff.csv"
    diff.to_csv(out, index=False)
    assert out.read_bytes() == config.TYPE_DIFF_CSV.read_bytes()
    same_parents = diff["same_parents"] == "yes"
    assert same_parents.sum() == 22
    assert (diff.loc[same_parents, "same_type"] == "yes").all()
    assert (diff["same_type"] == "no").sum() == 9
