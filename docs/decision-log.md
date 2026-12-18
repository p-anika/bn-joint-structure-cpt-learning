# Decision log

The method decisions of this project: data, scoring, CPT fitting, structure learning, pruning,
and Jirka's confirmations. These are the choices the paper's Methods section rests on. For each:
what I decided, why, what else I considered, and who decided.

This log is history and is append-only: entries are never deleted, and numbers are never
reused. A replaced entry gets a **Status** line naming the entry that replaces it. Entries keep
the paths, file names and stage names of their time ("Phase 1", "step 1.5.1", `results/phase1/`);
[`repository.md`](repository.md#old-and-new-names) maps them to the current names. The project
rules file is cited by its current name, `CONTRIBUTING.md`.

The missing numbers belong to repository and process decisions (files, tools, tests, git,
documentation). They are summarized one line each in
[`repository.md`](repository.md#history-of-repository-changes); their full text is in git
(`git show 4388bb0:docs/decision-log.md`).

- **Decided by** is *Anika* or *Jirka*.
- **Backfilled** entries were written after the fact, from the old plan files (readable in git at
  commit `6a38593`).

## Method

### 2. Use BN-data.csv exactly as sent

- **Date:** Aug 5, 2026 (backfilled)
- **Decision:** Use `BN-data.csv` as sent; don't re-derive it from `preprocessed-data.csv`.
- **Why:** Jirka asked for it, so both of us work from identical data.
- **Alternatives considered:** Re-run his R conversion ourselves (kept only as an optional check, entry 13).
- **Decided by:** Jirka

### 3. Our own GOBNILP build on SCIP 10.0.3

- **Date:** Aug 2026 (backfilled)
- **Decision:** Use our own GOBNILP build (commit `5441edf`) on SCIP 10.0.3 + SoPlex 8.0.3.
- **Why:** It works once the `.bnsl` header is added, and it is the current version.
- **Alternatives considered:** Jirka's GOBNILP 1.6.3 / SCIP 3.2.1 (2016-era; hard to rebuild).
- **Decided by:** Anika

### 5. scoring2a settings: alpha 1, palim 9, prune, bic

- **Date:** Sep 6, 2026 (backfilled)
- **Decision:** scoring2a settings: alpha = 1, palim = 9, `prune`, score `bic`.
- **Why:** alpha = 1 gives the true BIC (de Campos's note `scoring-how-to-use-it.txt`). `1 9 prune 0 bic` is exactly Jirka's example `script-data24-1`. The resulting network has at most 2 parents per node, like Table 2. The paper's structure came from hc, so no scoring2a setting "from the paper" exists (entry 19). **Later approved by Jirka (Sep 28, 2026; entry 52).**
- **Alternatives considered:** Smaller palim (faster, but might cut off the optimum).
- **Decided by:** Anika; approved by Jirka Sep 28

### 6. Read parent sets from the GOBNILP console log

- **Date:** Sep 6, 2026 (backfilled)
- **Decision:** Read learned parent sets from the GOBNILP console log (`child:-{...}` lines), not from `bi.mat`.
- **Why:** This GOBNILP ignores the `adjacencymatrix` setting in `gobnilp.set`, so `bi.mat` is never written. The log lists every family unambiguously.
- **Alternatives considered:** Fix `gobnilp.set` for the new parameter names (possible later).
- **Decided by:** Anika

### 7. STD parameter count includes unobserved configurations

- **Date:** Sep 6, 2026 (backfilled)
- **Decision:** STD parameter count uses all k^n parent configurations, even unobserved ones: (k−1)·k^n.
- **Why:** Paper eq. 6; scoring2a counts the same way, so our BIC matches GOBNILP's scores.
- **Alternatives considered:** Count only observed configurations (gives different BIC numbers).
- **Decided by:** Anika (following the paper)

### 8. MLR dummy coding; OLR with raw parent values

- **Date:** Sep 6, 2026 (backfilled)
- **Decision:** MLR: dummy-code each parent, state −1 as reference. OLR: use raw parent values −1/0/1, one coefficient per parent.
- **Why:** Paper eq. 11 (MLR dummies) and eq. 16 (OLR uses parent values directly). **Still to confirm with Jirka**; it is the planned Email #3 question.
- **Alternatives considered:** Dummy-code OLR parents too (more parameters; not the paper's eq. 17 count).
- **Decided by:** Anika (following the paper)

### 9. No OLR for nodes without parents

- **Date:** Sep 6, 2026 (backfilled)
- **Decision:** No OLR for a node with 0 parents (score −∞, never chosen).
- **Why:** OLR with no parents is the same as STD/MLR; the paper only uses OLR with parents.
- **Alternatives considered:** Fit an intercept-only OLR (equals STD; adds nothing).
- **Decided by:** Anika (following the paper)

### 10. bnlearn hc with default settings and a fixed seed

- **Date:** Sep 7, 2026 (backfilled)
- **Decision:** Run bnlearn `hc(d, score = "bic")` with all other settings default, after `set.seed(1)`.
- **Why:** Matches how Jirka learned the paper's structure (entry 19). The seed makes the run repeatable.
- **Alternatives considered:** Other scores or restarts (not what the paper did).
- **Decided by:** Anika

### 11. Prototype joint scoring in Python

- **Date:** Sep 2026 (backfilled)
- **Decision:** Prototype joint scoring in Python first; C only if Python is too slow.
- **Why:** Much faster to write and debug. Already in the research plan ("C only if Python is too slow in Phase 4").
- **Alternatives considered:** Modify `scoring2a.c` directly.
- **Decided by:** Anika

### 12. Data provenance: Jirka's originals in data/raw/

- **Date:** 2026-11-15
- **Decision:** **Data provenance.** Jirka's original files go in `data/raw/` (read-only): `preprocessed-data.csv` (Jul 8: his preprocessed survey on the original 1–7 scale, all columns); `BN-data.csv` (Aug 5: the exact 44-variable data of the Kybernetika paper, made from `preprocessed-data.csv` by his R code: keep columns 29–72 = a1–a30, d1–d14; map 1–3 → −1, 4 → 0, 5–7 → +1); `data24-training-1.dat` and `data24-training-1-bic.scores` (Jul 8, "unix files.zip": his 23-variable GOBNILP test example). Everything else in `data/` (`bn-data-44.*`, `*-fixed.bnsl`, `*.jkl`, the varnames file) was made by us and goes to `data/processed/` or is regenerated.
- **Why:** Keep originals separate from anything we derive, so nothing we do can change them.
- **Alternatives considered:** Mixing raw and derived files (current state).
- **Decided by:** Anika

### 13. Check that Jirka's R conversion reproduces BN-data.csv

- **Date:** 2026-11-15
- **Decision:** Optional check in 1.5.0b: apply Jirka's R conversion to `preprocessed-data.csv` and check it reproduces `BN-data.csv` exactly. Results go to `results/`, never `data/raw/`.
- **Why:** Confirms we understand where the data came from.
- **Alternatives considered:** Skip the check.
- **Decided by:** Anika

### 15. Table 2 as a read-only reference table

- **Date:** 2026-11-15
- **Decision:** Table 2 of the Kybernetika paper (p. 411) lives in `data/reference/kybernetika-table2.csv` (columns: variable, n_parents, parents separated by ";", cpt_type) and is read-only. Anika typed it in. Folder added to the layout in 1.5.0b.
- **Why:** Step 1.5.2 compares our fitting to it node by node.
- **Alternatives considered:** Put it in `data/raw/` (it isn't a file Jirka sent).
- **Decided by:** Anika

### 19. The paper's structure came from bnlearn hc

- **Date:** Sep 28, 2026
- **Decision / fact:** The paper's structure was learned with bnlearn hc: "The model structure in the Kybernetika paper was learnt using the hc procedure from the R package bnlearn." So `scripts/bnlearn_hc.R` is the paper-matching structure, and GOBNILP gives the exact optimum. His Jul 3 email had described the paper's procedure as "first learn a BIC-optimal DAG assuming STD CPTs throughout"; we follow the later, more specific Sep 28 statement.
- **Source:** Jirka's email, Sep 28, 2026
- **Decided by:** Jirka

### 20. Figure 4 numbers are cross-validated

- **Date:** Sep 28, 2026
- **Decision / fact:** Figure 4's numbers are cross-validated: "I can confirm that the BIC, number of parameters and log-likelihood in Figure 4 come from the 10-fold cross-validation." So they can't be compared directly with our full-data BIC.
- **Source:** Jirka's email, Sep 28, 2026
- **Decided by:** Jirka

### 21. Jirka: exact GOBNILP experiments are novel

- **Date:** Sep 28, 2026
- **Decision / fact:** Jirka called our exact GOBNILP experiments "novel and valuable". Recorded because the research plan relies on it when deciding when to ask about a paper.
- **Source:** Jirka's email, Sep 28, 2026
- **Decided by:** Jirka

### 45. Jirka's R conversion code kept verbatim

- **Date:** 2026-11-15
- **Decision:** `R/convert_jirka_aug5.R` holds Jirka's Aug 5 conversion code **verbatim** (given by Anika from the email), replacing a reconstruction from its description. Its output goes to the git-ignored `scratch/provenance/` (a regenerated data copy is never committed, CONTRIBUTING.md); `results/data-provenance/README.md` records the matching SHA-256. Still, all analysis uses `BN-data.csv` directly (entry 2).
- **Why:** Provenance with his exact code, not our paraphrase.
- **Alternatives considered:** Keep the reconstruction.
- **Decided by:** Anika

### 52. Jirka approves the scoring2a settings

- **Date:** Sep 28, 2026 (recorded 2026-11-15)
- **Decision / fact:** **scoring2a settings approved.** "You used alpha = 1, palim = 9, prune and BIC, which is OK; the only parameter that could be different is palim, the maximal number of parents." With STD there will in practice never be more than nine parents, and a large palim is slow, "therefore, it is OK to keep it as it is." **Warning, relevant to Phase 2:** structure learning based on OLR or MLR "will have to consider more parents than with the STD option", so palim = 9 is not automatically safe for joint scoring. Updates entry 5.
- **Source:** Jirka's email, Sep 28, 2026
- **Decided by:** Jirka

### 53. a1–a30 and d1–d14 form one variable set

- **Date:** Jul 29, 2026 (recorded 2026-11-15)
- **Decision / fact:** **a1–a30 and d1–d14 form one combined variable set** for structure search: "We did the same in our experiments. In this way we give the BN learning algorithm freedom to group the studied variables." No restrictions between the groups are imposed (none are in our code).
- **Source:** Jirka's email, Jul 29, 2026
- **Decided by:** Jirka

### 55. CPT-type tie rule

- **Date:** 2026-11-16
- **Decision:** **CPT-type tie rule:** BICs within 1e-6 (absolute) of the best are tied; ties go to STD, then OLR, then MLR (`config.TIE_TOLERANCE`, `config.TIE_ORDER`, `cpt_scores.pick_winner`). Replaces the Phase 1 rule (plain `max`, exact ties to STD, MLR, OLR).
- **Why:** With 0–1 parents MLR and STD are the same model (explainer 04); their BICs differ by ~1e-13 of rounding, which decided six nodes in Phase 1. Real differences in our data are ≥ 0.17, so 1e-6 separates noise from signal safely. Simplest type first.
- **Alternatives considered:** Rounding scores before comparing (can still split near-equal numbers); a relative tolerance (unnecessary at these magnitudes).
- **Decided by:** Anika (project conventions, research plan)

### 56. Convergence check of MLR and OLR fits

- **Date:** 2026-11-16
- **Decision:** **Convergence check:** every MLR and OLR fit records statsmodels' `mle_retvals["converged"]`; the output CSV gets columns `mlr_converged`, `olr_converged` (empty = not fitted) and `parents`; `fit_cpt_types.py` prints counts and every non-converged fit; a test fails if any fit on either structure stops converging. A fit that raises an error counts as not converged (BIC −∞).
- **Why:** A fit stopped early has a too-low log-likelihood, so its BIC and the winner would be unreliable. Keeping the flag next to the number makes it impossible to miss. `parents` lets the CSV be compared with Table 2 and later with other structures.
- **Alternatives considered:** Print a warning only; raise the iteration limit blindly.
- **Decided by:** Anika (research plan)

### 58. Regression tests rewritten for the tie rule

- **Date:** 2026-11-16
- **Status:** Superseded in part by entry 64 (the reported CSV is now read from git).
- **Decision:** **Regression tests rewritten** for the intended rule change. Was: the new code's CSV byte-identical to `results/phase1/cpt-type-summary.csv`, plus a test asserting the no-tolerance bug. Now: (a) the three BIC columns equal the Phase 1 CSV exactly; (b) exactly the six nodes a13, a15, d6, d11, d12, d13 change, all MLR → STD; (c) split 16/24/4; (d) all fits converged; (e) the 1.5.1 and 1.5.2 CSVs are reproduced byte for byte; (f) the hc result matches Table 2 on all 44 nodes. The bug test was replaced by tie-rule tests, as its docstring planned.
- **Why:** The old byte-for-byte test *had* to fail once the winner rule changed on purpose. The new tests are stricter about what may change: the scores stay pinned to the reported numbers, and the winner changes are pinned to exactly the expected six. Not a weakening.
- **Alternatives considered:** Delete the regression test (forbidden); compare the new CSV only with itself (would no longer pin the reported scores).
- **Decided by:** Anika

### 69. Edge statuses for the CPDAG comparison

- **Date:** 2026-11-16
- **Decision:** For step 1.5.3, every pair of nodes joined in either DAG gets one status: *same* (same direction in both DAGs); *reversed-equivalent* (opposite directions, undirected in **both** CPDAGs); *reversed-compelled* (opposite directions, direction fixed in **at least one** CPDAG); *only-gobnilp*; *only-hc*. A column `compelled_in` (both / gobnilp / hc) says which CPDAG fixes a reversed edge, and `cpdag_same` whether the CPDAGs mark the edge identically. SHD is quoted on CPDAGs (bnlearn's default), with the DAG-level value alongside.
- **Why:** These are the five statuses in the research plan and Anika's prompt. On our data no edge is reversed-equivalent, and the 15 compelled reversals are of two kinds: 11 fixed in opposite directions by both classes, 4 fixed by one class while the other allows both. `compelled_in` keeps that difference visible without changing the requested categories.
- **Alternatives considered:** "reversed-compelled" only when compelled in both CPDAGs (would leave 4 edges with no status); a sixth status "reversed, compelled in one" (more categories than asked for; the column carries the same information).
- **Decided by:** Anika

### 70. Two-stage BIC and the three-way BIC cross-check

- **Date:** 2026-11-16
- **Decision:** The two-stage BIC of a structure is the sum over nodes of the BIC of the type chosen by the tie rule (decision 55); the table-only BIC is the sum of the STD BICs. The table-only BIC of every family is cross-checked between our Python, bnlearn `score(type = "bic", by.node = TRUE)`, and scoring2a's score file. `compare_bic.py` stops with an error if GOBNILP's table-only BIC is below hc's.
- **Why:** The plan asks for bnlearn as the table-only reference. Per family, not only per network, so a difference could be traced to one node. scoring2a is what GOBNILP actually optimized, so it is the most relevant third opinion; its 6-decimal output limits agreement to about 5e-7 per family.
- **Alternatives considered:** Two-stage = sum of the maximum BIC per node (differs by at most 1e-6 per node; the winner column is what the model actually uses); comparing totals only.
- **Decided by:** Anika
