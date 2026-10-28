"""Run verify on every 38.321 suspect; append to results_A.jsonl, skipping ones already done.
Usage: python a/run_all.py [limit]"""
import json, os, sys
from verify import W, run

OUT = 'results_A.jsonl'
done = {json.loads(l)['candidate_id'] for l in open(OUT)} if os.path.exists(OUT) else set()
todo = [f"{x['task_id']}/{x['local_id']}" for x in json.load(open(W))]
todo = [c for c in todo if c not in done][:int(sys.argv[1]) if len(sys.argv) > 1 else None]
for i, cid in enumerate(todo, 1):
    try: rec = run(cid)
    except Exception as e: print(f'[{i}/{len(todo)}] {cid} ERROR {e}'); continue
    open(OUT, 'a').write(json.dumps(rec) + '\n')
    print(f"[{i}/{len(todo)}] {cid} {rec['verdict']} {rec['category']}")
