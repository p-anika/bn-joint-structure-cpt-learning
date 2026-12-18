# BIC comparison, part 1: table-only BIC of both learned structures with bnlearn's score().
#
# "Table-only" = every node uses a standard table (STD, a free distribution for each parent
# configuration). bnlearn's discrete BIC per node is
#     log-likelihood - (log N / 2) * (r - 1) * q
# with r = states of the node (3) and q = number of parent configurations (3^n); this is the
# paper's eq. 7/9 with natural log, the same formula as our Python (bnjoint.cpt_scores.bic_std)
# and scoring2a. Concept: docs/explainers/bic.md. bnlearn = docs/references.md#scutari2010.
#
# Inputs:  data/raw/BN-data.csv; the two model strings written by scripts/export_model_strings.py
#          (results/baseline-verification/2026-11-16-cpdag-comparison/{gobnilp,hc}-modelstring.txt).
# Output:  a CSV with one row per node: variable, bic_gobnilp, bic_hc
#          (default results/baseline-verification/2026-11-16-bic-comparison/bnlearn-bic-by-node.csv);
#          the console shows both network totals. scripts/compare_bic.py reads the CSV.
# Run:     Rscript R/score_bnlearn_bic.R [<data.csv> <model-string dir> <out.csv>]
#          (normally via `make baseline-verification`)

suppressPackageStartupMessages(library(bnlearn))

args <- commandArgs(trailingOnly = TRUE)
data_csv <- if (length(args) >= 1) args[1] else "data/raw/BN-data.csv"
ms_dir   <- if (length(args) >= 2) args[2] else "results/baseline-verification/2026-11-16-cpdag-comparison"
out_csv  <- if (length(args) >= 3) args[3] else
  "results/baseline-verification/2026-11-16-bic-comparison/bnlearn-bic-by-node.csv"

d <- read.csv(data_csv)
d[] <- lapply(d, as.factor)            # discrete network: every column a 3-level factor
stopifnot(all(sapply(d, nlevels) == 3)) # (r - 1) * q assumes all 3 states occur in the data

read_network <- function(path) model2network(trimws(readLines(path, warn = FALSE)[1]))
gob <- read_network(file.path(ms_dir, "gobnilp-modelstring.txt"))
hc  <- read_network(file.path(ms_dir, "hc-modelstring.txt"))

# by.node = TRUE returns one BIC per node instead of their sum; indexing by names(d) puts the
# rows in data order (a1, a2, ...), not bnlearn's alphabetical order.
by_node <- data.frame(
  variable    = names(d),
  bic_gobnilp = score(gob, d, type = "bic", by.node = TRUE)[names(d)],
  bic_hc      = score(hc,  d, type = "bic", by.node = TRUE)[names(d)])

dir.create(dirname(out_csv), showWarnings = FALSE, recursive = TRUE)
# write.csv would round to 15 significant digits; sprintf("%.17g") writes all 17, i.e. every
# bit of the number, so Python reads back exactly the values bnlearn computed.
out <- by_node
out[-1] <- lapply(out[-1], function(x) sprintf("%.17g", x))
write.csv(out, out_csv, row.names = FALSE, quote = FALSE)
options(digits = 17)
cat("bnlearn table-only BIC, GOBNILP structure:", score(gob, d, type = "bic"), "\n")
cat("bnlearn table-only BIC, hc structure:     ", score(hc, d, type = "bic"), "\n")
cat("Wrote", out_csv, "\n")
