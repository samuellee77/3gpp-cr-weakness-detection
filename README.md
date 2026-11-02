# CS211-GroupProject

Unzip the Drive folder into `data/` (gitignored; a symlink works). Plan and status: `PLAN.md`, then from the repo root:

```
pip install -r requirements.txt
python a/p1_check.py 2208966        # P1: field/range conflicts a CR introduced, fixed or not (or: all)
python a/test_p1.py                 # sanity test on the confirmed weaknesses
export ANTHROPIC_API_KEY=... LLM_MODEL=...
python a/verify.py 2208966__c1/W1   # LLM verdict + quote check for one suspect
python a/run_all.py 5               # all suspects, 3 specs (or first N) -> results_A.jsonl
python a/fix_check.py               # evidence still in latest spec? -> fix_check.csv
python a/report.py                  # -> report.md
```
