# Bayesian networks: a joint distribution built from small tables

Terms used here (one-line definitions in the [glossary](../glossary.md)):
[Bayesian network](../glossary.md#bayesian-network), [DAG](../glossary.md#dag),
[parent set](../glossary.md#parent-set), [family](../glossary.md#family),
[CPT](../glossary.md#cpt), [joint distribution](../glossary.md#joint-distribution),
[factorization](../glossary.md#factorization),
[conditional independence](../glossary.md#conditional-independence),
[free parameter](../glossary.md#free-parameter), [STD](../glossary.md#std),
[structure learning](../glossary.md#structure-learning).
This is the first explainer in the [reading order](README.md); it assumes no background.

## 1. Plain-words definition

Our data are answers to 44 survey questions (a1–a30, d1–d14) from 1661 people, each answer
coded as −1, 0 or +1. A **joint probability distribution** says how likely *every* combination
of the 44 answers is. Written out as one big table, it would need a probability for each of the
3^44 combinations, which is 3^44 − 1 ≈ 9.8 × 10^20 free numbers. Nobody can store that table,
and 1661 rows of data could never estimate it.

A **Bayesian network (BN)** writes the same kind of distribution with far fewer numbers. It has
two parts:

1. **A structure**: a *directed acyclic graph* (DAG). Each variable is a **node**. An arrow
   X → Y makes X a **parent** of Y (and Y a **child** of X). "Acyclic" means that following the
   arrows you can never come back to where you started.
2. **One conditional probability table (CPT) per node**: the probabilities of the node's values
   *given* each combination of its parents' values. A node without parents just has its own
   plain distribution.

The rule that joins the parts is the **factorization** (the "chain rule" of BNs):

    P(all 44 variables) = product over the nodes X of  P(X | parents of X)

So the network needs only the 44 small tables, not the giant one.

**What the arrows claim.** A missing arrow is a claim about the data: a **conditional
independence**. The basic rule (the *local Markov property*): every node is independent of all
the nodes that are not its descendants, once you know its parents. "Independent given Z" means:
if you already know Z, learning the other variable does not change your probabilities.

A node together with its parent set is called a **family**. Everything in this project (BIC,
scoring, pruning) is computed family by family.

## 2. Why it matters in this project

- **Structure learning** means choosing the DAG from data. The two structures in this project
  are GOBNILP's exact one and bnlearn's hill-climbing one ([GOBNILP explainer](gobnilp-and-exact-search.md)).
- **The CPT type** is *how* each table is written. With standard tables (STD) every row is a free
  distribution; MLR and OLR write the same kind of table with fewer numbers
  ([CPT types](cpt-types.md)). Choosing the type per node, together with the structure, is the
  goal of the project.
- Because the factorization is a product, the log-likelihood and the BIC of a network are
  **sums over families** ([BIC](bic.md)). This is what makes it possible to score each family
  separately and then search over combinations.

## 3. Worked example with our data

**A two-node network: a3 → a4** (a piece of the hill-climbing structure, where a3 has no
parents and a4's only parent is a3). Counts from `data/raw/BN-data.csv`:

| a3 \ a4 | −1 | 0 | +1 | total |
|---|---|---|---|---|
| −1 | 1118 | 58 | 68 | 1244 |
| 0 | 137 | 61 | 16 | 214 |
| +1 | 114 | 30 | 59 | 203 |

The two CPTs (standard tables, probabilities estimated as count / total):

- P(a3): −1: 1244/1661 = 0.749, 0: 214/1661 = 0.129, +1: 203/1661 = 0.122. (2 free numbers:
  the third is 1 minus the others.)
- P(a4 | a3), one row per value of a3 (6 free numbers):

  | a3 | P(a4 = −1) | P(a4 = 0) | P(a4 = +1) |
  |---|---|---|---|
  | −1 | 0.899 | 0.047 | 0.055 |
  | 0 | 0.640 | 0.285 | 0.075 |
  | +1 | 0.562 | 0.148 | 0.291 |

The factorization gives, for example, P(a3 = −1, a4 = −1) = P(a3 = −1) × P(a4 = −1 | a3 = −1)
= 0.749 × 0.899 = 0.673, which is exactly 1118/1661, the share of people who answered −1 to
both. With only two nodes and one arrow there is no saving (2 + 6 = 8 = 3² − 1 numbers); the
saving comes from the arrows that are *missing*.

**The whole network.** GOBNILP's structure has 69 arrows and at most 2 parents per node. With
standard tables it needs 2 numbers for its one parentless node, 6 for each of its 17 one-parent
nodes and 18 for each of its 26 two-parent nodes: 2 + 102 + 468 = **572** free numbers instead of
about 9.8 × 10^20. (The hill-climbing structure needs 536.)

**A claim the network makes.** In GOBNILP's structure, a3 has one parent (a4) and no children.
By the local Markov property, the model says: once you know someone's answer to a4, none of
the other 42 answers tells you anything more about their answer to a3. Whether that is true
in the data is exactly what the BIC trades off against the cost of extra parameters.

## 4. Where it appears in the code

- A structure is stored as a dictionary `{node: [parents]}` throughout the Python package:
  read from GOBNILP's log by `bnjoint.gobnilp_io.parse_parent_sets`, from an adjacency matrix
  by `bnjoint.structures.read_adjacency_csv`, and written as a bnlearn *model string* such as
  `[a3][a4|a3]` by `bnjoint.structures.to_bnlearn_modelstring`
  ([code guide](../code-guide/structure-comparison.md)).
- The STD log-likelihood of one family, computed from counts as in the table above:
  `bnjoint.cpt_scores.loglik_std` ([code guide](../code-guide/cpt-scoring.md)).
- In R, `bnlearn::model2network()` builds a network from a model string (`R/compare_structures.R`).

## 5. Common confusions

- **"An arrow means cause."** Not here. The arrows describe which variables are needed to
  predict which; learned from survey data, they are not proven causes. Many arrows can be
  reversed without changing what the model says
  ([Markov equivalence](markov-equivalence-and-cpdags.md)).
- **"No arrow between X and Y means X and Y are unrelated."** No. They can still be dependent
  through other nodes (X → Z → Y). A missing arrow only means "independent *given* the right
  other variables".
- **"The structure and the tables are learned together."** In the paper's two-stage method the
  structure comes first and the CPT types second. Doing both together is this project's
  method ([joint learning](../glossary.md#joint-learning)).
- **"A parentless node is unimportant."** A node with no parents just has a plain distribution;
  it can be the parent of many others (d11 in GOBNILP's structure has no parents but several
  children).

## 6. Check your understanding

1. How many free numbers does a standard table need for a node with 3 states and 2 parents
   with 3 states each?
2. Use the table above to compute P(a3 = +1, a4 = +1) with the factorization, and check it
   against the count.
3. Why must the graph be acyclic?
4. In GOBNILP's structure, a3's only parent is a4 and a3 has no children. Which variables is a3
   independent of, given a4?
5. Why is a network's log-likelihood a sum over its families?

### Answers

1. 3² = 9 parent combinations, each with a distribution over 3 values that has 2 free numbers:
   9 × 2 = 18.
2. P(a3 = +1) × P(a4 = +1 | a3 = +1) = (203/1661) × (59/203) = 59/1661 = 0.036, which is the
   share of people who answered +1 to both.
3. The factorization defines a proper distribution only when the nodes can be put in an order
   in which every parent comes before its children; a cycle makes that impossible.
4. All the other 42 variables: none of them is a descendant of a3.
5. The likelihood of each data row is a product over nodes of P(node | parents); the log turns
   that product into a sum, and summing over rows keeps it a sum per node.
