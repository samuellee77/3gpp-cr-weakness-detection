"""Run verify on every suspect (38.321, 24.501, 33.501); append to results_A.jsonl, skipping ones already done.
Usage: python a/run_all.py [--redo-uncertain] [limit]
  --redo-uncertain  drop the UNCERTAIN rows first, so only those suspects are run again"""
import json, os, sys
from verify import cid, run, suspects

OUT = 'results/results_A.jsonl'
args = sys.argv[1:]
if '--redo-uncertain' in args:
    args.remove('--redo-uncertain')
    rows = [l for l in open(OUT) if json.loads(l)['verdict'] != 'UNCERTAIN'] if os.path.exists(OUT) else []
    open(OUT, 'w').writelines(rows)
done = {json.loads(l)['candidate_id'] for l in open(OUT)} if os.path.exists(OUT) else set()
todo = [cid(x) for _, x in suspects()]
todo = [c for c in todo if c not in done][:int(args[0]) if args else None]
for i, id_ in enumerate(todo, 1):
    try: rec = run(id_)
    except Exception as e: print(f'[{i}/{len(todo)}] {id_} ERROR {e}'); continue
    open(OUT, 'a').write(json.dumps(rec) + '\n')
    print(f"[{i}/{len(todo)}] {id_} {rec['verdict']} {rec['category']}")
