# Project tracker

Team: **Sam** (samuellee77) · **Eddy** (seochh0507). Honglin dropped the course; his `a/` code is now Sam's.
Tick a box (`- [x]`) when done and add the PR or commit link. Details: `PLAN.md`, `docs/retrieval_design.md`.

Weeks (assumed): **W7** Nov 9–15 · **W8** Nov 16–22 · **W9** Nov 23–29 (Thanksgiving Nov 26).

## Ownership

| Area | Sam | Eddy |
|---|---|---|
| Specs (domain) | 38.321, 33.501 | 24.501 |
| Repo, `common/`, retrieval | ✔ | |
| LLM verify + full run (`a/`) | ✔ | |
| P1 (`a/p1_check.py`), P3 (`c/`) | ✔ | |
| P2 (`b/p2_check.py`, `b/verify_p2.py`) | | ✔ |
| Fix status (`a/fix_check.py` + `b/fix_track.py`) | | ✔ |
| Manual check (W8) | ~60% (38.321) | ~40% (24.501, 33.501) |
| W9 | Decision tree, results tables and figures | Slide deck, impact case studies |

---

## W7: get results for every candidate

### Setup and admin
- [x] Duplicate repo to `samuellee77/3gpp-cr-weakness-detection`, `main` = old `dev` — **Sam**
- [ ] Invite Eddy as collaborator — **Sam**
- [ ] Eddy repoints his clone (`git remote set-url origin …`) — **Eddy**
- [ ] Ask Honglin for `results_A_noretrieval.jsonl` and how he ran the API — **Sam**
- [ ] Email instructor: team change, scope for 2 people, missing 38.331 / 38.304 / 23.501 text — **Sam**
- [ ] Weekly progress email (W7) — **Sam**
- [ ] Get a working API key / budget, set `ANTHROPIC_API_KEY` and `LLM_MODEL` — **Sam**

### Pipeline
- [ ] Smoke test `python a/run_all.py 5`; check the 5 records look right — **Sam**
- [ ] One combined results file (A + B outputs, same fields) and `report.py` reads it — **Sam**
- [ ] **Full LLM run on all 470 suspects with retrieval** — **Sam**
- [ ] `python a/p1_check.py all` finds included as `NEW_P1` rows (R2-2206790 etc.) — **Sam**
- [ ] P3 finds added as rows (CR1171) — **Sam**
- [ ] P2 run on all CRs of all 3 specs, finds added to the results — **Eddy**
- [ ] One fix-status column: FIXED / PARTIAL / UNFIXED + fixing CR (combine `fix_check` + `fix_track`) — **Eddy**
- [ ] `report.md` regenerated: counts by spec, verdict, category, tier, fix status — **Sam**

### W3 insight doc (late, keep it short)
- [ ] 38.321 cases: CR1171, R2-2208966, CR1695, R2-2005797 — logic chain + how our tools find them — **Sam**
- [ ] CR2098, 24.501 233975 — **Eddy**
- [ ] eRedCap + UAV (38.331): note as not reproducible without 38.331 text — **Eddy**

---

## W8: manual check and impact

- [ ] Agree on the check sheet (verdict, category, tier, fix, one-line impact scenario, checker) — **Both**
- [ ] Check all REAL rows, tier 1 first — 38.321 **Sam** / 24.501 + 33.501 **Eddy**
- [ ] Check all UNCERTAIN rows — split as above
- [ ] Check all fix-status `gone` / `CHECK` rows, name the fixing CR — **Eddy**
- [ ] Check all new finds (NEW_P1, P2, P3) against the CR document — **Sam**
- [ ] ~10% overlap: each re-checks a sample of the other's rows; record agreement rate — **Both**
- [ ] Re-run the LLM only on rows the check found wrong — **Sam**
- [ ] Weekly progress email (W8) + meeting with instructor — **Eddy**
- [ ] *(optional)* P3 timer checks (started but never stopped, etc.) — **Sam**

---

## W9: decision tree and presentation

- [ ] Final decision tree (A1 / A2 / B1 / B2 → introduced by CR? → fixed later?) — **Sam**
- [ ] Results tables and figures from the final results — **Sam**
- [ ] 3–4 impact case studies (CR1171, R2-2206790, best 24.501 case, best 33.501 case) — **Eddy**
- [ ] Slide deck: problem, method (retrieval + P1/P2/P3 + LLM), results, limitations — **Eddy**
- [ ] Limitations slide: no 38.331 text, 24.501 v20 partial, missing annexes — **Eddy**
- [ ] Rehearse — **Both**
- [ ] Weekly progress email (W9) — **Sam**

---

## Cut / postponed (only if time is left)

- Retrieval v1 extras: `focus`, keyword ranking, embeddings, scoring script
- Multi-round LLM search (only for UNCERTAIN rows)
- Cross-spec checks (depends on the instructor's answer)

## Open questions

| Question | Asked | Answer |
|---|---|---|
| Can we get 38.331 / 38.304 / 23.501 text, or is cross-spec out of scope? | | |
| Can the scope shrink now that the team is 2 people? | | |
| How to attribute edits when several CRs land in one version? | | |
