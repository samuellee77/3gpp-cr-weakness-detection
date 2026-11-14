"""Compare two LLM runs: how verdicts moved from one results file to the other, per spec.
Usage: python tools/compare_runs.py results_A_run1.jsonl results_A.jsonl"""
import collections, json, sys

old, new = ({r['candidate_id']: r for r in map(json.loads, open(p)) if r['verdict'] != 'NEW_P1'} for p in sys.argv[1:3])
both = old.keys() & new.keys()
print(f'{len(both)} suspects in both runs ({len(old)} / {len(new)})')
for spec in sorted({old[i]['spec'] for i in both}):
    ids = [i for i in both if old[i]['spec'] == spec]
    moves = collections.Counter((old[i]['verdict'], new[i]['verdict']) for i in ids)
    same = sum(n for (a, b), n in moves.items() if a == b)
    print(f'\n{spec}: {len(ids)} suspects, {same} unchanged ({100 * same // len(ids)}%)')
    for (a, b), n in sorted(moves.items(), key=lambda m: -m[1]):
        if a != b: print(f'  {a:>22} -> {b:<22} {n}')
    for k in ('checker_finds', 'xref_clauses'):  # what the new run had that the old one did not
        has = [i for i in ids if new[i].get(k)]
        if has: print(f'  with {k}: {len(has)}, verdict changed for {sum(old[i]["verdict"] != new[i]["verdict"] for i in has)}')
