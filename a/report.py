"""Join LLM verdicts (results_A.jsonl) with the fix check (fix_check.csv) into report.md.
Usage: python a/report.py"""
import collections, csv, json, os

fix = {r['candidate_id']: r for r in csv.DictReader(open('fix_check.csv'))}
res = [json.loads(l) for l in open('results_A.jsonl')] if os.path.exists('results_A.jsonl') else []
out = [f'# Results\n\n{sum(r["verdict"] != "NEW_P1" for r in res)} of {len(fix)} suspects verified by the LLM.\n']


def table(title, keys, rows):
    c = collections.Counter(tuple(r[k] for k in keys) for r in rows)
    out.append(f'\n## {title}\n\n| ' + ' | '.join(keys) + ' | n |\n|' + '---|' * (len(keys) + 1))
    out.extend('| ' + ' | '.join(map(str, k)) + f' | {n} |' for k, n in sorted(c.items()))


table('Fix check (deterministic, all suspects)', ['spec', 'quote_status'], fix.values())
if res:
    for r in res: r['quote_status'] = fix.get(r['candidate_id'], {}).get('quote_status', 'n/a')
    table('Verdicts', ['spec', 'verdict'], res)
    real = [r for r in res if r['verdict'] == 'REAL']
    table('REAL weaknesses by category and impact tier', ['spec', 'category', 'impact_tier'], real)
    out.append('\n## REAL weaknesses (manual check list, tier 1 first)\n\n| id | cat | tier | fix | quotes in latest | title |\n|---|---|---|---|---|---|')
    out.extend(f"| {r['candidate_id']} | {r['category']} | {r['impact_tier']} | {r['fix_status']} | {r['quote_status']} | {r['title']} |"
               for r in sorted(real, key=lambda r: (r['impact_tier'], r['spec'], r['candidate_id'])))
    new = [r for r in res if r['verdict'] == 'NEW_P1']
    out.append(f'\n## P1 finds, deterministic ({len(new)}): check by hand\n\n| id | fix | conflict |\n|---|---|---|')
    out.extend(f"| {r['candidate_id']} | {r['fix_status']} | {r['title']} |" for r in new)
    unsure = [r['candidate_id'] for r in res if r['verdict'] == 'UNCERTAIN']
    out.append(f'\n## UNCERTAIN ({len(unsure)}): check by hand\n\n' + ', '.join(unsure))
open('report.md', 'w').write('\n'.join(out) + '\n')
print('\n'.join(out[:3]))
