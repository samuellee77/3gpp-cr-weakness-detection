"""Final results for the write-up and slides (W9).
Input:  results_combined.jsonl (tools/combine.py): LLM verdicts, checker finds, Eddy's and Sam's manual checks.
Rules:  verdict / category / tier = the manual value where a row was checked by hand (review_sam.csv sets the verdict;
        review_57.csv sets category and tier), else the LLM's (majority of 3 runs). Fix status is already manual for
        the rows Eddy checked. A weakness found twice (a checker find and an LLM suspect, or the same CR made in two
        releases) is counted once (DUP below).
Output: final/results_final.csv   one row per suspect / checker find with the final fields
        final/results.md          the tables
        final/fig_*.svg           figures for the slides (static SVG, light background)
Usage:  python tools/final.py"""
import collections, csv, json, os

DUP = {  # duplicate -> the row that counts
    'P1/38.321/2208966/1': '2208966__c1/W1',        # P1 and the LLM found the same Cell info IDij conflict
    'P2/38.321/2506229/2': '2506229__c1/W1',        # P2 and the LLM found the same CR2098 if/if/else-if in 5.2
    '33501-233380-SC-002': '33501-233376-SC-002',   # same change made in Rel-17 and Rel-18
    '33501-242392-SC-001': '33501-242391-SC-001',
    '33501-234822-G1': '33501-234821-G1',
}
SPECS = ['38.321', '24.501', '33.501']
OUT = 'results/final'
os.makedirs(OUT, exist_ok=True)
rows = [json.loads(l) for l in open('results/results_combined.jsonl')]


def final(r):
    tier = (r.get('manual_tier') or '').strip()[:1] or str(r['impact_tier'] or '')
    return {'id': r['id'], 'spec': r['spec'], 'cr_id': r['cr_id'], 'version': r['version'],
            'detector': 'LLM' if r['source'] == 'llm' else r['source'], 'title': r['title'],
            'llm_verdict': r['verdict'] if r['source'] == 'llm' else '', 'agreement': r['agreement'],
            'verdict': r.get('manual_verdict') or r['verdict'],
            'category': r.get('manual_category') or r['category'], 'tier': tier,
            'fix_status': r['fix_status'], 'fixing_cr': r['fixing_cr'],
            'checked_by': r.get('checked_by', ''), 'duplicate_of': DUP.get(r['id'], ''),
            'notes': r.get('notes', '')}


