# b/: Eddy (TS 24.501, P2 branches/conditions, fix status)

Uses the shared loaders in `common/`. Run from the repo root, with the Drive folder in `data/26Fall-ProjectI/`:

```
python b/test_p2.py                     # CR2098: 5.2 UNFIXED, 5.36.3 FIXED; CR 2206862 5.4.5 (new find); CR 233975 4.4.6 b) group
python b/test_fix.py                    # 10 suspects the Drive marks as fixed: the fix step must be found
python b/p2_check.py 38.321 2506229     # P2 flags a CR introduced, fixed or not
python b/p2_check.py 24501-233975-A2-01 # branch groups a suspect's CR edited (what the LLM judges)
python b/review_p2.py list | show <n>   # hand check of the P2 finds in results/results_checks.jsonl
python b/fix_track.py 24501-250714-B2-01 [--llm]   # later changes to the suspect's clauses + CRs that made them
python b/fix_status.py [--llm]          # -> results/fix_status.csv: one fix-status row per suspect, keyed by candidate_id
python b/verify_p2.py 24501-233975-A2-01 [--prompt]
python b/run_all.py 24.501 [N]          # -> results/results_B.jsonl (mechanical only unless LLM_MODEL is set)
```

| File | What it does |
|---|---|
| `p2_check.py` | Parses `1> if` / `a) If` / `1) if` / `i) if` lines into a condition tree. Flags `else-after-ifs` (an else after two complementary ifs, 'not X' / 'X', that only excludes the second: the CR2098 shape) and `same-condition` (one if/else-if chain tests a condition twice). Lines joined by `; or` / `; and` are one condition. Finds the branch groups a CR edited. |
| `review_p2.py` | Groups the P2 finds of `results/results_checks.jsonl` by text and prints each with its branch lines, for a hand check. `results/review/p2_review_old_rule.csv` is the check of the 36 finds of the earlier rule (3 real, 33 false). |
| `verify_p2.py` | LLM P2 check (OVERLAP / GAP / OVERRIDE / NONE) on the edited groups + their parent conditions + `common.retrieve` context; quotes checked against the spec. |
| `fix_track.py` | When did the suspect's clauses change after the CR (snapshot hashes)? Which CRs went into those versions (CRDB, ranked by rare shared subject words)? Unchanged since → `UNFIXED`; changed → `CHECK`, or FIXED/PARTIAL/UNFIXED with `--llm`. |
| `fix_status.py` | Joins `fix_track` (clause changes, candidate CRs) and the `a/fix_check.py` quote test (evidence still in latest?) into one row per suspect: `fix_status`, `fix_basis`, `fixing_cr`, `fix_step`, `fixing_cr_candidates`, plus the Drive's own status. `--llm` resolves the CHECK and evidence-kept rows. |
| `crdb.py` | Streams `CRDB_20260925.xlsx` once (stdlib only) into `data/cache/crdb.jsonl`. |
| `cr_doc.py` | Paragraphs a CR edited, from the `.docx` tracked changes; used to drop other CRs' edits from a version diff. |

## Fix status (`results/fix_status.csv`, without `--llm`)
| fix_status | fix_basis | meaning | 38.321 | 24.501 | 33.501 |
|---|---|---|---|---|---|
| UNFIXED | clause-unchanged | no cited clause changed after the CR | 17 | 10 | 6 |
| UNFIXED | evidence-kept | clauses changed, every evidence quote still in latest (a fix that only adds a case keeps the old text, so `--llm` re-checks these) | 160 | 17 | 7 |
| CHECK | evidence-gone | an evidence quote disappeared later | 114 | 4 | 5 |
| CHECK | clause-changed | no verbatim quote to test, clauses changed | 27 | 91 | 0 |
| UNKNOWN | no-clause | cited clauses in no snapshot (annexes) | 0 | 1 | 11 |

On the 10 suspects the Drive marks as (partially) fixed, the right fixing CR is among the top-5 `fixing_cr_candidates`
in 5; two of them are `evidence-kept` (a partial fix that added text). So the candidates are hints for the LLM or a
reviewer, not answers, and `gone` does not mean fixed (24501-233975-A2-01: the quote went because the IE was renamed).

## Data notes found on the way
- The CRDB has **no clause column**, so "later CR touching the same clause" = snapshot diff (when) + CRDB `Version-new` (which CRs).
- The 38.321 suspect list has no `introduced_version`; `fix_track.introduced()` takes it from `cr_versions()`.
- 24.501 **v20.0.0 / v20.1.0 snapshots hold only clauses 6-8**. "Latest" for a 4.x/5.x clause is 19.8.0 (`fix_track.last_seen`).
- 100-180 CRs land in one 24.501 version, so the snapshot diff is filtered by the CR's own `.docx` (all 123 24.501 CRs are `.docx`; most 33.501 CRs are old `.doc` and are not filtered).
- 33.501 snapshots contain no annex `I.*` clauses; `33501-233444-SC-055` cannot be tracked.
- P2 flags nothing in 24.501 / 33.501: their lists put conditions in items (`b) If ... and:` / `1) the UE needs to ...`)
  and use 'otherwise' as 'none of the above', so `else-after-ifs` does not apply, and no chain repeats a condition.
  The 24.501 P2 question (gaps such as CR 233975) is left to `verify_p2.py`.
