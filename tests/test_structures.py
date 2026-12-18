"""Tests for `bnjoint.structures`: reading an adjacency-matrix CSV and a typed-in reference
table, and comparing our per-node result with the reference node by node.

Run with `make test` (or `pytest tests/test_structures.py -v`). All examples are tiny and
made up, except the last test, which reads the real files of the Table 2 check.
"""

import pandas as pd
import pytest

from bnjoint import config
from bnjoint import structures as st


@pytest.fixture
def adj_csv(tmp_path):
    """A 3-node network a -> c <- b, written the way R's write.csv(amat(dag)) writes it:
    first column = row names (parents), header = children, 1 = arc."""
    path = tmp_path / "dag.csv"
    path.write_text('"","a","b","c"\n"a",0,0,1\n"b",0,0,1\n"c",0,0,0\n')
    return path


def test_read_adjacency_csv(adj_csv) -> None:
    """An adjacency CSV (row = parent, column = child) becomes the right parent lists."""
    assert st.read_adjacency_csv(adj_csv, ["a", "b", "c"]) == {"a": [], "b": [], "c": ["a", "b"]}


def test_read_adjacency_csv_rejects_wrong_names(adj_csv) -> None:
    """An adjacency CSV whose names differ from the expected names is an error."""
    with pytest.raises(ValueError):
        st.read_adjacency_csv(adj_csv, ["a", "b", "x"])


def test_read_reference_table(tmp_path) -> None:
    """Empty parents (a root node) must become [], not ['nan'] or ['']."""
    path = tmp_path / "ref.csv"
    path.write_text("variable,n_parents,parents,cpt_type\na,0,,STD\nc,2,a;b,MLR\n")
    ref = st.read_reference_table(path)
    assert ref == {"a": ([], "STD"), "c": (["a", "b"], "MLR")}


def test_read_reference_table_checks_n_parents(tmp_path) -> None:
    """A reference row whose n_parents disagrees with its parents list is an error."""
    path = tmp_path / "ref.csv"
    path.write_text("variable,n_parents,parents,cpt_type\nc,1,a;b,MLR\n")
    with pytest.raises(ValueError):
        st.read_reference_table(path)


def test_compare_with_reference() -> None:
    """Parent ORDER does not matter (a;b equals b;a); a different set or type is flagged."""
    ours = pd.DataFrame(
        {"variable": ["a", "c", "d"], "parents": ["", "b;a", "a"], "winner": ["STD", "MLR", "OLR"]}
    )
    ref = {"a": ([], "STD"), "c": (["a", "b"], "MLR"), "d": (["b"], "STD")}
    cmp = st.compare_with_reference(ours, ref)
    assert cmp["same_parents"].tolist() == [True, True, False]
    assert cmp["same_type"].tolist() == [True, True, False]


def test_hc_structure_equals_table2() -> None:
    """Precondition of the Table 2 check: the bnlearn hc arcs are exactly the arcs of Table 2."""
    varnames = config.VARNAMES_FILE.read_text().split()
    hc = st.read_adjacency_csv(config.BASELINE_HC_DAG_CSV, varnames)
    ref = st.read_reference_table(config.KYBERNETIKA_TABLE2)
    assert list(ref) == varnames
    for v in varnames:
        assert set(hc[v]) == set(ref[v][0]), v
    assert sum(len(p) for p in hc.values()) == 66


# ---------------------------------------------------------------- CPDAG comparison: model strings
def test_to_bnlearn_modelstring() -> None:
    """One [node|parent1:parent2] block per node, in the given node order; roots have no '|'."""
    parents = {"a": [], "b": ["a"], "c": ["a", "b"]}
    assert st.to_bnlearn_modelstring(parents, ["a", "b", "c"]) == "[a][b|a][c|a:b]"


def test_to_bnlearn_modelstring_needs_every_node() -> None:
    """A model string cannot be made if a node has no parent entry."""
    with pytest.raises(ValueError):
        st.to_bnlearn_modelstring({"a": []}, ["a", "b"])


def test_gobnilp_log_parents_equal_gobnilp_adjmat() -> None:
    """The parent sets we parse from the GOBNILP log equal GOBNILP's own DAG file adjmat.txt
    (no header; row = parent, column = child, in variable-name order). Two independent ways
    of reading the same structure must agree before the CPDAG comparison builds networks from it."""
    import numpy as np

    from bnjoint.gobnilp_io import parse_parent_sets

    varnames = config.VARNAMES_FILE.read_text().split()
    parsed = parse_parent_sets(config.BASELINE_GOBNILP_LOG.read_text(), varnames)
    adj = np.loadtxt(config.BASELINE_DIR / "adjmat.txt", delimiter=",", dtype=int)
    from_adjmat = {
        child: {varnames[i] for i in range(len(varnames)) if adj[i, j] == 1}
        for j, child in enumerate(varnames)
    }
    assert {v: set(p) for v, p in parsed.items()} == from_adjmat


# ---------------------------------------------------------------- CPT-type differences
def test_diff_cpt_types() -> None:
    """Parent sets are compared as sets (order ignored); yes/no flags; rows follow `a`."""
    a = pd.DataFrame(
        {"variable": ["x", "y", "z"], "parents": ["", "x;z", "x"], "winner": ["STD", "MLR", "STD"]}
    )
    b = pd.DataFrame(
        {"variable": ["z", "x", "y"], "parents": ["y", "", "z;x"], "winner": ["OLR", "STD", "MLR"]}
    )
    diff = st.diff_cpt_types(a, b, labels=("gob", "hc"))
    assert diff.columns.tolist() == [
        "variable",
        "parents_gob",
        "parents_hc",
        "type_gob",
        "type_hc",
        "same_parents",
        "same_type",
    ]
    assert diff["variable"].tolist() == ["x", "y", "z"]
    assert diff["same_parents"].tolist() == ["yes", "yes", "no"]
    assert diff["same_type"].tolist() == ["yes", "yes", "no"]
    assert diff.loc[2, "parents_hc"] == "y"


def test_diff_cpt_types_needs_same_variables() -> None:
    """Two summaries with different variables cannot be compared."""
    a = pd.DataFrame({"variable": ["x"], "parents": [""], "winner": ["STD"]})
    b = pd.DataFrame({"variable": ["y"], "parents": [""], "winner": ["STD"]})
    with pytest.raises(ValueError):
        st.diff_cpt_types(a, b)
