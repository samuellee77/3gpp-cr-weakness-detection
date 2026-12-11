"""Run B's pipeline on every suspect of one spec; append to results_B.jsonl, skipping ones already done.
Each record is in the group output format; without LLM_MODEL set, only the mechanical parts are filled
(fix_status from the snapshot history, P2 groups/flags) and verdict stays UNCERTAIN.
Usage: python b/run_all.py [spec, default 24.501] [limit]"""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from common.data import load_suspects
import fix_track, verify_p2
from p2_check import changed_groups
from fix_track import clauses_of

OUT = 'results/results_B.jsonl'
spec = sys.argv[1] if len(sys.argv) > 1 else '24.501'
llm = bool(os.environ.get('LLM_MODEL'))
done = {json.loads(l)['candidate_id'] for l in open(OUT)} if os.path.exists(OUT) else set()
todo = [s for s in load_suspects(spec) if s['id'] not in done][:int(sys.argv[2]) if len(sys.argv) > 2 else None]


def record(s):
    p2 = verify_p2.run(s['id']) if llm else None
    fix = fix_track.run(s['id'], llm=llm and (p2 or {}).get('verdict') != 'FALSE_POSITIVE')
    return {'candidate_id': s['id'], 'spec': spec,
            'verdict': (p2 or {}).get('verdict', 'UNCERTAIN'),
            'category': (p2 or {}).get('category', s['category']),
            'p2_issue': (p2 or {}).get('p2_issue', 'N/A' if p2 is None and llm else ''),
            'p2_groups': len(changed_groups(spec, s['cr_id'], clauses_of(s))),
            'evidence': (p2 or {}).get('evidence', []),
            'reason': (p2 or {}).get('reason', ''),
            'fix_status': fix['fix_status'], 'fixing_cr': fix.get('fixing_cr', ''),
            'impact_tier': (p2 or {}).get('impact_tier'),
            'reviewer': 'B'}


for i, s in enumerate(todo, 1):
    try: rec = record(s)
    except Exception as e: print(f'[{i}/{len(todo)}] {s["id"]} ERROR {e}'); continue
    open(OUT, 'a').write(json.dumps(rec) + '\n')
    print(f"[{i}/{len(todo)}] {s['id']} {rec['verdict']} {rec['category']} p2={rec['p2_issue'] or rec['p2_groups']} fix={rec['fix_status']}")
