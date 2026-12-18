# Markov equivalence and CPDAGs: when is a reversed arrow a real difference?

Terms used here (one-line definitions in the [glossary](../glossary.md)):
[DAG](../glossary.md#dag), [Bayesian network](../glossary.md#bayesian-network),
[parent set](../glossary.md#parent-set), [skeleton](../glossary.md#skeleton),
[v-structure](../glossary.md#v-structure), [Markov equivalence](../glossary.md#markov-equivalence),
[CPDAG](../glossary.md#cpdag), [compelled arc](../glossary.md#compelled-arc),
[Meek rules](../glossary.md#meek-rules),
[SHD](../glossary.md#shd-structural-hamming-distance), [BIC](../glossary.md#bic).
Read [BIC](bic.md) first if "BIC" is new to you.

## 1. Plain-words definition

A network learned from data cannot always tell which way an arrow points. Often several DAGs
say exactly the same thing about which variables are independent of which. Such DAGs are
**Markov equivalent**: the data cannot separate them, and with standard tables (STD) they get
**exactly the same BIC**.

A standard result ([koller2009](../references.md#koller2009), ch. 3) says two DAGs are Markov
equivalent exactly when they have:

1. **the same skeleton**: the same pairs of nodes joined, ignoring directions; and
2. **the same v-structures**: patterns X → Z ← Y where X and Y are *not* joined (Z is a
   *collider*).

The **CPDAG** (completed partially directed acyclic graph) is one picture of a whole equivalence
class ([andersson1997](../references.md#andersson1997)). It keeps an arrow only if *every* DAG
in the class has it in the same direction; such an arrow is **compelled**. Every other edge is
drawn **undirected**, meaning "both directions occur in this class".

An arrow is compelled for one of two reasons:

- it is part of a v-structure (reversing it would destroy the v-structure); or
- reversing it would *create* a new v-structure, or a cycle. Example: if X → Z is compelled,
  Z — W is an edge, and X and W are not joined, then the edge must be Z → W, because W → Z would
  make a new v-structure X → Z ← W. This is the first of the **Meek rules**, which are applied
  after the v-structures until no more edges can be oriented.

## 2. Why it matters in this project

The exact structure (GOBNILP) and bnlearn's hill-climbing structure (hc), which the paper used,
have many arrows in opposite directions. Jirka asked (Sep 28) for a CPDAG comparison: an arrow
reversed but undirected in both CPDAGs is not a real difference, because both structures could
have used either direction at no cost. Only differences between the CPDAGs are differences in
what the models claim. The CPDAG comparison sorts every edge into "same", "reversed but
equivalent", "reversed and compelled", or "only in one model"
([report](../reports/baseline-verification.md#cpdag-comparison-2026-11-16)).

It matters again in joint scoring. Equivalent DAGs have the same BIC *for standard tables*. With
MLR or OLR this is no longer guaranteed, because the CPT type depends on which variables are the
parents ([open questions](../reports/baseline-verification.md#open-questions)).

## 3. Worked example with our data: the edge between a3 and a4

| | GOBNILP (exact) | hc (paper's structure) |
|---|---|---|
| DAG | a4 → a3, and a4 has parents {a1, a20} | a3 → a4, and a3 has no parents |
| CPDAG | **a4 → a3** (compelled) | **a3 — a4** (undirected) |

**Why undirected in hc's CPDAG?** In hc, a3 is a root and a4's only parent is a3. Nothing
collides in a4, and the nearby edges a4 — a1 and a1 — a27 are undirected too. So the chain
a3 → a4 → a1 → a27 can be flipped (or started anywhere) without creating or destroying a
v-structure, and all these DAGs have the same BIC: a3 | a4 plus a4 alone gives the same sum as
a3 alone plus a4 | a3 ([exercise 2](#6-check-your-understanding)).

**Why compelled in GOBNILP's CPDAG?** There a4 has two parents, a1 and a20, which are not joined:
**a1 → a4 ← a20 is a v-structure**, so both arrows are compelled. a1 → a4 is compelled and a1 and
a3 are not joined, so the edge a4 — a3 must leave a4: a4 → a3. Pointing into a4 instead would
make a new v-structure a1 → a4 ← a3, a different equivalence class.

**So is it a real difference?** The CPDAGs mark the edge differently, so the classes differ
here. But hc's class *contains* GOBNILP's direction. The disagreement really comes from another
edge, **a20 → a4, which only GOBNILP has**, and which creates the v-structure. That is why
`cpdag-diff.csv` has a column `compelled_in`: for a3–a4 it says `gobnilp`. Compare d1–d3:
GOBNILP has d1 → d3 and hc has d3 → d1, both compelled (`compelled_in` = `both`), so there the
models make genuinely opposite claims.

The counts behind a3 and a4 (all 1661 rows; rows = a4, columns = a3):

| a4 \ a3 | −1 | 0 | +1 |
|---|---|---|---|
| −1 | 1118 | 137 | 114 |
| 0 | 58 | 61 | 30 |
| +1 | 68 | 16 | 59 |

## 4. Where it appears in the code

- `R/compare_structures.R`: bnlearn's `cpdag()` builds each CPDAG, `classify_edges()` gives every
  edge its status and `compelled_in`, `structure_metrics()` computes `shd()`, `hamming()` and
  `compare()`, and `plot_cpdags()` draws
  `results/baseline-verification/2026-11-16-cpdag-comparison/figures/cpdag-comparison.png` (an
  arrowhead means compelled, a plain line undirected).
- The same script checks bnlearn's CPDAG of the GOBNILP network against the CPDAG GOBNILP wrote
  itself (`results/baseline/2026-09-07-structures/pdagadjmat.txt`): two independent programs
  agree.
- Walkthrough: [code-guide/structure-comparison.md](../code-guide/structure-comparison.md).

## 5. Common confusions

- **"A reversed arrow is a mistake by one method."** Not if it is undirected in both CPDAGs: both
  directions fit equally well, and the method just picked one.
- **"Undirected means unrelated."** No: directly related, but the data can't say in which
  direction.
- **"A compelled arrow is a proven cause."** No. It is compelled *within this model class and
  this data*; it is a statement about conditional independences, not real-world causation.
- **"SHD counts reversed arrows."** bnlearn's `shd()` compares the **CPDAGs** by default, so a
  reversal undirected in both counts 0, and an edge with the *same* direction in both DAGs can
  count 1 if it is compelled in one CPDAG and undirected in the other. In our data that happens
  6 times.
- **"Same skeleton means same model."** No: different v-structures mean different
  independences. `hamming()` only compares skeletons; `shd()` also sees directions.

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
5. Why is an edge "reversed but equivalent" only when it is undirected in *both* CPDAGs?

### Answers

1. Then a1 → a4 ← a20 would be a *shielded* collider, not a v-structure. Its arrows might no
   longer be compelled, and a4 → a3 might become undirected too, depending on the rest of the
   graph.
2. a3 alone plus a4 | a3 gives Σ N(a3) log(N(a3)/N) + Σ N(a3,a4) log(N(a3,a4)/N(a3)), which
   simplifies to Σ N(a3,a4) log(N(a3,a4)/N), the same as the other order. Parameters: 2 + 6 = 8
   against 6 + 2 = 8. So the BIC is the same.
3. No. With a1 and a3 not joined, a3 → a4 ← a1 would be a new v-structure, a different class. In
   hc's class the arrows run a3 → a4 → a1 or a3 ← a4 ← a1 (or a3 ← a4 → a1), never into a4 from
   both sides.
4. Yes. `shd()` compares the CPDAGs, and they mark that edge differently. This is the difference
   between the DAG-level and the CPDAG-level SHD in `structure-metrics.csv`.
5. If only one CPDAG leaves it undirected, the other compels a direction, so the classes do
   differ at this edge. Calling it "equivalent" would hide that; `compelled_in` says which side
   compels it.