F = [final(r) for r in rows]
with open(f'{OUT}/results_final.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, list(F[0])); w.writeheader(); w.writerows(F)
by_id = {r['id']: r for r in F}
real = [r for r in F if r['verdict'] == 'REAL' and not r['duplicate_of']]
also = collections.defaultdict(list)  # counted row -> other detectors that found it
for d, k in DUP.items():
    if by_id[d]['detector'] != by_id[k]['detector']: also[k].append(by_id[d]['detector'])

md = ['# Final results', '',
      f'Source: results_combined.jsonl, {sum(r["detector"] == "LLM" for r in F)} LLM suspects and '
      f'{sum(r["detector"] != "LLM" for r in F)} checker finds. Manual verdicts override the LLM where a row was checked '
      f'({sum(bool(r["checked_by"]) for r in F)} rows). Duplicates counted once: {len(DUP)}.', '']


def table(title, head, body):
    md.extend([f'## {title}', '', '| ' + ' | '.join(head) + ' |', '|' + '---|' * len(head)])
    md.extend('| ' + ' | '.join(map(str, b)) + ' |' for b in body)
    md.append('')


C = collections.Counter
v = C((r['spec'], r['verdict']) for r in F if r['detector'] == 'LLM')
verdicts = ['REAL', 'FALSE_POSITIVE', 'UNCERTAIN', 'NOT_INTRODUCED_BY_CR']
table('Final verdict of the LLM suspects (manual where checked)', ['spec'] + verdicts + ['total'],
      [[s] + [v[(s, x)] for x in verdicts] + [sum(v[(s, x)] for x in verdicts)] for s in SPECS])

t = C((r['spec'], r['tier']) for r in real)
table('Unique REAL weaknesses by tier (1 = security, 2 = service, 3 = efficiency)', ['spec', 'tier 1', 'tier 2', 'tier 3', 'total'],
      [[s, t[(s, '1')], t[(s, '2')], t[(s, '3')], sum(t[(s, x)] for x in '123')] for s in SPECS]
      + [['all', *(sum(t[(s, x)] for s in SPECS) for x in '123'), len(real)]])

cat = C((r['spec'], r['category']) for r in real)
table('Unique REAL weaknesses by category', ['spec', 'A1 conflict', 'A2 ambiguity / gap', 'B1 cannot execute', 'B2 breaks a rule'],
      [[s] + [cat[(s, c)] for c in ('A1', 'A2', 'B1', 'B2')] for s in SPECS])

fx = C((r['spec'], r['fix_status']) for r in real)
FIX = ['UNFIXED', 'PARTIAL', 'FIXED', 'UNKNOWN']
table('Fix status of the unique REAL weaknesses in the latest version', ['spec'] + FIX,
      [[s] + [fx[(s, x)] for x in FIX] for s in SPECS])

det = C(r['detector'] + (' + ' + ' + '.join(also[r['id']]) if also[r['id']] else '') for r in real)
table('Which detector found each unique REAL weakness', ['detector', 'n'], sorted(det.items(), key=lambda x: -x[1]))

# precision of the LLM verdict: the seeded 38.321 and 24.501 samples, and every 33.501 REAL row (Sam's check plus
# review_57.csv; a full check, so nothing is left out). In 38.321 and 24.501 the 4 rows Eddy flagged and the overlap
# re-check are picked, not random, so they are left out
smp = json.load(open('results/review/review_sample_38321.json'))
sam33 = {r['candidate_id'] for r in csv.DictReader(open('results/review/review_sam.csv'))
         if r['candidate_id'].startswith('33501') and not r['evidence_check'].startswith('Overlap')}
smp24 = json.load(open('results/review/review_sample_24501.json'))  # Eddy's seeded 24.501 sample (seed 24501)
ids = set(sum((smp[k] for k in ('uncertain', 'real_3of3', 'real_2of3')), []))
ids |= set(sum((smp24[k] for k in ('uncertain', 'real_3of3', 'real_2of3')), []))
chk = [r for r in F if r['id'] in ids | sam33]
prec = []
for label, ids in [('38.321 sample, 3/3 agreement', set(smp['real_3of3'])),
                   ('38.321 sample, 2/3 agreement', set(smp['real_2of3'])),
                   ('24.501 sample, 3/3 agreement', set(smp24['real_3of3'])),
                   ('24.501 sample, 2/3 agreement', set(smp24['real_2of3'])),
                   ('33.501, all checked', {r['id'] for r in F if r['spec'] == '33.501' and r['llm_verdict'] == 'REAL' and r['checked_by']})]:
    rr = [by_id[i] for i in ids]
    prec.append((label, sum(r['verdict'] == 'REAL' for r in rr), len(rr)))
table('Manual check: LLM REAL verdicts that held', ['group', 'held', 'checked', 'rate'],
      [[g, h, n, f'{h / n:.0%}' if n else '-'] for g, h, n in prec])
unc = C((r['spec'], r['verdict']) for r in chk if r['llm_verdict'] == 'UNCERTAIN')
table('Manual check: LLM UNCERTAIN rows resolved', ['spec', 'REAL', 'FALSE_POSITIVE', 'still UNCERTAIN'],
      [[s, unc[(s, 'REAL')], unc[(s, 'FALSE_POSITIVE')], unc[(s, 'UNCERTAIN')]] for s in SPECS])

ck = C((r['detector'], r['verdict']) for r in F if r['detector'] != 'LLM')
table('Checker finds after the manual check', ['checker', 'REAL', 'FALSE_POSITIVE', 'NOT_INTRODUCED_BY_CR', 'UNCERTAIN'],
      [[c] + [ck[(c, x)] for x in ('REAL', 'FALSE_POSITIVE', 'NOT_INTRODUCED_BY_CR', 'UNCERTAIN')] for c in ('P1', 'P2', 'P3')])

top = sorted([r for r in real if r['tier'] == '1'], key=lambda r: (r['spec'], r['id']))
md.extend(['## Tier-1 (security) weaknesses', '', '| id | category | fix | title |', '|---|---|---|---|'])
md.extend(f"| {r['id']} | {r['category']} | {r['fix_status']} | {r['title'][:140]} |" for r in top)
open(f'{OUT}/results.md', 'w').write('\n'.join(md) + '\n')

# ---- figures: static SVG for the slides (reference palette, light surface) ----
INK, INK2, GRID, SURF = '#0b0b0b', '#52514e', '#e4e3df', '#fcfcfb'
TIER = {'1': '#0d3d7a', '2': '#2a78d6', '3': '#9cc3f0'}          # one hue, dark = more severe
FIXC = {'UNFIXED': '#2a78d6', 'PARTIAL': '#eb6834', 'FIXED': '#1baf7a', 'UNKNOWN': '#b8b7b0'}


def hbar(path, title, cats, rows_, colors, note='', names=None, left=90):
    """Horizontal stacked bars: rows_ = [(label, {cat: n})]. Legend above, totals at the bar end."""
    W, top_, bh, gap = 760, 92, 34, 18
    H = top_ + len(rows_) * (bh + gap) + 40
    mx = max(sum(d.values()) for _, d in rows_)
    sc = (W - left - 70) / mx
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Helvetica, Arial, sans-serif">',
         f'<rect width="{W}" height="{H}" fill="{SURF}"/>',
         f'<text x="16" y="30" font-size="18" font-weight="600" fill="{INK}">{title}</text>']
    x = 16
    for c in cats:  # legend
        name = (names or {}).get(c, c)
        s.append(f'<rect x="{x}" y="50" width="12" height="12" rx="2" fill="{colors[c]}"/>'
                 f'<text x="{x + 18}" y="60" font-size="13" fill="{INK2}">{name}</text>')
        x += 34 + 7 * len(name)
    for i, (label, d) in enumerate(rows_):
        y = top_ + i * (bh + gap)
        s.append(f'<text x="{left - 10}" y="{y + bh / 2 + 5}" font-size="14" text-anchor="end" fill="{INK}">{label}</text>')
        x = left
        for c in cats:
            n = d.get(c, 0)
            if not n: continue
            wd = n * sc
            s.append(f'<rect x="{x:.1f}" y="{y}" width="{max(wd - 2, 1):.1f}" height="{bh}" rx="3" fill="{colors[c]}"><title>{label} {c}: {n}</title></rect>')
            if wd > 26: s.append(f'<text x="{x + wd / 2 - 1:.1f}" y="{y + bh / 2 + 5}" font-size="12" text-anchor="middle" fill="{"#ffffff" if colors[c] in ("#0d3d7a", "#2a78d6") else INK}">{n}</text>')
            x += wd
        s.append(f'<text x="{x + 8:.1f}" y="{y + bh / 2 + 5}" font-size="14" font-weight="600" fill="{INK}">{sum(d.values())}</text>')
    if note: s.append(f'<text x="16" y="{H - 12}" font-size="12" fill="{INK2}">{note}</text>')
    open(path, 'w').write('\n'.join(s + ['</svg>']))


