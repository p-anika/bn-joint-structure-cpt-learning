"""BIC comparison, part 2: the four network BICs, and a per-family cross-check of three BIC
programs.

Inputs:  the CPT-type CSVs of the exact (GOBNILP) and the hc structure;
         bnlearn's per-node table-only BIC (made by R/score_bnlearn_bic.R); the scoring2a
         score file GOBNILP searched (data/processed/bn-data-44-bic-fixed.bnsl); the GOBNILP log.
Outputs (default folder results/baseline-verification/2026-11-16-bic-comparison/):
         bic-comparison.csv   one row per structure: table-only BIC by Python, bnlearn and
                              scoring2a, two-stage BIC, and the gain of two-stage over table-only
         bic-crosscheck.csv   one row per (structure, node): the STD BIC by each program and
                              the differences from Python
         The console shows the four numbers, the differences, and the check below.
Run:     python scripts/compare_bic.py          (normally via `make baseline-verification`)

Check: GOBNILP's table-only BIC must be >= hc's, because GOBNILP finds the BIC-optimal
structure for standard tables. If not, the script exits with an error (exit code 1).

Definitions and the math: `bnjoint.network_scores`. Concept: docs/explainers/bic.md.
"""

import argparse
import math
import sys
from pathlib import Path

import pandas as pd

from bnjoint import config
from bnjoint.gobnilp_io import parse_objective, read_bnsl_scores
from bnjoint.network_scores import crosscheck_std_bic, table_only_bic, two_stage_bic


def main() -> None:
    """Compute the four BICs and the cross-check, write both CSVs, run the >= check."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--gobnilp-summary", type=Path, default=config.CPT_EXACT_SUMMARY)
    parser.add_argument("--hc-summary", type=Path, default=config.CPT_HC_SUMMARY)
    parser.add_argument("--bnlearn", type=Path, default=config.BNLEARN_BIC_BY_NODE)
    parser.add_argument("--bnsl", type=Path, default=config.BNSL_FILE)
    parser.add_argument("--gobnilp-log", type=Path, default=config.BASELINE_GOBNILP_LOG)
    parser.add_argument("--varnames", type=Path, default=config.VARNAMES_FILE)
    parser.add_argument("--out-dir", type=Path, default=config.BIC_DIR)
    args = parser.parse_args()

    varnames = args.varnames.read_text().split()
    scoring2a = read_bnsl_scores(args.bnsl.read_text(), varnames)
    bnlearn = pd.read_csv(args.bnlearn, float_precision="round_trip").set_index("variable")
    summaries = {
        # keep_default_na=False: an empty parents cell stays "" (no parents), not NaN
        "gobnilp": pd.read_csv(args.gobnilp_summary, keep_default_na=False),
        "hc": pd.read_csv(args.hc_summary, keep_default_na=False),
    }

    rows, checks = [], []
    for name, summary in summaries.items():
        check = crosscheck_std_bic(summary, bnlearn[f"bic_{name}"].to_dict(), scoring2a)
        checks.append(check.assign(structure=name))
        n_missing = int(check["bic_scoring2a"].isna().sum())  # families scoring2a pruned
        table_only = table_only_bic(summary)
        two_stage = two_stage_bic(summary)
        rows.append(
            {
                "structure": name,
                "table_only_bic_python": table_only,
                "table_only_bic_bnlearn": check["bic_bnlearn"].sum(),
                # a sum is only meaningful if scoring2a has every family
                "table_only_bic_scoring2a": math.nan if n_missing else check["bic_scoring2a"].sum(),
                "families_missing_in_scoring2a": n_missing,
                "two_stage_bic": two_stage,
                "two_stage_gain": two_stage - table_only,
                "max_abs_diff_bnlearn": check["diff_bnlearn"].abs().max(),
                "max_abs_diff_scoring2a": check["diff_scoring2a"].abs().max(),
            }
        )
    result = pd.DataFrame(rows)
    gobnilp_objective = parse_objective(args.gobnilp_log.read_text())

    args.out_dir.mkdir(parents=True, exist_ok=True)
    result.to_csv(args.out_dir / "bic-comparison.csv", index=False)
    crosscheck = pd.concat(checks)[["structure", *checks[0].columns.drop("structure")]]
    crosscheck.to_csv(args.out_dir / "bic-crosscheck.csv", index=False)

    # one column per structure; 6 decimals for BICs, scientific notation for tiny differences
    print(
        result.set_index("structure").T.to_string(
            float_format=lambda x: f"{x:.6g}" if abs(x) < 1e-3 else f"{x:.6f}"
        )
    )
    print(f"\nGOBNILP objective (log): {gobnilp_objective:.6f}")
    for name in ("gobnilp", "hc"):
        missing = crosscheck[(crosscheck.structure == name) & crosscheck.bic_scoring2a.isna()]
        if len(missing):
            fams = ", ".join(f"{r.variable}|{r.parents or '(none)'}" for r in missing.itertuples())
            print(f"Families of {name} not in the scoring2a file (pruned): {fams}")

    gob, hc = result.set_index("structure").loc[["gobnilp", "hc"], "table_only_bic_python"]
    two_gob, two_hc = result.set_index("structure").loc[["gobnilp", "hc"], "two_stage_bic"]
    print(f"\nTable-only: GOBNILP - hc = {gob - hc:.6f}")
    print(f"Two-stage:  GOBNILP - hc = {two_gob - two_hc:.6f}")
    print(f"Wrote {args.out_dir / 'bic-comparison.csv'} and {args.out_dir / 'bic-crosscheck.csv'}")
    if gob < hc:
        print("CHECK FAILED: GOBNILP's table-only BIC is below hc's; GOBNILP should be optimal")
        sys.exit(1)
    print("Check passed: table-only BIC of GOBNILP >= hc")


if __name__ == "__main__":
    main()
