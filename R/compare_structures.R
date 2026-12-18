# CPDAG comparison: compare the GOBNILP (exact) and hill-climbing (hc) structures as CPDAGs.
#
# Why CPDAGs: two DAGs that differ only in the direction of some arcs can be "Markov equivalent"
# (same independences, same BIC, so the data cannot tell them apart). The CPDAG of a DAG keeps
# an arc directed only when every equivalent DAG has it in that direction ("compelled") and draws
# the others undirected. Comparing CPDAGs therefore shows only the differences that are real.
# Concept: docs/explainers/markov-equivalence-and-cpdags.md. Code walkthrough:
# docs/code-guide/structure-comparison.md. bnlearn = docs/references.md#scutari2010.
#
# Inputs:  two bnlearn model strings written by scripts/export_model_strings.py
#          (results/baseline-verification/2026-11-16-cpdag-comparison/{gobnilp,hc}-modelstring.txt), and
#          GOBNILP's own DAG and CPDAG files (results/baseline/2026-09-07-structures/adjmat.txt, pdagadjmat.txt),
#          used only as a cross-check of bnlearn's cpdag(), and the variable-names file
#          (data/processed/bn-data-44-varnames.txt), which fixes the node order. bnlearn itself
#          sorts nodes alphabetically (a1, a10, a11, ...), but GOBNILP's matrices and our CSVs
#          use the data order (a1, a2, a3, ...), so every matrix is indexed by name in that order.
# Outputs (in the output folder, default results/baseline-verification/2026-11-16-cpdag-comparison/):
#   structure-metrics.csv   metric, value: arc counts, shd(), hamming(), compare() on DAGs and CPDAGs
#   cpdag-diff.csv          one row per pair of nodes joined in either DAG, with its status
#   figures/cpdag-comparison.png and .pdf   the two CPDAGs side by side, differences coloured
#   The console output (saved as comparison-log.txt by make) repeats the metrics and counts.
# Run:     Rscript R/compare_structures.R [<model-string dir> <baseline structures dir> <varnames file> <out dir>]
#          (normally via `make baseline-verification`)
#
# Edge status (column `status` of cpdag-diff.csv), for each pair {u, v} joined in either DAG:
#   same                 both DAGs have the arc in the same direction
#   reversed-equivalent  opposite directions, and the edge is undirected in BOTH CPDAGs:
#                        not a real difference (both directions are in each equivalence class)
#   reversed-compelled   opposite directions, and at least one CPDAG fixes the direction:
#                        a real difference
#   only-gobnilp / only-hc   the two nodes are joined in one structure only
# Column `compelled_in` (reversed edges only) says which CPDAG fixes the direction: "both" means
# the two equivalence classes demand opposite directions; "gobnilp" or "hc" means only that
# CPDAG fixes it, while the other leaves the edge undirected, i.e. would also allow it.
# Column `cpdag_same` says whether the two CPDAGs mark the edge identically (same arrow or both
# undirected). A "same" edge can still have cpdag_same = FALSE: compelled in one CPDAG (because
# of a v-structure elsewhere in that graph) and undirected in the other. shd() counts those.
#
# The functions are tested by R/tests/test_compare_structures.R (run by `make test`).

suppressPackageStartupMessages(library(bnlearn))
# igraph (used only for the figure) is NOT attached with library(): it has its own compare()
# function, which would hide bnlearn's. Its functions are called as igraph::<name> instead.

# ---------------------------------------------------------------- reading
# Build a bnlearn network from a file holding one model string, e.g. "[a3|a4][a4]".
read_network <- function(path) {
  model2network(trimws(readLines(path, warn = FALSE)[1]))
}

# Read one of GOBNILP's plain matrix files (adjmat.txt, pdagadjmat.txt): comma-separated 0/1,
# no header, rows and columns in variable order; row = parent, column = child. An undirected
# edge of a CPDAG is a 1 in both directions (row u col v AND row v col u).
read_gobnilp_matrix <- function(path, nodes) {
  m <- as.matrix(read.csv(path, header = FALSE))
  dimnames(m) <- list(nodes, nodes)
  m
}

# ---------------------------------------------------------------- edge marks
# How graph `g` joins u and v, as text: "u->v", "v->u", "u-v" (undirected) or "none".
# amat() is the adjacency matrix; an undirected CPDAG edge has a 1 in both cells.
edge_mark <- function(m, u, v) {
  uv <- m[u, v] == 1
  vu <- m[v, u] == 1
  if (uv && vu) return(paste0(u, "-", v))
  if (uv) return(paste0(u, "->", v))
  if (vu) return(paste0(v, "->", u))
  "none"
}

