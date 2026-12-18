"""CPT-type differences: put the CPT types chosen on the two structures side by side.

Inputs:  the CPT-type CSVs of the exact (GOBNILP) and the hc structure.
Output:  cpt-type-diff.csv (default results/baseline-verification/2026-11-16-cpt-type-diff/)
         with one row per
         node: variable, parents_gob, parents_hc, type_gob, type_hc, same_parents (yes/no),
         same_type (yes/no). The console shows the 2 x 2 count of same/different parents
         against same/different type, and lists every node whose type differs.
Run:     python scripts/diff_cpt_types.py        (normally via `make baseline-verification`)

The question it answers: do CPT types differ only where the parent sets differ? With the same
parent set, the data and therefore all three BICs are the same, so the type must be the same;
a "same parents, different type" node would mean the fitting is not deterministic.
Logic: `bnjoint.structures.diff_cpt_types`.
"""

import argparse
from pathlib import Path

import pandas as pd

from bnjoint import config
from bnjoint.structures import diff_cpt_types


def main() -> None:
    """Join the two CSVs, write the diff, print the cross-table and the differing nodes."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--gobnilp-summary", type=Path, default=config.CPT_EXACT_SUMMARY)
    parser.add_argument("--hc-summary", type=Path, default=config.CPT_HC_SUMMARY)
    parser.add_argument("--out", type=Path, default=config.TYPE_DIFF_CSV)
    args = parser.parse_args()

    # keep_default_na=False: an empty parents cell stays "" (no parents), not NaN
    gob = pd.read_csv(args.gobnilp_summary, keep_default_na=False)
    hc = pd.read_csv(args.hc_summary, keep_default_na=False)
    diff = diff_cpt_types(gob, hc, labels=("gob", "hc"))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    diff.to_csv(args.out, index=False)

    # crosstab = a 2 x 2 table counting nodes in each (same_parents, same_type) combination
    print(pd.crosstab(diff["same_parents"], diff["same_type"], margins=True))
    print("\nNodes whose CPT type differs:")
    print(diff[diff["same_type"] == "no"].to_string(index=False))
    print(f"\nWrote {args.out}")


if __name__ == "__main__":
    main()
