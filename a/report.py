"""Results tables in report.md, from the combined results (tools/combine.py), or from one LLM results file
(results_A.jsonl, results_final.jsonl) joined with fix_check.csv and results_checks.jsonl.
Usage: python a/report.py [results file, default results_combined.jsonl]"""
import collections, csv, json, os, sys

RES = sys.argv[1] if len(sys.argv) > 1 else 'results/results_combined.jsonl'
rows = [json.loads(l) for l in open(RES)] if os.path.exists(RES) else []
combined = bool(rows) and 'source' in rows[0]
if combined:  # tools/combine.py: suspects and checker finds in one file, Eddy's fix status
    res = [dict(r, candidate_id=r['id']) for r in rows if r['source'] == 'llm']
    checks = [dict(r, checker=r['source'], finding=r['title']) for r in rows if r['source'] != 'llm']
else:
    res = [r for r in rows if r['verdict'] != 'NEW_P1']
    checks = [json.loads(l) for l in open('results/results_checks.jsonl')] if os.path.exists('results/results_checks.jsonl') else []
fix = {r['candidate_id']: r for r in csv.DictReader(open('results/fix_check.csv'))}
out = [f'# Results\n\n{len(res)} of {len(fix)} suspects verified by the LLM'
       + (f' (source: {RES}).\n' if res else '.\n')]


def table(title, keys, rows):
    c = collections.Counter(tuple(r[k] for k in keys) for r in rows)
    out.append(f'\n## {title}\n\n| ' + ' | '.join(keys) + ' | n |\n|' + '---|' * (len(keys) + 1))
    out.extend('| ' + ' | '.join(map(str, k)) + f' | {n} |' for k, n in sorted(c.items()))


if combined:
    table('Fix status (b/fix_status.py; +llm = decided by the LLM from the later edits)', ['spec', 'fix_status', 'fix_basis'], res)
else:
    table('Fix check (deterministic, all suspects)', ['spec', 'quote_status'], fix.values())
if res:
    for r in res: r['quote_status'] = fix.get(r['candidate_id'], {}).get('quote_status', 'n/a')
    table('Verdicts', ['spec', 'verdict'], res)
    if all(r.get('agreement') for r in res):  # tools/vote.py
        table('Agreement between runs (split = no majority, counted as UNCERTAIN)', ['spec', 'agreement'], res)
    real = [r for r in res if r['verdict'] == 'REAL']
    table('REAL weaknesses by category and impact tier', ['spec', 'category', 'impact_tier'], real)
    if combined: table('REAL weaknesses by fix status', ['spec', 'fix_status'], real)
    checked = [r for r in res if r.get('checked_by')]
    if checked:
        table(f'Checked by hand ({len(checked)}): fix status and category after the check', ['spec', 'manual_fix_status', 'manual_category'], checked)
    out.append('\n## REAL weaknesses (manual check list, tier 1 first)\n\n| id | cat | tier | fix | fixing CR | votes | title |\n|---|---|---|---|---|---|---|')
    out.extend(f"| {r['candidate_id']} | {r['category']} | {r['impact_tier']} | {r['fix_status']} | "
               f"{r.get('fixing_cr') or (r.get('fixing_cr_candidates') or '').split(' ')[0]} | {r.get('agreement', '')} | {r['title']} |"
               for r in sorted(real, key=lambda r: (r['impact_tier'], r['spec'], r['candidate_id'])))
    unsure = [r['candidate_id'] for r in res if r['verdict'] == 'UNCERTAIN']
    out.append(f'\n## UNCERTAIN ({len(unsure)}): check by hand\n\n' + ', '.join(unsure))

if checks:  # tools/run_checks.py: P1/P2/P3 on every candidate CR
    table('Checker finds introduced by a CR (P1 / P2 / P3, deterministic)', ['spec', 'checker', 'fix_status'], checks)
    verdicts = collections.defaultdict(collections.Counter)
    for r in res: verdicts[(r['spec'], r['cr_id'])][r['verdict']] += 1
    out.append('\n## Checker finds: check by hand\n\nLLM verdicts are for the suspects of the same CR (none = the find is not in the suspect list).\n\n'
               '| checker | CR | fix | finding | LLM verdicts, same CR |\n|---|---|---|---|---|')
    out.extend(f"| {r['checker']} | {r['spec']} {r['cr_id']} | {r['fix_status']} | {r['finding']} | "
               f"{', '.join(f'{v} {n}' for v, n in verdicts[(r['spec'], r['cr_id'])].most_common()) or 'none'} |"
               for r in checks)
open('results/report.md', 'w').write('\n'.join(out) + '\n')
print('\n'.join(out[:3]))