# Classify every pair of nodes joined in either DAG (statuses in the header comment).
# dag_a, dag_b: bnlearn networks over the same nodes; labels name them in the column names;
# node_order: the node order to use (default NULL = bnlearn's alphabetical order).
# Returns a data frame: node_u, node_v (u before v in the node order), <a>_dag, <b>_dag,
# <a>_cpdag, <b>_cpdag, status, compelled_in, cpdag_same. Rows are ordered by status, then by
# node order.
classify_edges <- function(dag_a, dag_b, labels = c("gobnilp", "hc"), node_order = NULL) {
  nodes <- if (is.null(node_order)) nodes(dag_a) else node_order
  stopifnot(setequal(nodes, nodes(dag_a)), setequal(nodes, nodes(dag_b)))
  A <- amat(dag_a)[nodes, nodes]
  B <- amat(dag_b)[nodes, nodes]
  CA <- amat(cpdag(dag_a))[nodes, nodes]
  CB <- amat(cpdag(dag_b))[nodes, nodes]
  joined <- (A + t(A) + B + t(B)) > 0           # skeleton of the union, symmetric
  rows <- list()
  for (i in seq_along(nodes)) for (j in seq_along(nodes)) {
    if (j <= i || !joined[i, j]) next            # each unordered pair once
    u <- nodes[i]; v <- nodes[j]
    da <- edge_mark(A, u, v); db <- edge_mark(B, u, v)
    ca <- edge_mark(CA, u, v); cb <- edge_mark(CB, u, v)
    status <- if (da == "none") {
      paste0("only-", labels[2])
    } else if (db == "none") {
      paste0("only-", labels[1])
    } else if (da == db) {
      "same"
    } else if (ca == paste0(u, "-", v) && cb == paste0(u, "-", v)) {
      "reversed-equivalent"
    } else {
      "reversed-compelled"
    }
    undirected <- paste0(u, "-", v)
    compelled_in <- if (status != "reversed-compelled") "" else
      if (ca != undirected && cb != undirected) "both" else
      if (ca != undirected) labels[1] else labels[2]
    rows[[length(rows) + 1]] <- data.frame(
      node_u = u, node_v = v, a_dag = da, b_dag = db, a_cpdag = ca, b_cpdag = cb,
      status = status, compelled_in = compelled_in, cpdag_same = (ca == cb),
      stringsAsFactors = FALSE)
  }
  out <- do.call(rbind, rows)
  names(out)[3:6] <- c(paste0(labels[1], "_dag"), paste0(labels[2], "_dag"),
                       paste0(labels[1], "_cpdag"), paste0(labels[2], "_cpdag"))
  status_order <- c("same", "reversed-equivalent", "reversed-compelled",
                    paste0("only-", labels))
  out[order(match(out$status, status_order)), , drop = FALSE]
}

# ---------------------------------------------------------------- summary numbers
# Number of directed and undirected arcs of a (CP)DAG, from its adjacency matrix.
count_arcs <- function(g) {
  m <- amat(g)
  undirected <- sum(m == 1 & t(m) == 1) / 2
  c(directed = sum(m) - 2 * undirected, undirected = undirected)
}

# All the numbers asked for in the CPDAG comparison, as a two-column data frame (metric, value).
# compare(target, current): tp = arcs in both; fp = in current only; fn = in target only.
# We pass GOBNILP as `target` and hc as `current`; neither is the "truth", so read fp as
# "only in hc" and fn as "only in GOBNILP".
structure_metrics <- function(dag_a, dag_b, labels = c("gobnilp", "hc")) {
  cp_a <- cpdag(dag_a); cp_b <- cpdag(dag_b)
  ca <- count_arcs(cp_a); cb <- count_arcs(cp_b)
  cmp_dag <- compare(dag_a, dag_b)
  cmp_cp <- compare(cp_a, cp_b)
  vals <- c(
    narcs(dag_a), narcs(dag_b),
    ca[["directed"]], ca[["undirected"]], cb[["directed"]], cb[["undirected"]],
    nrow(vstructs(dag_a)), nrow(vstructs(dag_b)),
    shd(dag_a, dag_b),                 # on CPDAGs (bnlearn's default, cpdag = TRUE)
    shd(dag_a, dag_b, cpdag = FALSE),  # on the DAGs as they are
    hamming(dag_a, dag_b),             # skeletons only (directions ignored)
    cmp_dag$tp, cmp_dag$fp, cmp_dag$fn,
    cmp_cp$tp, cmp_cp$fp, cmp_cp$fn)
  a <- labels[1]; b <- labels[2]
  data.frame(metric = c(
    paste0("arcs_", a, "_dag"), paste0("arcs_", b, "_dag"),
    paste0("directed_", a, "_cpdag"), paste0("undirected_", a, "_cpdag"),
    paste0("directed_", b, "_cpdag"), paste0("undirected_", b, "_cpdag"),
    paste0("vstructures_", a), paste0("vstructures_", b),
    "shd_cpdag", "shd_dag", "hamming_skeleton",
    "compare_dag_tp", "compare_dag_fp_only_hc", "compare_dag_fn_only_gobnilp",
    "compare_cpdag_tp", "compare_cpdag_fp_only_hc", "compare_cpdag_fn_only_gobnilp"),
    value = vals, stringsAsFactors = FALSE)
}

