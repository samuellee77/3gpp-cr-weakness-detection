# b/: Person B (TS 24.501, P2 branches/conditions, fix tracking)

Uses the shared loaders in `common/` (on `origin/sam`). Run from the repo root, with the Drive folder in `data/`:

```
python b/test_p2.py                     # CR2098: 5.2 INTRODUCED+UNFIXED, 5.36.3 INTRODUCED+FIXED; CR 233975 4.4.6 b) group
python b/test_fix.py                    # 10 suspects the Drive marks as fixed: the fix step must be found
python b/p2_check.py 38.321 2506229     # P2 flags a CR introduced, fixed or not
python b/p2_check.py 24501-233975-A2-01 # branch groups a suspect's CR edited (what the LLM judges)
python b/fix_track.py 24501-250714-B2-01 [--llm]   # later changes to the suspect's clauses + CRs that made them
python b/verify_p2.py 24501-233975-A2-01 [--prompt]
python b/run_all.py 24.501 [N]          # -> results_B.jsonl (mechanical only unless LLM_MODEL is set)
```

| File | What it does |
|---|---|
| `p2_check.py` | Parses `1> if` / `a) If` / `1) if` / `i) if` lines into a condition tree. Flags `else-after-ifs` (an else that only excludes the last of two near-identical ifs, the CR2098 shape) and `same-condition`. Finds the branch groups a CR edited. |
| `verify_p2.py` | LLM P2 check (OVERLAP / GAP / OVERRIDE / NONE) on the edited groups + their parent conditions + `common.retrieve` context; quotes checked against the spec. |
| `fix_track.py` | When did the suspect's clauses change after the CR (snapshot hashes)? Which CRs went into those versions (CRDB, ranked by rare shared subject words)? Unchanged since → `UNFIXED`; changed → `CHECK`, or FIXED/PARTIAL/UNFIXED with `--llm`. |
| `crdb.py` | Streams `CRDB_20260925.xlsx` once (stdlib only) into `data/cache/crdb.jsonl`. |
| `cr_doc.py` | Paragraphs a CR edited, from the `.docx` tracked changes; used to drop other CRs' edits from a version diff. |

## Data notes found on the way
- The CRDB has **no clause column**, so "later CR touching the same clause" = snapshot diff (when) + CRDB `Version-new` (which CRs).
- 24.501 **v20.0.0 / v20.1.0 snapshots hold only clauses 6-8**. "Latest" for a 4.x/5.x clause is 19.8.0 (`fix_track.last_seen`).
- 100-180 CRs land in one 24.501 version, so the snapshot diff is filtered by the CR's own `.docx` (all 123 24.501 CRs are `.docx`; most 33.501 CRs are old `.doc` and are not filtered).
- 33.501 snapshots contain no annex `I.*` clauses; `33501-233444-SC-055` cannot be tracked.
- The eRedCap case (CR4729) is TS 38.331, which has no snapshots in the Drive, so it is not in `test_p2.py`.

Add `results_B.jsonl` to `.gitignore` next to `results_A.jsonl`.
