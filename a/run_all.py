"""Run verify on every suspect (38.321, 24.501, 33.501); append to results_A.jsonl, skipping ones already done.
Usage: python a/run_all.py [limit]"""
import json, os, sys
from verify import cid, run, suspects

OUT = 'results_A.jsonl'
done = {json.loads(l)['candidate_id'] for l in open(OUT)} if os.path.exists(OUT) else set()
todo = [cid(x) for _, x in suspects()]
todo = [c for c in todo if c not in done][:int(sys.argv[1]) if len(sys.argv) > 1 else None]
for i, cid in enumerate(todo, 1):
    try: rec = run(cid)
    except Exception as e: print(f'[{i}/{len(todo)}] {cid} ERROR {e}'); continue
    open(OUT, 'a').write(json.dumps(rec) + '\n')
    print(f"[{i}/{len(todo)}] {cid} {rec['verdict']} {rec['category']}")
