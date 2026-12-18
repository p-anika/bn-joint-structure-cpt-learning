# results/setup-checks/2026-08-18-gobnilp-smoke-test/: GOBNILP smoke test (23-variable example)

A quick check (a few seconds) that GOBNILP works, on Jirka's example
`data/raw/data24-training-1-bic.scores`. The variables are just numbered `0 … 22`. Not a
research result. Command: `make smoke-test`.

| File | What it is | Made |
|---|---|---|
| `adjmat.txt`, `adjmat.dot` | The optimal DAG as a 23 × 23 adjacency matrix (row = parent, column = child) and as a Graphviz drawing | GOBNILP; first committed Aug 18, 2026 (`de88a7e`), moved to `results/` Sep 6 (`fa3b2ef`), to `results/test-data24/` on 2026-11-15, and here on 2026-12-17 |
| `pdagadjmat.txt`, `pdagadjmat.dot` | Its CPDAG (the equivalence class: arcs whose direction the data can't decide become undirected) | same |
| `gobnilp-data24.log` | GOBNILP's console output: objective −3411.597651 | `make smoke-test`, 2026-11-15 |

Re-running `make smoke-test` with GOBNILP in `~/tools/gobnilp/` gives the same objective and
byte-identical adjmat/pdagadjmat files.
