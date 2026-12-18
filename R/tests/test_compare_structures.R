# Tests for R/compare_structures.R on tiny hand-made networks whose answers are known.
# Run: Rscript R/tests/test_compare_structures.R  (also run by `make test`, through
# tests/test_compare_structures_r.py). Prints "OK" and exits 0 when every check passes;
# stops with an error message otherwise.

source("R/compare_structures.R")   # defines the functions; main() does not run when sourced

check <- function(ok, what) if (!isTRUE(ok)) stop("FAILED: ", what) else cat("ok:", what, "\n")
status_of <- function(diff, u, v) diff$status[diff$node_u == u & diff$node_v == v]

# 1. Two chains in the same equivalence class: a->b->c and a<-b->c.
#    No v-structure, so every edge is undirected in both CPDAGs.
a <- model2network("[a][b|a][c|b]")
b <- model2network("[b][a|b][c|b]")
d <- classify_edges(a, b)
check(status_of(d, "a", "b") == "reversed-equivalent", "a-b reversed but equivalent")
check(status_of(d, "b", "c") == "same", "b-c same")
check(shd(a, b) == 0, "equivalent DAGs have SHD 0 on CPDAGs")
check(shd(a, b, cpdag = FALSE) == 1, "but SHD 1 on the DAGs")

# 2. A v-structure a->c<-b against the chain b->c->a (no v-structure).
#    The v-structure's CPDAG keeps a->c and b->c; the chain's CPDAG has them undirected.
v <- model2network("[a][b][c|a:b]")
ch <- model2network("[b][c|b][a|c]")
d <- classify_edges(v, ch)
check(status_of(d, "a", "c") == "reversed-compelled", "a-c reversed and compelled")
check(status_of(d, "b", "c") == "same", "b-c same direction in both DAGs")
check(d$compelled_in[d$node_u == "a" & d$node_v == "c"] == "gobnilp",
      "a-c compelled only in the first CPDAG")
check(!d$cpdag_same[d$node_u == "b" & d$node_v == "c"], "b-c: CPDAG marks differ")
check(d$gobnilp_cpdag[d$node_u == "b"] == "b->c" && d$hc_cpdag[d$node_u == "b"] == "b-c",
      "b-c marks: compelled vs undirected")

# 3. An edge compelled in BOTH CPDAGs, in opposite directions: two v-structures that share
#    the edge a-c, a->c<-b (collider c) and c->a<-e (collider a).
p1 <- model2network("[a][b][e][c|a:b]")
p2 <- model2network("[b][e][c][a|c:e]")
d <- classify_edges(p1, p2)
check(status_of(d, "a", "c") == "reversed-compelled" &&
      d$compelled_in[d$node_u == "a" & d$node_v == "c"] == "both", "a-c compelled in both")

# 4. An edge in one structure only.
x <- model2network("[a][b|a][c]")
y <- model2network("[a][b][c]")
d <- classify_edges(x, y)
check(nrow(d) == 1 && d$status == "only-gobnilp", "edge only in the first network")
d <- classify_edges(y, x)
check(d$status == "only-hc", "edge only in the second network")

# 5. Metric table: arc counts and v-structures of the v-structure example.
m <- structure_metrics(v, ch)
val <- function(name) m$value[m$metric == name]
check(val("arcs_gobnilp_dag") == 2 && val("vstructures_gobnilp") == 1, "metric table counts")
check(val("undirected_hc_cpdag") == 2 && val("directed_gobnilp_cpdag") == 2,
      "CPDAG arc counts")
check(val("hamming_skeleton") == 0, "same skeleton -> Hamming distance 0")

cat("OK\n")
