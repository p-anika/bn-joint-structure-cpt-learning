# docs/reading-notes/

One page per paper: the problem, the key result in plain words, and exactly what our project
reuses or extends. Each note is named by the paper's key in [`../references.md`](../references.md),
which holds the full citation. Notes were written by Claude from the PDFs in `papers/`
(2026-11-16); anything not checked in the PDF says so. Worth a skim by Anika before a note is
used for the paper.

| File | Paper | Why it matters here |
|---|---|---|
| [`vomlel2026.md`](vomlel2026.md) | Vomlel, Kybernetika 2026 | The baseline: the data, the three CPT types, the two-stage method; names joint learning as future work |
| [`vomlel2023.md`](vomlel2023.md) | Vomlel, Kratochvíl & Kratochvíl, IJAR 2023 | Algorithm 2 (joint scoring template); Sec. 5 (failed pruning attempts, the open problem) |
| [`decampos2018.md`](decampos2018.md) | de Campos et al., Artificial Intelligence 2018 | Entropy-based pruning for BIC with standard tables |
| [`decampos2011.md`](decampos2011.md) | de Campos & Ji, JMLR 2011 | The classic BIC bound (Theorem 4) that scoring2a implements |

**Not written yet, because there is no local PDF to read:** the GOBNILP papers
([cussens2011](../references.md#cussens2011), [cussens2017](../references.md#cussens2017)), the
origin of its cluster constraints ([jaakkola2010](../references.md#jaakkola2010)), and the
background references for CPDAGs and SHD ([koller2009](../references.md#koller2009),
[andersson1997](../references.md#andersson1997),
[tsamardinos2006](../references.md#tsamardinos2006)). Notes are written only from the paper
itself. To add one, put the PDF in `papers/` and ask for the note. The GOBNILP papers come first,
because Phase 2 relies on GOBNILP most.