hbar(f'{OUT}/fig_real_by_tier.svg', f'Unique REAL weaknesses by spec and impact tier ({len(real)})', ['1', '2', '3'],
     [(s, {k: t[(s, k)] for k in '123'}) for s in SPECS], TIER,
     'Manual verdicts where checked; a weakness found twice is counted once.',
     {'1': 'Tier 1: security', '2': 'Tier 2: service failure', '3': 'Tier 3: efficiency'})
hbar(f'{OUT}/fig_fix_status.svg', 'Fix status of the REAL weaknesses in the latest spec version', FIX,
     [(s, {k: fx[(s, k)] for k in FIX}) for s in SPECS], FIXC,
     'UNKNOWN = 33501-220495-SC-003: real at the CR version, partly mitigated by later TS 23.501 text.',
     {'UNFIXED': 'Unfixed', 'PARTIAL': 'Partly fixed', 'FIXED': 'Fixed', 'UNKNOWN': 'Unknown'})
hbar(f'{OUT}/fig_precision.svg', 'Manual check: did the LLM REAL verdict hold?', ['held', 'did not hold'],
     [({'38.321 sample, 3/3 agreement': '38.321, 3 of 3 runs', '38.321 sample, 2/3 agreement': '38.321, 2 of 3 runs',
        '24.501 sample, 3/3 agreement': '24.501, 3 of 3 runs', '24.501 sample, 2/3 agreement': '24.501, 2 of 3 runs',
        '33.501, all checked': '33.501, all'}[g], {'held': h, 'did not hold': n - h}) for g, h, n in prec],
     {'held': '#2a78d6', 'did not hold': '#eb6834'},
     '38.321 and 24.501: seeded random samples, split by how many of the 3 LLM runs agreed. 33.501: every REAL row checked.',
     {'held': 'Held', 'did not hold': 'Did not hold'}, left=160)
print(open(f'{OUT}/results.md').read())