# ---------------------------------------------------------------- figure
# Colours: the first three slots of the dataviz skill's validated categorical palette
# (blue, orange, aqua), plus grey for unchanged edges. Line style is a second cue, so the
# figure can be read without colour (dashed = edge exists in this model only).
STATUS_STYLE <- data.frame(
  status = c("same", "reversed-equivalent", "reversed-compelled", "only-this-model"),
  colour = c("#a3a3a3", "#2a78d6", "#eb6834", "#1baf7a"),
  lty    = c(1, 1, 1, 2),
  width  = c(1.2, 2.6, 2.6, 2.6),
  label  = c("same direction in both DAGs",
             "reversed, undirected in both CPDAGs (equivalent: no real difference)",
             "reversed, direction compelled in a CPDAG (real difference)",
             "edge only in this model (real difference)"),
  stringsAsFactors = FALSE)

# Draw one CPDAG with a fixed layout (one row of `layout` per node, in the order `nodes`).
# diff: output of classify_edges, which gives each edge its colour and line style.
plot_one_cpdag <- function(cp, diff, nodes, layout, title) {
  m <- amat(cp)[nodes, nodes]
  g <- igraph::graph_from_adjacency_matrix(m, mode = "directed")  # undirected = two opposite arcs
  el <- igraph::as_edgelist(g)
  # keep ONE arc for an undirected pair (drawn without an arrowhead)
  undirected <- m[cbind(el[, 2], el[, 1])] == 1
  keep <- !undirected | (match(el[, 1], nodes) < match(el[, 2], nodes))
  g <- igraph::delete_edges(g, which(!keep))
  el <- igraph::as_edgelist(g)
  undirected <- m[cbind(el[, 2], el[, 1])] == 1
  # status of each drawn edge, looked up by its unordered pair
  key <- function(u, v) ifelse(match(u, nodes) < match(v, nodes), paste(u, v), paste(v, u))
  st <- diff$status[match(key(el[, 1], el[, 2]), paste(diff$node_u, diff$node_v))]
  st[st %in% c("only-gobnilp", "only-hc")] <- "only-this-model"
  sty <- STATUS_STYLE[match(st, STATUS_STYLE$status), ]
  plot(g, layout = layout, main = title,
       vertex.size = 7, vertex.color = "#ffffff", vertex.frame.color = "#555555",
       vertex.label.color = "#1a1a1a", vertex.label.cex = 0.8, vertex.label.family = "sans",
       edge.color = sty$colour, edge.lty = sty$lty, edge.width = sty$width,
       edge.arrow.size = 0.6, edge.arrow.mode = ifelse(undirected, 0, 2))
}

# Side-by-side figure of the two CPDAGs, written as PNG and PDF into `fig_dir`.
# Both panels use the SAME node positions (computed once on the union of both skeletons), so
# a node is in the same place in both drawings and differences are easy to spot.
plot_cpdags <- function(dag_a, dag_b, diff, fig_dir, node_order = NULL) {
  nodes <- if (is.null(node_order)) nodes(dag_a) else node_order
  dir.create(fig_dir, showWarnings = FALSE, recursive = TRUE)
  union <- (amat(dag_a) + t(amat(dag_a)) + amat(dag_b) + t(amat(dag_b)))[nodes, nodes] > 0
  set.seed(1)                                   # the layout algorithm starts from random positions
  lay <- igraph::layout_with_kk(igraph::graph_from_adjacency_matrix(union * 1, mode = "undirected"))
  titles <- c("GOBNILP (exact search): CPDAG", "Hill-climbing (bnlearn hc): CPDAG")
  draw <- function() {
    layout(matrix(c(1, 2, 3, 3), nrow = 2, byrow = TRUE), heights = c(10, 1.4))
    par(mar = c(0.5, 0.5, 2.5, 0.5))
    plot_one_cpdag(cpdag(dag_a), diff, nodes, lay, titles[1])
    plot_one_cpdag(cpdag(dag_b), diff, nodes, lay, titles[2])
    par(mar = c(0, 0, 0, 0))
    plot.new()
    # number of edges per status, shown in the legend (only-this-model = both "only-" groups)
    st <- ifelse(diff$status %in% c("only-gobnilp", "only-hc"), "only-this-model", diff$status)
    n <- table(factor(st, levels = STATUS_STYLE$status))
    labs <- paste0(STATUS_STYLE$label, ": ", as.integer(n), " edges")
    legend("center", legend = labs, col = STATUS_STYLE$colour,
           lty = STATUS_STYLE$lty, lwd = STATUS_STYLE$width, ncol = 2, bty = "n", cex = 0.95,
           title = "Edge status (arrow = direction compelled in that CPDAG; plain line = undirected)")
  }
  png(file.path(fig_dir, "cpdag-comparison.png"), width = 2400, height = 1350, res = 150)
  draw(); invisible(dev.off())
  pdf(file.path(fig_dir, "cpdag-comparison.pdf"), width = 16, height = 9)
  draw(); invisible(dev.off())
}

