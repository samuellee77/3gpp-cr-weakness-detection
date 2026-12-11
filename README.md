# Weakness Detection in 3GPP Change Requests

A pipeline that finds weaknesses that 3GPP change requests (CRs) introduced into three 5G specifications, and checks whether a later CR ever fixed them:

- **TS 38.321** (MAC), **TS 24.501** (NAS), **TS 33.501** (security).
- For each of the 470 candidate weaknesses it decides whether the weakness is real and introduced by the CR. It then assigns a category and an impact tier, and records whether the weakness is still in the latest spec version.
- An LLM judges each candidate, with retrieved context from the rest of the spec. Three deterministic checkers (P1 to P3) look for specific conflict patterns. A manual check reviews a sample of the verdicts.

Course project for CS211 (Fall 2026) by Samuel Lee and Chonghyun Seo.

## Results

Full tables are in [`results/final/results.md`](results/final/results.md). Unique REAL weaknesses after the manual check (duplicates counted once):

| spec | tier 1 (security) | tier 2 (service) | tier 3 (efficiency) | total | still unfixed |
|---|---|---|---|---|---|
| 38.321 | 0 | 110 | 152 | 262 | 254 |
| 24.501 | 2 | 76 | 31 | 109 | 103 |
| 33.501 | 4 | 10 | 10 | 24 | 20 |
| all | 6 | 196 | 193 | 395 | 377 |

Each weakness is classified with this decision tree, stopping at the first "yes" (the same tree is in the LLM prompt):

```
Q1  Do two explicit statements contradict each other?        yes -> A1 conflicting requirements
Q2  Is a case missing, or can the text be read two ways?      yes -> A2 missing / ambiguous
Q3  Is the procedure clear but a step cannot be carried out?  yes -> B1 infeasible execution
Q4  Does it run but break another rule or requirement?        yes -> B2 incorrect behavior
none                                                          -> FALSE_POSITIVE
```

Impact tiers: 1 a security guarantee fails, 2 a service fails or recovery is blocked, 3 wasted resources, energy or latency.

## Repository layout

| Path | Contents |
|---|---|
| `common/` | Shared code: spec and CR loaders (`data.py`), passage retrieval (`retrieve.py`, `passages.py`, `xref.py`), LLM client (`llm.py`) |
| `a/` | LLM verification of each candidate (`verify.py`, `run_all.py`), P1 field and range conflict checker, quote-based fix check, `report.py` |
| `b/` | P2 branch and condition checker, fix tracking through later CRs (`fix_track.py`, `fix_status.py`); see [`b/README.md`](b/README.md) |
| `c/` | P3 checker: paired cancellation rules that list different MAC CEs |
| `tools/` | Runs all checkers, takes the majority vote over LLM runs, combines everything, builds the final tables and figures, downloads spec versions |
| `tests/` | Retrieval test on the known weaknesses |
| `results/` | All results (see below) |
| `docs/` | Retrieval design and weekly notes |

### `results/`

| File | What it is |
|---|---|
| `final/results.md`, `final/results_final.csv`, `final/*.svg` | Final tables, one row per finding, and figures (`tools/final.py`) |
| `results_combined.csv` / `.jsonl` | Every candidate and checker find with verdict, category, tier and fix status (`tools/combine.py`) |
| `results_A_run1.jsonl` … `results_A_run3.jsonl` | The 3 raw LLM runs over all candidates |
| `results_final.jsonl` | Majority verdict over the 3 LLM runs (`tools/vote.py`) |
| `results_checks.jsonl` | P1, P2 and P3 finds, tied to the CR that introduced them (`tools/run_checks.py`) |
| `fix_status.csv`, `fix_check.csv` | Fix status per candidate and the quote-based fix check |
| `report.md` | Generated summary of the LLM verdicts (`a/report.py`) |
| `review/` | Manual checks: reviewed rows, seeded samples and overlap checks |

## Running it

The input data (spec snapshots, CR documents, candidate lists) was provided by the course and is not included. Put it in `data/26Fall-ProjectI/` (a symlink works). Run everything from the repository root:

```bash
pip install -r requirements.txt
cp .env.example .env        # add an Anthropic API key and model, needed only for LLM steps
```

```bash
python a/test_p1.py         # P1 finds the known 38.321 weaknesses
python c/test_p3.py         # P3 finds CR1171 (BSR vs SR cancellation)
python b/test_p2.py         # P2 on the known 24.501 cases
python tests/test_retrieve.py
```

Pipeline, in order:

```bash
python tools/run_checks.py                  # P1 / P2 / P3 -> results/results_checks.jsonl
python a/run_all.py                         # LLM verdict per candidate -> results/results_A.jsonl (resumable, uses the API; one run)
python tools/vote.py results/results_A_run1.jsonl results/results_A_run2.jsonl results/results_A_run3.jsonl -o results/results_final.jsonl
python b/fix_status.py                      # -> results/fix_status.csv
python tools/combine.py                     # -> results/results_combined.{jsonl,csv}
python tools/final.py                       # -> results/final/
```

`tools/combine.py` and `tools/final.py` need only the files in `results/`, so the final tables can be rebuilt without the course data or an API key.
