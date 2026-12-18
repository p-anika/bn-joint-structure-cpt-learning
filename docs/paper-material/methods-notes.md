# Methods notes (paper-style)

Paragraphs describing exactly what was done, to assemble the Methods section later. Results
are not repeated here; they are in `docs/reports/`. Software versions are not repeated either:
they are in [`docs/setup.md`, "Versions in use"](../setup.md#versions-in-use); fill them in from
there when writing the paper. Appended as the work goes on; the topic is in brackets.

## Data [baseline; verified in the baseline verification]

We use the data set of Vomlel ([vomlel2026](../references.md#vomlel2026)): 1661 respondents and 44 variables
(a1–a30, d1–d14), each with three states coded −1, 0, +1. The file was provided by the author
(`data/raw/BN-data.csv`). It was obtained from the preprocessed survey responses on a 1–7 scale
by mapping answers 1–3 to −1, 4 to 0 and 5–7 to +1; re-running the author's conversion code on
the preprocessed file reproduces the data file exactly. All 44 variables are treated as
categorical with k = 3 states.

## Local scores and exact structure learning [baseline]

Local BIC scores were computed with `scoring2a` (based on GOBNILP's scoring code by J. Cussens,
modified by C. P. de Campos), compiled with g++ (`-O2`), with alpha = 1 (the standard
BIC penalty), a maximum of 9 parents per node, and its built-in pruning enabled: a parent set
is dropped when one of its subsets scores at least as well, and a parent set and all its
supersets are skipped by the bound of de Campos and Ji ([decampos2011](../references.md#decampos2011), Theorem 4); the
entropy-based rules of de Campos et al. ([decampos2018](../references.md#decampos2018)) are not part of this program. The score is
BIC = LL − (log N / 2)·C, with natural logarithms and C = (k − 1)·k^n free parameters for a
node with n parents, counting all parent configurations. The BIC-optimal directed acyclic graph
for these local scores was found with GOBNILP ([gobnilp](../references.md#gobnilp); method:
[cussens2011](../references.md#cussens2011)) using the
SCIP Optimization Suite (SCIP with the LP solver SoPlex), which solved the problem to a gap of
0 %.

## CPT types on a fixed structure (two-stage method) [baseline]

For each node of the learned structure, three CPT types were fitted by maximum likelihood on
all 1661 rows and compared by BIC: a general table (STD; closed-form counts), multinomial
logistic regression (MLR; each parent dummy-coded with state −1 as reference; (k − 1)(1 + n(k − 1))
parameters) and ordinal logistic regression (OLR; logit link, parents entering as their numeric
values −1/0/+1; (k − 1) + n parameters). OLR is only considered for nodes with at least one
parent. MLR and OLR were fitted with the Python package statsmodels (`MNLogit`; `OrderedModel`
with BFGS). The type with the highest BIC was selected per node. Scores
within 10⁻⁶ of the best were treated as tied, and ties were resolved in favour of the simpler
type in the order STD, OLR, MLR. This matters for nodes with at most one parent, where STD and
MLR are the same model ([lemma](../theory/one-parent-mlr-equals-std.md)) and their computed
BICs differ only by floating-point error. For every MLR and OLR fit we recorded the optimizer's
convergence flag (results: [baseline-verification report](../reports/baseline-verification.md#cpt-types-on-the-exact-structure-2026-11-16)).

## Hill-climbing comparison [baseline]

For comparison, a structure was learned with the hill-climbing algorithm `hc` of the R
package bnlearn ([scutari2010](../references.md#scutari2010)) with the BIC score and default settings, after `set.seed(1)`,
which is how the structure in [vomlel2026](../references.md#vomlel2026) was obtained.

## Reproducibility [baseline verification]

All computations can be repeated from the original data with one command per stage (a
Makefile drives data conversion, local scoring, structure search, CPT fitting and the
comparisons). The original data files are kept unchanged with their SHA-256 checksums, and the
author's own conversion code reproduces the data file byte for byte. The scoring and
structure-learning programs are deterministic for a given input (bnlearn's hill-climbing was
run after `set.seed(1)`), and the scoring program is compiled from its source code. A complete
rebuild from the original data, into a separate folder, reproduced every intermediate file and
the learned structures byte for byte. Automated regression tests check that the code still
reproduces the reported CPT-type tables byte for byte and the reported BIC values to the last
digit. Source code, settings files and checksums are kept in the project repository.

## Reproducing the published model [baseline verification]

To validate the CPT-type fitting, we applied it to the structure learned by bnlearn's `hc`
(see the paragraph above), whose parent sets coincide with those of the published model
([vomlel2026](../references.md#vomlel2026), Table 2) for all 44 nodes. The same fitting and
selection procedure as above was used, unchanged, and its choice of CPT type per node was
compared with Table 2.

## Comparison of the exact and hill-climbing structures [baseline verification]

The exact structure (GOBNILP) and the hill-climbing structure (bnlearn `hc`) were compared as
Markov equivalence classes. For each network the completed partially directed acyclic graph
(CPDAG; [andersson1997](../references.md#andersson1997)) was computed with bnlearn's `cpdag()`;
for the exact structure it was confirmed to coincide with the CPDAG written by GOBNILP itself.
We report the structural Hamming distance between the CPDAGs (bnlearn `shd()`;
[tsamardinos2006](../references.md#tsamardinos2006)), the Hamming distance between the
skeletons (`hamming()`), and the arcs shared and not shared (`compare()`). Every pair of
variables adjacent in at least one network was classified as having the same orientation in
both DAGs, an opposite orientation that is undirected in both CPDAGs (a difference within the
equivalence class only), an opposite orientation compelled in at least one CPDAG, or an
adjacency present in only one network.

Each network was scored on all 1661 records with the BIC under two parameterizations: with a
general table at every node (table-only), and with the CPT type chosen per node by the
two-stage procedure (two-stage); network scores are sums of the local scores of the families.
The table-only local scores were computed independently by our implementation, by bnlearn
(`score(type = "bic")`) and by scoring2a, and compared family by family. The scores in Figure 4
of [vomlel2026](../references.md#vomlel2026) were obtained by 10-fold cross-validation and were
therefore not used for comparison. Finally, the CPT types chosen on the two structures were
compared node by node together with the nodes' parent sets.

The two CPDAGs are drawn side by side with the R package igraph, using one Kamada–Kawai layout
(random seed 1) for both panels so that the same variable is in the same place in each.

Software for these steps: R with bnlearn and igraph (figure); versions in `docs/setup.md`.
