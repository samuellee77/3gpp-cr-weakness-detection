"""Join LLM verdicts (results_A.jsonl, or the majority vote of several runs) with the fix check (fix_check.csv) into report.md.
Usage: python a/report.py [results file, default results_A.jsonl]"""
import collections, csv, json, os, sys

RES = sys.argv[1] if len(sys.argv) > 1 else 'results_A.jsonl'
fix = {r['candidate_id']: r for r in csv.DictReader(open('fix_check.csv'))}
res = [json.loads(l) for l in open(RES)] if os.path.exists(RES) else []
out = [f'# Results\n\n{sum(r["verdict"] != "NEW_P1" for r in res)} of {len(fix)} suspects verified by the LLM.\n']


def table(title, keys, rows):
    c = collections.Counter(tuple(r[k] for k in keys) for r in rows)
    out.append(f'\n## {title}\n\n| ' + ' | '.join(keys) + ' | n |\n|' + '---|' * (len(keys) + 1))
    out.extend('| ' + ' | '.join(map(str, k)) + f' | {n} |' for k, n in sorted(c.items()))


table('Fix check (deterministic, all suspects)', ['spec', 'quote_status'], fix.values())
if res:
    for r in res: r['quote_status'] = fix.get(r['candidate_id'], {}).get('quote_status', 'n/a')
    table('Verdicts', ['spec', 'verdict'], res)
    if all('agreement' in r for r in res):  # tools/vote.py
        table('Agreement between runs (split = no majority, counted as UNCERTAIN)', ['spec', 'agreement'], res)
    real = [r for r in res if r['verdict'] == 'REAL']
    table('REAL weaknesses by category and impact tier', ['spec', 'category', 'impact_tier'], real)
    out.append('\n## REAL weaknesses (manual check list, tier 1 first)\n\n| id | cat | tier | fix | quotes in latest | title |\n|---|---|---|---|---|---|')
    out.extend(f"| {r['candidate_id']} | {r['category']} | {r['impact_tier']} | {r['fix_status']} | {r['quote_status']} | {r['title']} |"
               for r in sorted(real, key=lambda r: (r['impact_tier'], r['spec'], r['candidate_id'])))
    new = [r for r in res if r['verdict'] == 'NEW_P1']  # older runs; tools/run_checks.py replaces these
    if new:
        out.append(f'\n## P1 finds, deterministic ({len(new)}): check by hand\n\n| id | fix | conflict |\n|---|---|---|')
        out.extend(f"| {r['candidate_id']} | {r['fix_status']} | {r['title']} |" for r in new)
    unsure = [r['candidate_id'] for r in res if r['verdict'] == 'UNCERTAIN']
    out.append(f'\n## UNCERTAIN ({len(unsure)}): check by hand\n\n' + ', '.join(unsure))

checks = [json.loads(l) for l in open('results_checks.jsonl')] if os.path.exists('results_checks.jsonl') else []
if checks:  # tools/run_checks.py: P1/P2/P3 on every candidate CR
    table('Checker finds introduced by a CR (P1 / P2 / P3, deterministic)', ['spec', 'checker', 'fix_status'], checks)
    verdicts = collections.defaultdict(collections.Counter)
    for r in res:
        if r['verdict'] != 'NEW_P1': verdicts[(r['spec'], r['cr_id'])][r['verdict']] += 1
    out.append('\n## P1 and P3 finds: check by hand\n\nLLM verdicts are for the suspects of the same CR (none = the find is not in the suspect list).\n\n'
               '| checker | CR | fix | finding | LLM verdicts, same CR |\n|---|---|---|---|---|')
    out.extend(f"| {r['checker']} | {r['spec']} {r['cr_id']} | {r['fix_status']} | {r['finding']} | "
               f"{', '.join(f'{v} {n}' for v, n in verdicts[(r['spec'], r['cr_id'])].most_common()) or 'none'} |"
               for r in checks if r['checker'] != 'P2')
    p2 = collections.Counter((r['spec'], r['cr_id']) for r in checks if r['checker'] == 'P2')
    out.append(f'\nP2: {sum(p2.values())} finds in {len(p2)} CRs (full list in results_checks.jsonl).')
open('report.md', 'w').write('\n'.join(out) + '\n')
print('\n'.join(out[:3]))
