# Glossary

One-line definitions, alphabetical. Each points to where the term is explained properly.
Explainers link here the first time they use a term.

### Adjacency matrix
A square table of 0/1 with one row and one column per variable; a 1 in row u, column v means an
arc u → v. The project's files (`adjmat.txt`, `bnlearn-hc-dag.csv`) use row = parent, column = child.

### Alpha
scoring2a's penalty setting; alpha = 1 gives the true BIC penalty (decision 5;
[setup.md §6](setup.md#6-scoring2a-local-bic-scores)).

### Bayesian network
*BN.* A [DAG](#dag) over variables plus one [CPT](#cpt) per variable; together they define a joint
probability distribution ([explainer](explainers/bayesian-networks.md)).

### BIC
*Bayesian Information Criterion.* Score = [log-likelihood](#log-likelihood) − (log N / 2) × [free parameters](#free-parameter);
higher is better (paper eq. 7/9). Rewards fit, penalizes complexity
([explainer](explainers/bic.md)).

### `.bnsl` file
GOBNILP's input: [local scores](#local-score) with a header line of variable names and
`SCORES START` ([setup.md §8](setup.md#8-the-bnsl-header-gobnilp-needs)).

### Child
A node Y is a child of X when there is an arrow X → Y ([explainer](explainers/bayesian-networks.md)).

### Cluster constraint
In GOBNILP's [ILP](#integer-linear-program): for a group of nodes, at least one of them has all its
parents outside the group. Together these rule out cycles ([explainer](explainers/gobnilp-and-exact-search.md)).

### Compelled arc
An arc of a [CPDAG](#cpdag) whose direction is the same in every DAG of the
[equivalence class](#equivalence-class); drawn as an arrow. Other edges are undirected
([explainer](explainers/markov-equivalence-and-cpdags.md)).

### Conditional independence
X and Y are independent given Z if, once Z is known, learning Y does not change the
probabilities of X. The missing arrows of a [DAG](#dag) encode such claims ([explainer](explainers/bayesian-networks.md)).

### Convergence
An iterative fitting method (used for MLR and OLR) *converged* when it stopped at a maximum
rather than running out of iterations. Recorded per fit since the tie-rule fix (decision 56).

### CPDAG
*completed partially directed acyclic graph.* One graph for a whole [equivalence class](#equivalence-class): [compelled arcs](#compelled-arc) are
arrows, all other edges undirected (`pdagadjmat.*`; [explainer](explainers/markov-equivalence-and-cpdags.md)).

### CPT
*conditional probability table.* For one variable, the probabilities of its states given each combination of its parents' states.
Here it can be written three ways: [STD](#std), [MLR](#mlr), [OLR](#olr)
([explainer](explainers/cpt-types.md)).

### Cross-validation
Estimating how well a model does on new data: split the rows into k parts (the paper: 10), fit
on k − 1 parts, evaluate on the rest, repeat. The paper's Figure 4 numbers come from it, so they
are not comparable with my full-data BIC ([explainer](explainers/bic.md#5-common-confusions)).

### Cut-point
*threshold.* In [OLR](#olr), the numbers that split one continuous score into the ordered child states.

### Cutting plane
A constraint added to an [LP relaxation](#lp-relaxation) only when its current solution breaks it;
how GOBNILP handles its very many [cluster constraints](#cluster-constraint) ([explainer](explainers/gobnilp-and-exact-search.md)).

### DAG
*directed acyclic graph.* Arrows between variables with no cycle; the structure of a [Bayesian network](#bayesian-network).

### Dummy coding
Replacing a 3-state parent by two 0/1 columns ("is it 0?", "is it +1?"); the third state is the
[reference state](#reference-state). Used by [MLR](#mlr).

### Equivalence class
All DAGs that are [Markov equivalent](#markov-equivalence) to a given DAG; drawn as one
[CPDAG](#cpdag).

### Exact search
Structure learning that is guaranteed to find the best-scoring DAG for the given
[local scores](#local-score), e.g. [GOBNILP](#gobnilp). Opposite: [greedy search](#greedy-search) ([explainer](explainers/gobnilp-and-exact-search.md)).

### Factorization
P(all variables) = product over nodes of P(node | its parents): how a
[Bayesian network](#bayesian-network) builds the joint distribution from its CPTs ([explainer](explainers/bayesian-networks.md)).

### Family
A variable together with its [parent set](#parent-set). BIC is computed per family.

### Free parameter
A number in a model that is fitted to the data and not fixed by others (e.g. probabilities that
must sum to 1 have one fewer free parameter than states).

### GOBNILP
J. Cussens's program for [exact](#exact-search) BN structure learning by integer programming,
running on [SCIP](#scip) ([explainer](explainers/gobnilp-and-exact-search.md); [setup.md §7](setup.md#7-scip-and-gobnilp-exact-structure-search)).

### Greedy search
*hill-climbing.* Structure learning that repeatedly makes the single change (add, remove or reverse an arc) that
improves the score most, and stops when none does. Fast, but can stop at a local optimum.
bnlearn's `hc()` is used by the paper ([explainer](explainers/gobnilp-and-exact-search.md)).

### Hamming distance (skeleton)
The number of node pairs joined in one graph's [skeleton](#skeleton) but not the other's
(bnlearn `hamming()`; directions ignored).

### Integer linear program
*ILP.* An optimization problem with whole-number (here 0/1) variables, a linear objective and
linear constraints; GOBNILP writes structure learning as one ([explainer](explainers/gobnilp-and-exact-search.md)).

### Joint distribution
The probability of every combination of values of all the variables at once
([explainer](explainers/bayesian-networks.md)).

### Joint learning
Choosing the structure and each node's CPT type together: every [parent set](#parent-set) is
scored with the best of the three CPT types before the structure search. This project's
method. Opposite: [two-stage learning](#two-stage-learning).

### Local optimum
A solution that no single small change improves, although a better one exists elsewhere;
[greedy search](#greedy-search) can stop at one ([explainer](explainers/gobnilp-and-exact-search.md)).

### Local score
The BIC of one [family](#family). The score of a network is the sum of its local scores.

### Log-likelihood
How probable the data are under a model, on a log scale (always ≤ 0 here). Maximized when
fitting.

### LP relaxation
An [ILP](#integer-linear-program) with its variables allowed to take fractional values. Fast to solve;
its optimum is an upper bound on the ILP's ([explainer](explainers/gobnilp-and-exact-search.md)).

### Markov equivalence
Two DAGs are Markov equivalent if they imply the same independences: same [skeleton](#skeleton)
and same [v-structures](#v-structure). The data can't tell them apart, and with STD tables they
have the same BIC. Represented by a [CPDAG](#cpdag)
([explainer](explainers/markov-equivalence-and-cpdags.md)).

### Meek rules
Rules that orient further edges of a [CPDAG](#cpdag) once the [v-structures](#v-structure) are known, e.g.
rule 1: if X → Z, Z – W, and X and W are not joined, then Z → W
([explainer](explainers/markov-equivalence-and-cpdags.md#1-plain-words-definition)).

### MLR
*multinomial logistic regression.* CPT type: log-odds of each child state are a sum of one coefficient per parent state
([dummy-coded](#dummy-coding)). (k−1)(1 + n(k−1)) parameters ([explainer](explainers/cpt-types.md)).

### Model string
bnlearn's one-line text form of a network, `[child|parent1:parent2]` per node, e.g.
`[a4][a3|a4]`; read by `model2network()` ([code guide](code-guide/structure-comparison.md)).

### Node
A variable in a [Bayesian network](#bayesian-network), drawn as a point of the [DAG](#dag) ([explainer](explainers/bayesian-networks.md)).

### OLR
*ordinal logistic regression.* CPT type for an ordered child: one slope per parent (parent values used as numbers) and k−1
[cut-points](#cut-point). (k−1) + n parameters ([explainer](explainers/cpt-types.md)).

### Optimality gap
The distance between the best solution found and the solver's upper bound; 0 % means the
solution is proven optimal ([explainer](explainers/gobnilp-and-exact-search.md)).

### Palim
scoring2a's maximum number of parents per variable (I use 9; decision 5).

### Parent configuration
One combination of parent values, e.g. (a19 = −1, a27 = +1). n parents with 3 states have 3^n.

### Parent set
The variables with an arrow into a given variable ([explainer](explainers/bayesian-networks.md)).

### Penalty weight
log(N)/2: the BIC cost of one free parameter.

### Pipeline
A chain of programs in which each one's output is the next one's input; ours is run by
`make baseline` and `make baseline-verification` ([explainer](explainers/pipeline-end-to-end.md)).

### Pruning
Removing candidate parent sets from the lists before structure search, to save time. **Safe**
pruning never removes a parent set that an optimal network uses ([safe pruning rule](#safe-pruning-rule)).

### Reference state
The state whose log-odds are fixed at 0 in [MLR](#mlr); others are compared with it. Here −1.

### Safe pruning rule
A [pruning](#pruning) rule proven never to change the optimum. In this project a rule is only
called safe when a test shows the pruned and unpruned lists give the same GOBNILP optimum
(CONTRIBUTING.md; [reading notes](reading-notes/README.md)).

### SCIP
The integer-programming solver GOBNILP runs on (with the LP solver SoPlex).

### scoring2a
C. P. de Campos's program that computes [local BIC scores](#local-score) of candidate parent
sets with STD tables, with built-in [pruning](#pruning) ([code guide](code-guide/scoring2a.md)).

### SHD (structural Hamming distance)
The number of edges marked differently in two graphs (missing in one, or a different
direction/undirected mark). bnlearn's `shd()` compares the [CPDAGs](#cpdag) by default
([explainer](explainers/markov-equivalence-and-cpdags.md#5-common-confusions)).

### Skeleton
A DAG with the arrow directions ignored: which pairs of nodes are joined.

### STD
*standard / general table.* CPT type with a free distribution for every [parent configuration](#parent-configuration):
(k−1)·k^n parameters ([explainer](explainers/cpt-types.md)).

### Structure learning
Choosing a Bayesian network's [DAG](#dag) from data, here by maximizing [BIC](#bic)
([explainer](explainers/gobnilp-and-exact-search.md)).

### Table-only BIC
The [BIC](#bic) of a network in which every node uses an [STD](#std) table: the sum of the STD
local scores ([explainer](explainers/bic.md)).

### Tie rule
How the CPT type is chosen when BICs are (numerically) equal: within 1e-6 counts as a tie, and
ties go to STD, then OLR, then MLR (decision 55; [explainer](explainers/one-parent-mlr-equals-std.md)).

### Two-stage BIC
The [BIC](#bic) of the [two-stage](#two-stage-learning) model: the sum over nodes of the BIC of
each node's chosen CPT type ([explainer](explainers/bic.md)).

### Two-stage learning
The paper's method: learn the structure with STD tables first, then choose each node's CPT type
on that fixed structure. The baseline ([report](reports/baseline.md)).

### V-structure
Three nodes X → Z ← Y with X and Y not joined (Z is an unshielded *collider*). Two DAGs are
[Markov equivalent](#markov-equivalence) only if they have the same v-structures
([explainer](explainers/markov-equivalence-and-cpdags.md)).
