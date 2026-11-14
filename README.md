# CS211-GroupProject

Unzip the Drive folder into `data/` (gitignored; a symlink works). Plan and status: `PLAN.md`, then from the repo root:

```
pip install -r requirements.txt
python a/p1_check.py 2208966        # P1: field/range conflicts a CR introduced, fixed or not (or: all)
python a/test_p1.py                 # sanity test on the confirmed weaknesses
python c/p3_check.py 2204250        # P3: paired cancellation rules listing different MAC CEs
python c/test_p3.py                 # sanity test on CR1171 (BSR vs SR cancellation)
python -m common.retrieve 2204250   # shared retrieval: passages related to a CR (docs/retrieval_design.md)
python tests/test_retrieve.py       # retrieval gold test on the confirmed weaknesses
cp .env.example .env                # then put your API key and model in .env (gitignored)
python a/verify.py 2208966__c1/W1   # LLM verdict + quote check for one suspect
python a/run_all.py 5               # all suspects, 3 specs (or first N) -> results_A.jsonl
python a/fix_check.py               # evidence still in latest spec? -> fix_check.csv
python a/report.py                  # -> report.md
```
