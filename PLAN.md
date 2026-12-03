# Project I — Weakness Detection in 3GPP CRs: plan

Source: `data/26Fall-ProjectI/projectI.pptx` (data unzipped to `/mnt/win/linux_data/26Fall-ProjectI_extract`, linked as `data/`).

## What we must deliver
For every candidate CR weakness (470 suspects: 38.321 = 318, 24.501 = 123, 33.501 = 29):
1. **Real or not?** Only weaknesses *introduced by the CR*, judged on the spec version right after the CR.
2. **Category** (decision tree below): A1 / A2 / B1 / B2.
3. **Impact tier**: 1 security guarantee fails, 2 service fails / recovery blocked, 3 wasted resources, energy, latency.
4. **Fix status**: fixed by a later CR, or still in the latest spec.
5. Weekly email to the instructor, meeting every 2 weeks, final presentation.

## Roadmap (from the slides) and status
| Week | Task | Status |
|---|---|---|
| W3 | Retrospect known weaknesses, write the logic chain | slides 4–12 already give it; `test_p1.py` reproduces 2 of them |
| W4–6 | Methods: deterministic scripts for basics, LLM for semantics | `p1_check.py` (P1 deterministic), `verify.py` (LLM + quote check), `fix_check.py` (deterministic fix status) |
| W7 | Run on all candidates | `run_all.py` over all 3 specs. Needs an API key |
| W8 | Manual check, infer impact | review `REAL` rows in `report.md` |
| W9 | Classify with a decision tree, presentation | tree below, counts in `report.md` |

## Decision tree (same as in the LLM prompt)
```
Q1  Do two explicit statements contradict each other?            yes -> A1 conflicting requirements
Q2  Is a case missing, or can the text be read two ways?          yes -> A2 missing / ambiguous
Q3  Is the procedure clear but a step cannot be carried out?      yes -> B1 infeasible execution
Q4  Does it run but break another rule or requirement?            yes -> B2 incorrect behavior
none                                                              -> FALSE_POSITIVE
Impact: security fails -> 1; service fails or recovery blocked -> 2; else -> 3
```

## Pipeline
1. `python a/test_p1.py`: sanity check, P1 must find CR 2208966 and CR 2314030.
2. `python a/p1_check.py all`: P1 field/range conflicts for every 38.321 CR.
3. `python a/fix_check.py`: checks whether each suspect's verbatim evidence quotes are still in the latest version and writes `fix_check.csv` (`kept` = likely unfixed, `gone` = check for a fix).
4. `python a/run_all.py`: LLM verdict for every suspect, written to `results_A.jsonl` (resumable).
5. `python a/report.py`: writes `report.md` with counts by spec, verdict, category and tier, plus the list of REAL weaknesses.

## Done so far (branch `honglin`)
- All 3 specs: `verify.py`, `run_all.py` and `fix_check.py` handle 38.321, 24.501 and 33.501 (470 suspects). A mocked end-to-end run works for both formats.
- **Fix check, all 470** (`fix_check.csv`): 203 `kept` (evidence text still in latest, so likely unfixed), 129 `gone` (text changed later, check for a fix), 138 `no_quote` (98 of them in 24.501, whose evidence is paraphrased).
- **P1 batch, all 38.321 CRs** (`python a/p1_check.py all`), findings attributed only to CRs that touched the clause:

| CR | Conflict | Verdict (manual) |
|---|---|---|
| R2-2208966 | "Cell info IDij" 14 bits in 6.1.3.62 vs 15 bits in 6.1.3.61 | REAL, known (slide 10) |
| R2-2005797 | "Resource IDi" 7 bits in 6.1.3.17 vs 8 bits in 6.1.3.26/29 | REAL, known (slide 9) |
| R2-2314017/2314030/2314040 (v18.0.0) | 6.2.4 text says LCID 21-36, table says 23-38 | REAL, known (slide 6, CR1695) |
| R2-2206791 (first listed as R2-2206790) | "IAB-MT Resource set IDi" 4 bits in 6.1.3.64 vs 8 bits in 6.1.3.62/63 | UNCERTAIN after the W8 check: the 4-bit length looks deliberate, but 6.1.3.64 never says what the value identifies. Same field as suspect 2206791__c2/W2, also UNCERTAIN. Still in 19.3.0 |
| R2-2002405/2002413 | "Timing Advance Command" 6 bits (6.1.3.4) vs 12 bits (6.1.3.4a) | FALSE POSITIVE: two different MAC CEs |

## Data caveats (handled in code, mention in the report)
- 2 CRs (R2-2203553, R2-2314028) are missing from `cr_clause_changes.jsonl`. Their versions come from `CRDB_20260925.xlsx`.
- The 24.501 v20.0.0/v20.1.0 docx holds only clauses 6+. Clauses 1–5 are taken from v19.8.0. To fix this properly, download part 1 of 24.501 v20.
- The snapshots have no annex subclauses (33.501 annexes I, X, S, T, Y, ...; 24.501 annex D) and miss letter-suffixed clauses (e.g. 5.5.1.3.6B). Code falls back to the parent clause. About 16 suspects end as UNCERTAIN and need a manual check.

## Update after merging sam + eddy (branch `dev`)
- `a/` now reads data through `common/data.py` (Sam). `p1_check.py` keeps `snap` / `cr_versions` / `latest` as thin wrappers because `c/p3_check.py` imports them. The 2 missing CRs moved into `common/data.py`.
- `verify.py` adds the top 15 `retrieve()` passages from other clauses to the prompt (`<related>`). The query is the CR's edits in the cited clauses, or else the suspect's own text. 391 of 470 suspects get related passages.
- `p1_check.py all` writes its finds into `results_A.jsonl` as `NEW_P1` rows, and `report.md` lists them.
- The first LLM run (226 suspects, no retrieval) is kept in `results_A_noretrieval.jsonl`, about half FALSE_POSITIVE. Rerun with retrieval before using verdicts.
- Fix status: use Eddy's `b/fix_track.py` to find the fixing CR. `fix_check.py` stays as a quick filter.

## What you do next
1. `export ANTHROPIC_API_KEY=... LLM_MODEL=claude-opus-5-5`, then `python a/run_all.py 5` (smoke test) and `python a/run_all.py` (all 470; resumable, cost about 470 calls of 5–50k tokens).
2. `python a/report.py`, then open `report.md`.
3. W8: hand-check every REAL (tier 1 first), every UNCERTAIN, and every `gone` row (look for the fixing CR in `cr_clause_changes.jsonl` / CRDB).
4. Done: the 6.1.3.64 finding is tied to R2-2206791 and left UNCERTAIN (review_sam.csv); not used as a case study.
5. W9: build slides from `report.md` (decision tree above + counts + top examples). Send the weekly progress email.
