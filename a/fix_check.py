"""Deterministic fix status: are the suspect's verbatim evidence quotes still in the latest spec?
kept = still there (likely unfixed), gone = text changed later (check for a fix), no_quote = nothing verbatim to test.
Usage: python a/fix_check.py  -> fix_check.csv"""
import csv, re
from p1_check import latest, snap
from verify import cid, norm, suspects, version


def strings(o):
    if isinstance(o, str): yield o
    elif isinstance(o, dict): yield from (y for v in o.values() for y in strings(v))
    elif isinstance(o, list): yield from (y for v in o for y in strings(v))


def quotes(x):
    for s in strings({k: v for k, v in x.items() if k.startswith('evidence')}):
        for q in re.findall(r'["“]([^"”]{25,})["”]', s) or [s]:
            yield from (norm(p) for p in re.split(r'\.\.\.|…', q) if len(p.strip()) >= 25)


text = {}
def full(v, s): return text.setdefault((v, s), norm(' '.join(snap(v, s).values())))


rows = []
for s, x in suspects():
    v, now = version(s, x), latest(s)
    qs = [q for q in set(quotes(x)) if q in full(v, s)]
    gone = [q for q in qs if q not in full(now, s)]
    rows.append({'candidate_id': cid(x), 'spec': s, 'cr_id': x['cr_id'], 'category': x['category'], 'given_status': x['latest_status'],
                 'version': v, 'latest': now, 'quotes': len(qs), 'gone': len(gone),
                 'quote_status': 'no_quote' if not qs else 'gone' if gone else 'kept', 'first_gone': gone[0][:150] if gone else ''})
w = csv.DictWriter(open('results/fix_check.csv', 'w', newline=''), rows[0].keys())
w.writeheader(); w.writerows(rows)
print({k: sum(r['quote_status'] == k for r in rows) for k in ('kept', 'gone', 'no_quote')})
