"""Tests for `bnjoint.gobnilp_io`: reading learned parent sets out of a GOBNILP console log.

The sample lines are copied from `results/baseline/2026-09-07-structures/gobnilp-std-run.log`.
"""

import pytest

from bnjoint import config
from bnjoint.gobnilp_io import parse_objective, parse_parent_sets, read_bnsl_scores

SAMPLE_LOG = """\
objective value:                        -64837.738627
a1:-{a19,a27}                                       1 \t(obj:-1410.601461)
a3:-{a4}                                            1 \t(obj:-1142.508309)
d11:-{}                                             1 \t(obj:-1816.216798)
a1:-a19                                             1 \t(obj:0)
a1:-a27                                             1 \t(obj:0)
"""


def test_parses_families_including_empty_parent_set() -> None:
    """Parent sets are read from the log, including a node with no parents (d11:-{})."""
    parents = parse_parent_sets(SAMPLE_LOG, ["a1", "a3", "d11"])
    assert parents == {"a1": ["a19", "a27"], "a3": ["a4"], "d11": []}


def test_arc_lines_are_ignored() -> None:
    """Lines like `a1:-a19 ... (obj:0)` describe single arcs, not families; they must not
    overwrite the family `a1:-{a19,a27}`."""
    parents = parse_parent_sets(SAMPLE_LOG, ["a1", "a3", "d11"])
    assert parents["a1"] == ["a19", "a27"]


def test_variable_missing_from_log_raises() -> None:
    """A variable with no line in the log is an error, not a silent empty parent set."""
    with pytest.raises(ValueError, match="d14"):
        parse_parent_sets(SAMPLE_LOG, ["a1", "a3", "d11", "d14"])


def test_unknown_variable_in_log_raises() -> None:
    """A log line for a variable not in the names list is an error."""
    with pytest.raises(ValueError, match="d11"):
        parse_parent_sets(SAMPLE_LOG, ["a1", "a3"])


def test_gobnilp_log_has_69_arcs() -> None:
    """The baseline GOBNILP structure has 44 families and 69 arcs (docs/reports/baseline.md)."""
    text = config.BASELINE_GOBNILP_LOG.read_text()
    varnames = config.VARNAMES_FILE.read_text().split()
    parents = parse_parent_sets(text, varnames)
    assert len(parents) == 44
    assert sum(len(p) for p in parents.values()) == 69


# ------------------------------------------------------------ .bnsl score files (BIC comparison)
SAMPLE_BNSL = """\
x y z
SCORES START
3
0 2
-10.5 1 2
-12.25 0
1 1
-7.0 0
2 2
-3.5 2 0 1
-4.0 0
"""


def test_read_bnsl_scores() -> None:
    """Variable indices in the file start at 0; parent sets become frozensets of names."""
    scores = read_bnsl_scores(SAMPLE_BNSL, ["x", "y", "z"])
    assert scores == {
        ("x", frozenset({"z"})): -10.5,
        ("x", frozenset()): -12.25,
        ("y", frozenset()): -7.0,
        ("z", frozenset({"x", "y"})): -3.5,
        ("z", frozenset()): -4.0,
    }


def test_read_bnsl_scores_checks_names_line() -> None:
    """Reading a .bnsl file fails if its header names differ from the expected names."""
    with pytest.raises(ValueError):
        read_bnsl_scores(SAMPLE_BNSL, ["x", "y", "w"])


def test_gobnilp_families_are_in_the_score_file() -> None:
    """Every family GOBNILP chose has a scoring2a score, equal to the obj value in the log."""
    varnames = config.VARNAMES_FILE.read_text().split()
    log = config.BASELINE_GOBNILP_LOG.read_text()
    parents = parse_parent_sets(log, varnames)
    scores = read_bnsl_scores(config.BNSL_FILE.read_text(), varnames)
    assert scores[("a3", frozenset({"a4"}))] == -1142.508309
    total = sum(scores[(v, frozenset(p))] for v, p in parents.items())
    assert total == pytest.approx(-64837.738627, abs=1e-5)


def test_parse_objective() -> None:
    """GOBNILP's objective value is read from the log as a number."""
    assert parse_objective(SAMPLE_LOG) == -64837.738627


def test_parse_objective_missing_raises() -> None:
    """A log without an objective line (e.g. an unfinished run) is an error."""
    with pytest.raises(ValueError):
        parse_objective("a3:-{a4}  1 (obj:-1)")
