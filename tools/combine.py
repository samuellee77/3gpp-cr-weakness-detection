"""One results file for the whole project: every suspect (LLM verdict, majority vote) with its fix status, plus every
checker find (P1 / P2 / P3) as a row of its own.
Inputs:  results_final.jsonl   tools/vote.py, the majority verdict over the LLM runs (a/verify.py)
         fix_status.csv        b/fix_status.py (Eddy): fix status, basis and fixing CR per candidate_id
         results_checks.jsonl  tools/run_checks.py: deterministic checker finds, tied to the CR that introduced them
         review_57.csv         Eddy's W8 manual review: its manual fix status replaces the LLM one for those rows, and
                               its manual category / tier / conclusion fill the manual_* columns
         review_sam.csv        Sam's W8 manual verdicts (TA's 4 steps): manual verdict / category / tier, on top of the above;
                               manual_fix_status, where filled in, replaces the fix status (33.501 annex rows read in 20.3.0)
         review_eddy_24501.csv Eddy's W8 24.501 verdict check (sample in review_sample_24501.json), same columns as review_sam.csv
Outputs: results_combined.jsonl   all fields, read by a/report.py
         results_combined.csv     one line per row plus empty manual_* columns: the W8 manual check sheet
Usage:   python tools/combine.py [results_final.jsonl]"""
import collections, csv, json, os, sys

RES = sys.argv[1] if len(sys.argv) > 1 else 'results/results_final.jsonl'
fix = {r['candidate_id']: r for r in csv.DictReader(open('results/fix_status.csv'))}
res = [json.loads(l) for l in open(RES)]
checks = [json.loads(l) for l in open('results/results_checks.jsonl')] if os.path.exists('results/results_checks.jsonl') else []
by_cr = collections.defaultdict(list)
for c in checks: by_cr[(c['spec'], c['cr_id'])].append(c)
MANUAL = ['manual_verdict', 'manual_category', 'manual_tier', 'manual_fix_status', 'impact_scenario', 'checked_by', 'notes']
review = {r['candidate_id']: r for r in csv.DictReader(open('results/review/review_57.csv'))} if os.path.exists('results/review/review_57.csv') else {}
sam = {r['candidate_id']: r for r in csv.DictReader(open('results/review/review_sam.csv'))} if os.path.exists('results/review/review_sam.csv') else {}
# Eddy's W8 24.501 verdict check (all UNCERTAIN, tier-1 REAL, seeded REAL sample): same columns as review_sam.csv
eddy = {r['candidate_id']: r for r in csv.DictReader(open('results/review/review_eddy_24501.csv'))} if os.path.exists('results/review/review_eddy_24501.csv') else {}
missing = [r['candidate_id'] for r in res if r['candidate_id'] not in fix]
if missing: print(f'{len(missing)} suspects have no fix_status.csv row, e.g. {missing[:3]}')

