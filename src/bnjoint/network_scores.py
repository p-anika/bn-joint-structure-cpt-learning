"""Whole-network BIC from per-node results, and a per-node cross-check of BIC implementations
(BIC comparison).

BIC is decomposable: the BIC of a network is the SUM of the local BICs of its families (a node
with its parents), because the log-likelihood and the parameter count are both sums over nodes
(paper eq. 7/9: BIC = LL - (log N / 2) * parameters; natural log; higher is better).
So from a `cpt-type-summary*.csv` (one row per node, made by `scripts/fit_cpt_types.py`):

    table-only BIC  = sum over nodes of bic_std           (every node a standard table, STD)
    two-stage BIC   = sum over nodes of the winner's BIC  (each node's chosen CPT type)

The two-stage BIC can never be lower than the table-only BIC, because STD is one of the
candidates at every node.

Cross-check: the same STD family BIC is computed by three independent programs: our Python
(`cpt_scores.bic_std`), R's bnlearn (`score(..., by.node = TRUE)`) and scoring2a (C, the scores
GOBNILP searched over; read with `gobnilp_io.read_bnsl_scores`). `crosscheck_std_bic` lines
them up node by node.

Used by `scripts/compare_bic.py`. Walkthrough: docs/code-guide/structure-comparison.md.

Example
-------
>>> table_only_bic(gobnilp_summary)   # the exact structure's CPT-type CSV   # doctest: +SKIP
-64837.73862...
"""

import math

import pandas as pd

# winner name -> column holding its BIC
BIC_COLUMN = {"STD": "bic_std", "MLR": "bic_mlr", "OLR": "bic_olr"}


def table_only_bic(summary: pd.DataFrame) -> float:
    """Network BIC when every node uses a standard table: the sum of the `bic_std` column.

    Example:
        >>> table_only_bic(pd.DataFrame({"bic_std": [-10.0, -20.0]}))
        -30.0
    """
    return float(summary["bic_std"].sum())


def two_stage_bic(summary: pd.DataFrame) -> float:
    """Network BIC of the two-stage model: each node contributes the BIC of its chosen type.

    Uses the `winner` column (chosen with the tie rule, `cpt_scores.pick_winner`). A tied winner
    is within 1e-6 of the best score, so this equals "sum of the best BIC per node" to 1e-6 per
    node.

    Example:
        >>> two_stage_bic(pd.DataFrame({"bic_std": [-20.0], "bic_mlr": [-18.5],
        ...                             "bic_olr": [-19.0], "winner": ["MLR"]}))
        -18.5
    """
    return float(sum(row[BIC_COLUMN[row["winner"]]] for _, row in summary.iterrows()))


def crosscheck_std_bic(
    summary: pd.DataFrame,
    bnlearn: dict[str, float],
    scoring2a: dict[tuple[str, frozenset], float],
) -> pd.DataFrame:
    """Line up the STD BIC of every family as computed by Python, bnlearn and scoring2a.

    Args:
        summary: a `cpt-type-summary*.csv` (columns variable, parents, bic_std).
        bnlearn: {variable: BIC} from bnlearn's `score(dag, data, type = "bic", by.node = TRUE)`.
        scoring2a: {(variable, frozenset(parents)): BIC} from `gobnilp_io.read_bnsl_scores`.
            A family scoring2a pruned is not in the file; its cells become NaN (not a number).

    Returns:
        DataFrame with columns variable, parents, bic_python, bic_bnlearn, bic_scoring2a,
        diff_bnlearn (= bnlearn - Python), diff_scoring2a (= scoring2a - Python).

    Example:
        >>> crosscheck_std_bic(summary, {"a3": -1142.5083}, {("a3", frozenset({"a4"})):
        ...     -1142.508309})   # doctest: +SKIP
    """
    rows = []
    for row in summary.itertuples(index=False):
        parents = frozenset(p for p in row.parents.split(";") if p)
        s2a = scoring2a.get((row.variable, parents), math.nan)
        rows.append(
            {
                "variable": row.variable,
                "parents": row.parents,
                "bic_python": row.bic_std,
                "bic_bnlearn": bnlearn[row.variable],
                "bic_scoring2a": s2a,
                "diff_bnlearn": bnlearn[row.variable] - row.bic_std,
                "diff_scoring2a": s2a - row.bic_std,
            }
        )
    return pd.DataFrame(rows)