# ---------------------------------------------------------------- main
main <- function(args = commandArgs(trailingOnly = TRUE)) {
  options(width = 150)   # print wide tables on one line
  ms_dir   <- if (length(args) >= 1) args[1] else "results/baseline-verification/2026-11-16-cpdag-comparison"
  p1_dir   <- if (length(args) >= 2) args[2] else "results/baseline/2026-09-07-structures"
  varnames <- if (length(args) >= 3) args[3] else "data/processed/bn-data-44-varnames.txt"
  out_dir  <- if (length(args) >= 4) args[4] else ms_dir
  dir.create(out_dir, showWarnings = FALSE, recursive = TRUE)

  gob <- read_network(file.path(ms_dir, "gobnilp-modelstring.txt"))
  hc  <- read_network(file.path(ms_dir, "hc-modelstring.txt"))
  nodes <- scan(varnames, what = "", quiet = TRUE)   # data order: a1, a2, ..., d14
  stopifnot(setequal(nodes, nodes(gob)), setequal(nodes, nodes(hc)))

  # Cross-check 1: our GOBNILP DAG equals GOBNILP's own adjmat.txt.
  # Cross-check 2: bnlearn's cpdag() of it equals GOBNILP's own pdagadjmat.txt
  # (two independent implementations of the CPDAG construction).
  dag_file   <- read_gobnilp_matrix(file.path(p1_dir, "adjmat.txt"), nodes)
  cpdag_file <- read_gobnilp_matrix(file.path(p1_dir, "pdagadjmat.txt"), nodes)
  same_dag   <- all(amat(gob)[nodes, nodes] == dag_file)
  same_cpdag <- all(amat(cpdag(gob))[nodes, nodes] == cpdag_file)
  cat("GOBNILP DAG from the log equals GOBNILP's adjmat.txt:      ", same_dag, "\n")
  cat("bnlearn cpdag() equals GOBNILP's own CPDAG (pdagadjmat.txt):", same_cpdag, "\n")
  if (!same_dag || !same_cpdag) stop("cross-check against GOBNILP's own files failed")

  metrics <- structure_metrics(gob, hc)
  write.csv(metrics, file.path(out_dir, "structure-metrics.csv"), row.names = FALSE)
  cat("\nStructure metrics (GOBNILP = target, hc = current in compare()):\n")
  print(metrics, row.names = FALSE)

  diff <- classify_edges(gob, hc, node_order = nodes)
  write.csv(diff, file.path(out_dir, "cpdag-diff.csv"), row.names = FALSE)
  cat("\nEdges by status (pairs joined in either DAG):\n")
  print(table(factor(diff$status, levels = c("same", "reversed-equivalent",
        "reversed-compelled", "only-gobnilp", "only-hc"))))
  cat("Reversed-compelled edges by the CPDAG that fixes the direction:\n")
  print(table(diff$compelled_in[diff$status == "reversed-compelled"]))
  cat("Edges with the same DAG direction but different CPDAG marks:",
      sum(diff$status == "same" & !diff$cpdag_same), "\n")
  cat("\nEvery edge that is not 'same':\n")
  print(diff[diff$status != "same", ], row.names = FALSE)

  plot_cpdags(gob, hc, diff, file.path(out_dir, "figures"), node_order = nodes)
  cat("\nWrote", file.path(out_dir, c("structure-metrics.csv", "cpdag-diff.csv",
      "figures/cpdag-comparison.png", "figures/cpdag-comparison.pdf")), sep = "\n  ")
}

if (sys.nframe() == 0L) main()   # run main() only when called with Rscript, not when sourced