rows = []
for r in res:
    f = fix.get(r['candidate_id'], {})
    rows.append({
        'source': 'llm', 'id': r['candidate_id'], 'spec': r['spec'], 'cr_id': r['cr_id'], 'version': r['version'],
        'title': r['title'], 'verdict': r['verdict'], 'votes': r.get('votes', [r['verdict']]),
        'agreement': r.get('agreement', ''), 'category': r['category'], 'impact_tier': r['impact_tier'],
        'reason': r['reason'], 'evidence': r['evidence'],
        # Eddy's fix status replaces a/verify.py's quote-only one, which is kept as quotes_in_latest
        'fix_status': f.get('fix_status', 'UNKNOWN'), 'fix_basis': f.get('fix_basis', ''),
        'fixing_cr': f.get('fixing_cr', ''), 'fix_step': f.get('fix_step', ''),
        'fixing_cr_candidates': f.get('fixing_cr_candidates', ''),
        'quotes_in_latest': 'no' if r['fix_status'] == 'CHECK_FIXED' else 'yes',
        'checker_finds_same_cr': [f"{c['checker']}: {c['finding']}" for c in by_cr[(r['spec'], r['cr_id'])]],
        'xref_clauses': r.get('xref_clauses', []), **dict.fromkeys(MANUAL, '')})
    m = review.get(r['candidate_id'])
    if m:  # checked by hand: the manual fix status wins, with the fixing CR of whichever side was right
        row = rows[-1]
        row.update(fix_status=m['manual_fix_status'], fix_basis=row['fix_basis'] + '+manual',
                   fixing_cr='' if m['manual_fix_status'] == 'UNFIXED' else
                   (m['given_fixing_cr'] if m['who_right'] == 'given' else m['our_fixing_cr']),
                   manual_category=m['manual_category'], manual_tier=m['manual_tier'],
                   manual_fix_status=m['manual_fix_status'], checked_by='Eddy (review_57.csv)', notes=m['conclusion'])
    s = sam.get(r['candidate_id'])
    if s:
        row = rows[-1]
        row.update(manual_verdict=s['manual_verdict'], manual_category=s['manual_category'], manual_tier=s['manual_tier'],
                   checked_by=' + '.join(x for x in (row['checked_by'], 'Sam (review_sam.csv)') if x),
                   notes=' | '.join(x for x in (row['notes'], f"Sam: {s['conclusion']}") if x))
        if s['manual_fix_status']:
            row.update(fix_status=s['manual_fix_status'], manual_fix_status=s['manual_fix_status'],
                       fix_basis='+'.join(x for x in (row['fix_basis'], 'manual') if x))
    e = eddy.get(r['candidate_id'])
    if e:
        row = rows[-1]
        row.update(manual_verdict=e['manual_verdict'], manual_category=e['manual_category'], manual_tier=e['manual_tier'],
                   checked_by=' + '.join(x for x in (row['checked_by'], 'Eddy (review_eddy_24501.csv)') if x),
                   notes=' | '.join(x for x in (row['notes'], f"Eddy: {e['conclusion']}") if x))
for c in checks:
    rows.append({
        'source': c['checker'], 'id': c['id'], 'spec': c['spec'], 'cr_id': c['cr_id'], 'version': c['version'],
        'title': c['finding'], 'verdict': 'CHECKER_FIND', 'votes': [], 'agreement': '', 'category': '', 'impact_tier': '',
        'reason': f"clauses {', '.join(c['clauses'])}; tied to the CR by {c['attribution']}", 'evidence': [],
        'fix_status': c['fix_status'], 'fix_basis': 'checker-latest', 'fixing_cr': '', 'fix_step': '',
        'fixing_cr_candidates': '', 'quotes_in_latest': '', 'checker_finds_same_cr': [], 'xref_clauses': [],
        **dict.fromkeys(MANUAL, '')})
    s = sam.get(c['id'])
    if s:
        rows[-1].update(manual_verdict=s['manual_verdict'], manual_category=s['manual_category'],
                        manual_tier=s['manual_tier'], checked_by='Sam (review_sam.csv)', notes=f"Sam: {s['conclusion']}")

with open('results/results_combined.jsonl', 'w') as out: out.writelines(json.dumps(r) + '\n' for r in rows)
flat = lambda v: ' | '.join(f"{e['clause']}: {e['quote']}" if isinstance(e, dict) else str(e) for e in v) if isinstance(v, list) else v
with open('results/results_combined.csv', 'w', newline='') as out:
    w = csv.DictWriter(out, list(rows[0]))
    w.writeheader()
    w.writerows({k: flat(v) for k, v in r.items()} for r in rows)

print(f'{len(res)} suspects + {len(checks)} checker finds -> results_combined.jsonl, results_combined.csv'
      f' ({sum(r["id"] in review for r in rows)} rows from review_57.csv, {sum(r["id"] in sam for r in rows)} from review_sam.csv,'
      f' {sum(r["id"] in eddy for r in rows)} from review_eddy_24501.csv)')
print('verdict x fix status (suspects):')
for (v, s), n in sorted(collections.Counter((r['verdict'], r['fix_status']) for r in rows if r['source'] == 'llm').items()):
    print(f'  {v:22} {s:9} {n}')
