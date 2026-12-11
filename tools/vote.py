"""Majority verdict over several LLM runs: one record per suspect, from the latest run that gave the majority verdict.
A suspect with no majority (every run different) becomes UNCERTAIN and goes to the manual check.
Adds 'votes' (one verdict per run, in the order given) and 'agreement' ('3/3', '2/3', 'split').
Usage: python tools/vote.py results_A_run1.jsonl results_A_run2.jsonl results_A.jsonl [-o results_final.jsonl]"""
import collections, json, sys

args = sys.argv[1:]
out = args.pop(args.index('-o') + 1) if '-o' in args else 'results/results_final.jsonl'
args = [a for a in args if a != '-o']
runs = [{r['candidate_id']: r for r in map(json.loads, open(p)) if r['verdict'] != 'NEW_P1'} for p in args]
ids = [i for i in runs[-1] if all(i in r for r in runs)]
final = []
for i in ids:
    votes = [r[i]['verdict'] for r in runs]
    top, n = collections.Counter(votes).most_common(1)[0]
    if n * 2 > len(votes): rec = dict(next(r[i] for r in reversed(runs) if r[i]['verdict'] == top))
    else: rec = dict(runs[-1][i], verdict='UNCERTAIN')
    rec['votes'], rec['agreement'] = votes, f'{n}/{len(votes)}' if n * 2 > len(votes) else 'split'
    final.append(rec)
with open(out, 'w') as f: f.writelines(json.dumps(r) + '\n' for r in final)
print(f'{len(final)} suspects ({len(runs)} runs) -> {out}')
print('agreement:', dict(collections.Counter(r['agreement'] for r in final)))
print('verdicts: ', dict(collections.Counter(r['verdict'] for r in final)))
