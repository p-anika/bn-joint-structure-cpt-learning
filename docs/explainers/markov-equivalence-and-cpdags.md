# Markov equivalence and CPDAGs: when is a reversed arrow a real difference?

Terms used here (one-line definitions in the [glossary](../glossary.md)):
[DAG](../glossary.md#dag), [Bayesian network](../glossary.md#bayesian-network),
[parent set](../glossary.md#parent-set), [skeleton](../glossary.md#skeleton),
[v-structure](../glossary.md#v-structure), [Markov equivalence](../glossary.md#markov-equivalence),
[CPDAG](../glossary.md#cpdag), [compelled arc](../glossary.md#compelled-arc),
[SHD](../glossary.md#shd-structural-hamming-distance), [BIC](../glossary.md#bic).
Read [BIC](bic.md) first if "BIC" is new to you.

## 1. Plain-words definition

A Bayesian network's arrows look like "cause → effect", but a network learned from data
cannot always tell which way an arrow points. Often several DAGs say exactly the same thing
about which variables are independent of which. Such DAGs are called **Markov equivalent**.
The data cannot separate them, and they get **exactly the same BIC** when every node uses a
standard table (STD).

A standard result (see [koller2009](../references.md#koller2009), ch. 3) tells you when two
DAGs are Markov equivalent. They must have:

1. **the same skeleton**: the same pairs of nodes joined, if you ignore arrow directions; and
2. **the same v-structures**. A v-structure is a pattern X → Z ← Y where X and Y are *not*
   joined. Z is called a *collider*: two arrows "collide" in it.

The **CPDAG** (completed partially directed acyclic graph) is one picture of a whole
equivalence class. It keeps an arrow only if *every* DAG in the class has that arrow in the same
direction. Such an arrow is called **compelled**. Every other edge is drawn **undirected**
(a plain line), which means "both directions occur in this class"
([andersson1997](../references.md#andersson1997)).

There are two reasons an arrow becomes compelled:

- it is part of a v-structure (reversing it would destroy the v-structure); or
- reversing it would *create* a new v-structure, or a cycle. Example: if X → Z is compelled,
  Z — W is an edge, and X and W are not joined, then the edge must be Z → W. The direction
  W → Z would make a new v-structure X → Z ← W. This example is the first of the **Meek
  rules**, the orientation rules that are applied, after the v-structures, until no more
  edges can be oriented.

## 2. Why it matters in this project

We have two learned structures for the same data: the exact optimum (GOBNILP) and bnlearn's
hill-climbing (hc), which the paper used. They have many arrows in opposite directions. Jirka
asked (Sep 28) for a CPDAG comparison. The reason: if an arrow is reversed but undirected in
both CPDAGs, the reversal is not a real difference, because both structures could have used
either direction at no cost. Only differences between the CPDAGs are real differences in what
the two models claim about the data. Step 1.5.3 sorts every edge into "same", "reversed but
equivalent", "reversed and compelled", or "only in one model"
([report](../reports/phase-1.5.md#153-cpdag-comparison)).

It will matter again in Phase 2. Markov-equivalent DAGs have the same BIC *for standard
tables*. Once a node can use MLR or OLR instead, this is no longer guaranteed, because the CPT
type depends on which variables are the parents. That is an open question for joint learning
([report, open questions](../reports/phase-1.5.md#open-questions)).

## 3. Worked example with our data: the edge between a3 and a4

The two structures join a3 and a4 in opposite directions:

| | GOBNILP (exact) | hc (paper's structure) |
|---|---|---|
| DAG | a4 → a3, and a4 has parents {a1, a20} | a3 → a4, and a3 has no parents |
| CPDAG | **a4 → a3** (compelled) | **a3 — a4** (undirected) |

**Why is a3 — a4 undirected in hc's CPDAG?** In hc, a3 is a root (no parents), and a4's only
parent is a3. Nothing collides in a4, and the nearby arrows a4 — a1 and a1 — a27 are undirected
too. So you can flip the chain a3 → a4 → a1 → a27 to a3 ← a4 ← a1 ← a27 (or start it anywhere)
without creating or destroying a v-structure. All these DAGs are in hc's equivalence class.
Their BIC is identical: for a3 | a4 plus a4 alone, or for a3 alone plus a4 | a3, the sum is the
same. [Exercise 2](#6-check-your-understanding) asks you to check this with the counts below.

**Why is a4 → a3 compelled in GOBNILP's CPDAG?** In GOBNILP, a4 has two parents, a1 and a20, and
a1 and a20 are not joined. So **a1 → a4 ← a20 is a v-structure**. Its two arrows are compelled.
Now look at a4 — a3. a1 → a4 is compelled, and a1 and a3 are not joined. So the edge must leave
a4: a4 → a3. If it pointed into a4 instead (a3 → a4), a1 → a4 ← a3 would be a *new*
v-structure, and that DAG would be in a different equivalence class.

**So is the a3/a4 reversal a real difference?** In the narrow sense, the CPDAGs mark the edge
differently, so the two equivalence classes differ here. But hc's class *contains* the
direction GOBNILP chose (a4 → a3 is allowed in hc's class). The disagreement is not about this
edge in itself. It comes from a different edge, **a20 → a4, which only GOBNILP has**. That edge
creates the v-structure that compels a4 → a3. This is why `cpdag-diff.csv` has a column
`compelled_in`. For a3–a4 it says `gobnilp`: only GOBNILP's CPDAG fixes the direction. Compare
d1–d3: GOBNILP's CPDAG has d1 → d3 and hc's has d3 → d1, both compelled (`compelled_in` =
`both`). The two models there make genuinely opposite claims.

The counts behind a3 and a4 (all 1661 rows; rows = a4, columns = a3):

| a4 \ a3 | −1 | 0 | +1 |
|---|---|---|---|
| −1 | 1118 | 137 | 114 |
| 0 | 58 | 61 | 30 |
| +1 | 68 | 16 | 59 |

## 4. Where it appears in the code

- `R/compare_structures.R`: `cpdag()` (bnlearn) builds each CPDAG, `classify_edges()` gives
  every edge its status and `compelled_in`, `structure_metrics()` computes `shd()`, `hamming()`
  and `compare()`, and `plot_cpdags()` draws
  `results/phase-1.5/1.5.3-cpdag-comparison/figures/cpdag-comparison.png`. In that figure an
  arrowhead means compelled and a plain line means undirected.
- The same script checks bnlearn's CPDAG of the GOBNILP network against the CPDAG that GOBNILP
  itself wrote (`results/phase-1/pdagadjmat.txt`). Two independent programs agree.
- Code walkthrough: [code-guide/structure-comparison.md](../code-guide/structure-comparison.md).

## 5. Common confusions

- **"A reversed arrow is a mistake by one of the methods."** Not necessarily. If the edge is
  undirected in both CPDAGs, both directions fit the data equally well. The method just picked
  one of them.
- **"Undirected means the two variables are not related."** No. Undirected means they are
  directly related, but the data cannot say in which direction.
- **"A compelled arrow is a proven cause."** No. It is compelled *within this model class and
  this data*: the BIC prefers the v-structure. That is a statement about conditional
  independences, not about real-world causation.
- **"SHD counts reversed arrows."** bnlearn's `shd()` compares the **CPDAGs** by default
  (`cpdag = TRUE`), so a reversal that is undirected in both CPDAGs counts 0. An edge with the
  *same* direction in both DAGs can still count 1, if it is compelled in one CPDAG and
  undirected in the other. In our data this happens 6 times.
- **"Same skeleton means same model."** No. Same skeleton plus *different* v-structures means
  different independences. `hamming()` only compares skeletons. `shd()` also sees directions.

## 6. Check your understanding

1. GOBNILP has a1 → a4 ← a20 with a1 and a20 not joined. What would change if a1 and a20 were
   joined by an arrow?
2. Using the count table above, show that "a3 alone + a4 | a3" and "a4 alone + a3 | a4" have the
   same log-likelihood. (Hint: both equal the log-likelihood of the full 3 × 3 table.) Do they
   also have the same number of parameters?
3. In hc's CPDAG, a3 — a4 is undirected. Could a DAG in hc's equivalence class have a3 → a4 and
   a1 → a4 at the same time? Why or why not?
4. In the figure, an edge is grey (same direction in both DAGs) but drawn with an arrowhead on
   one side and as a plain line on the other. Does it count towards SHD on CPDAGs?
5. Why do we write "reversed but equivalent" only when the edge is undirected in *both* CPDAGs,
   and not when it is undirected in one of them?

### Answers

1. Then a1 → a4 ← a20 would be a *shielded* collider, not a v-structure. Its arrows might no
   longer be compelled, and a4 → a3 might become undirected too, depending on the rest of the
   graph.
2. The log-likelihood of a3 alone plus a4 | a3 is Σ N(a3) log(N(a3)/N) + Σ N(a3,a4) log(N(a3,a4)/N(a3)),
   which simplifies to Σ N(a3,a4) log(N(a3,a4)/N). That is the same as the other order. Parameters:
   2 + 6 = 8 against 6 + 2 = 8. So the BIC is the same.
3. No. With a1 and a3 not joined, a3 → a4 ← a1 would be a new v-structure, so that DAG would be
   in a different class. In hc's class the arrows run a3 → a4 → a1 or a3 ← a4 ← a1 (or
   a3 ← a4 → a1), never into a4 from both sides.
4. Yes. `shd()` compares the CPDAGs, and the CPDAGs mark that edge differently. This is the
   difference between the DAG-level SHD and the CPDAG-level SHD in
   `structure-metrics.csv`.
5. If it is undirected in only one CPDAG, the other CPDAG compels a direction. So the two
   classes do differ at this edge, even if one class allows both directions. Calling it
   "equivalent" would hide that difference. The column `compelled_in` says which side compels
   it.
