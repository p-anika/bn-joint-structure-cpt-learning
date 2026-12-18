"""CPDAG comparison, part 1: write both learned structures as bnlearn model strings for R.

Inputs:  the GOBNILP console log (default
         results/baseline/2026-09-07-structures/gobnilp-std-run.log), the bnlearn hill-climbing
         adjacency CSV (default results/baseline/2026-09-07-structures/bnlearn-hc-dag.csv), the
         variable-names file.
Output:  two one-line text files (default folder
         results/baseline-verification/2026-11-16-cpdag-comparison/):
         gobnilp-modelstring.txt and hc-modelstring.txt, e.g. `[a1|a19:a27][a2|a9:a23]...`.
         R/compare_structures.R reads them with bnlearn's model2network().
Run:     python scripts/export_model_strings.py         (normally via `make baseline-verification`)

Why Python writes these: reading parent sets from the GOBNILP log is already implemented
(and tested) once, in `bnjoint.gobnilp_io`; R reuses it through these files instead of
re-implementing the parser. Formatting: `bnjoint.structures.to_bnlearn_modelstring`.
"""

import argparse
from pathlib import Path

from bnjoint import config
from bnjoint.gobnilp_io import parse_parent_sets
from bnjoint.structures import read_adjacency_csv, to_bnlearn_modelstring


def main() -> None:
    """Read both structures, write both model strings, print arc counts."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--gobnilp-log", type=Path, default=config.BASELINE_GOBNILP_LOG)
    parser.add_argument("--hc-csv", type=Path, default=config.BASELINE_HC_DAG_CSV)
    parser.add_argument("--varnames", type=Path, default=config.VARNAMES_FILE)
    parser.add_argument("--out-dir", type=Path, default=config.CPDAG_DIR)
    args = parser.parse_args()

    varnames = args.varnames.read_text().split()
    structures = {
        "gobnilp": parse_parent_sets(args.gobnilp_log.read_text(), varnames),
        "hc": read_adjacency_csv(args.hc_csv, varnames),
    }
    args.out_dir.mkdir(parents=True, exist_ok=True)
    for name, parents in structures.items():
        out = args.out_dir / f"{name}-modelstring.txt"
        out.write_text(to_bnlearn_modelstring(parents, varnames) + "\n")
        print(f"{name}: {sum(len(p) for p in parents.values())} arcs -> {out}")


if __name__ == "__main__":
    main()
