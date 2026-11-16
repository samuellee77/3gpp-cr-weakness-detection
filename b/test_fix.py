"""Gold test on every suspect the Drive data already marks as (partially) fixed, with its fixing CR.
Must hold: the version step the fixing CR went into is among the later changes found for the suspect's clauses
(that is what FIXED / UNFIXED rests on). Reported only: the fixing CR's rank among that step's CRs.
Skipped: fixing CRs the CRDB never records as implemented, and clauses no snapshot holds.
Usage: python b/test_fix.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.dirname(__file__))
from common.data import load_suspects
from crdb import find, implemented
from fix_track import track

K = 10
fails = 0
for spec in ('24.501', '33.501'):
    for s in load_suspects(spec):
        for g in s['raw'].get('fixing_cr_ids') or []:
            rows = [r for r in find(spec, g) if implemented(r)]
            t = track(s, top=1000)
            if not rows or not t['clauses']:
                print(f'SKIP {s["id"]}  {g}: ' + ('not implemented in CRDB' if not rows else 'no snapshot holds its clauses'))
                continue
            step = f"-> {rows[0]['version_new']}"
            hits = [(c, ch['step'], next((i for i, r in enumerate(ch['crs'], 1) if r['wg_tdoc'].endswith(g)), None))
                    for c, x in t['clauses'].items() for ch in x['changes'] if ch['step'].endswith(step)]
            if not hits:
                fails += 1
                print(f'FAIL {s["id"]}  {g}: no change to {list(t["clauses"])} at {step}')
                continue
            c, at, rank = min(hits, key=lambda h: h[2] or 10 ** 6)
            print(f'PASS {s["id"]}  {g}: change found in {c} at {at}; CR rank {rank}' + ('' if rank <= K else f'  (outside top {K})'))
assert not fails, f'{fails} fix step(s) missed'
