"""One fix-status row per suspect, keyed by candidate_id, to join to results_final.jsonl.
Combines the two fix signals:
  b/fix_track.py   did the suspect's clauses change after the CR, and which CRs went into each changing version
  a/fix_check.py   are the suspect's verbatim evidence quotes still in the latest version (same quote extraction)
Rules, first match wins:
  UNFIXED  clause-unchanged   no clause the suspect cites changed after the CR: the text is still there word for word
  UNFIXED  evidence-kept      the clauses changed, but every evidence quote is still in the latest version
  CHECK    evidence-gone      an evidence quote disappeared later; fix_step / fixing_cr say where and which CR likely did it
  CHECK    clause-changed     no verbatim quote to test (24.501 paraphrases its evidence) and the clauses changed
  UNKNOWN  no-clause          the cited clauses are in no snapshot (annexes, letter-suffixed clauses)
fixing_cr_candidates: the top 5 CRs over every later change to the clauses, ranked by rare subject words shared
with the suspect (fix_track.rank_crs); fix_step is the version step of the first one.
--llm turns each CHECK (and each evidence-kept UNFIXED, since a fix that only adds a missing case keeps the old
text) into FIXED / PARTIAL / UNFIXED (or UNCERTAIN when its quotes fail) with b/fix_track.ask_llm;
answers are cached in results_fix_llm.jsonl so a rerun only asks for new rows. Needs ANTHROPIC_API_KEY in .env.
'evidence-kept' is a strong but not certain UNFIXED: a fix that only adds a missing case keeps the old text.
Usage: python b/fix_status.py [--llm]   -> fix_status.csv"""
import csv, functools, json, os, re, sys
ROOT = os.path.join(os.path.dirname(__file__), '..')
sys.path[:0] = [ROOT, os.path.join(ROOT, 'a'), os.path.dirname(__file__)]
from common.data import SPECS, latest, load_suspects, versions, vkey
from p1_check import snap
from verify import norm
import fix_track

OUT, CACHE = 'results/fix_status.csv', 'results/results_fix_llm.jsonl'
FIELDS = ['candidate_id', 'spec', 'cr_id', 'category', 'fix_status', 'fix_basis', 'fixing_cr', 'fix_step',
          'fixing_cr_candidates', 'quotes', 'quotes_gone', 'changed_clauses', 'given_status', 'given_fixing_cr', 'llm_reason']


def strings(o):
    if isinstance(o, str): yield o
    elif isinstance(o, dict): yield from (y for v in o.values() for y in strings(v))
    elif isinstance(o, list): yield from (y for v in o for y in strings(v))


def quotes(raw):
    """Verbatim evidence quotes of a suspect (same extraction as a/fix_check.py)."""
    for s in strings({k: v for k, v in raw.items() if k.startswith('evidence')}):
        for q in re.findall(r'["“]([^"”]{25,})["”]', s) or [s]:
            yield from (norm(p) for p in re.split(r'\.\.\.|…', q) if len(p.strip()) >= 25)


@functools.cache
def full(spec, v): return norm(' '.join(snap(v, spec).values()))


def gone_step(spec, since, qs):
    """(before, after) version step in which the first of the quotes stopped appearing, or None."""
    vs = [v for v in versions(spec) if vkey(v) >= vkey(since)]
    for a, b in zip(vs, vs[1:]):
        if any(q in full(spec, a) and q not in full(spec, b) for q in qs): return a, b
    return None


def tdoc(r): return r.get('wg_tdoc') or r.get('tdoc') or ''


def row(s):
    spec, raw = s['spec'], s['raw']
    v, now = fix_track.introduced(s), latest(spec)
    t = fix_track.track(s, top=3)
    qs = [q for q in dict.fromkeys(quotes(raw)) if q in full(spec, v)]
    gone = [q for q in qs if q not in full(spec, now)]
    changed = [c for c, x in t['clauses'].items() if x['changes']]
    r = {'candidate_id': s['id'], 'spec': spec, 'cr_id': s['cr_id'], 'category': s['category'],
         'fixing_cr': '', 'fix_step': '', 'fixing_cr_candidates': '', 'quotes': len(qs), 'quotes_gone': len(gone),
         'changed_clauses': ' '.join(changed), 'given_status': raw.get('latest_status') or '',
         'given_fixing_cr': ' '.join(raw.get('fixing_cr_ids') or []), 'llm_reason': ''}
    if not t['clauses'] and not qs: return dict(r, fix_status='UNKNOWN', fix_basis='no-clause')
    if not changed and not gone: return dict(r, fix_status='UNFIXED', fix_basis='clause-unchanged')
    # Candidate fixers: the CRs of every later change to the clauses (+ the step where a quote vanished),
    # ranked by rare subject words shared with the suspect; the fix is often not the first change.
    scored = [(x['score'], ch['step'], tdoc(x)) for c in changed for ch in t['clauses'][c]['changes'] for x in ch['crs']]
    step = gone_step(spec, v, gone) if gone else None
    first = [(f'{step[0]} -> {step[1]}', tdoc(x)) for x in fix_track.rank_crs(spec, step[1], s, gone)[:1]] if step else []
    best = [x for x in dict.fromkeys(first + [(st, cr) for _, st, cr in sorted(scored, key=lambda x: -x[0])]) if x[1]]
    best = list({cr: (st, cr) for st, cr in reversed(best)}.values())[::-1][:5]   # one entry per CR, best first
    if best: r.update(fix_step=best[0][0], fixing_cr_candidates=' '.join(cr for _, cr in best))
    if qs and not gone: return dict(r, fix_status='UNFIXED', fix_basis='evidence-kept')
    return dict(r, fix_status='CHECK', fix_basis='evidence-gone' if gone else 'clause-changed')


def llm(rows, sus):
    """Resolve CHECK rows with the LLM, caching each answer by candidate_id."""
    done = {}
    if os.path.exists(CACHE):
        for l in open(CACHE): x = json.loads(l); done[x['candidate_id']] = x
    todo = [r for r in rows if r['fix_status'] == 'CHECK' or r['fix_basis'] == 'evidence-kept']
    with open(CACHE, 'a') as f:
        for i, r in enumerate(todo, 1):
            if r['candidate_id'] not in done:
                s = sus[r['candidate_id']]
                t = fix_track.track(s)
                try:
                    out = fix_track.ask_llm(s, t)
                    # A quote that is not word for word in the edits makes the answer UNCERTAIN; that is often
                    # one slightly misquoted line, so ask once more before keeping it.
                    if out['fix_status'] == 'UNCERTAIN': out = fix_track.ask_llm(s, t)
                except Exception as e: print(f"{r['candidate_id']}: {type(e).__name__}: {e}"); continue
                done[r['candidate_id']] = x = {'candidate_id': r['candidate_id'], **out}
                f.write(json.dumps(x) + '\n'); f.flush()
                print(f"[{i}/{len(todo)}] {r['candidate_id']}: {x['fix_status']} {x.get('fixing_cr', '')}", flush=True)
            x = done[r['candidate_id']]
            r.update(fix_status=x['fix_status'], fixing_cr=x.get('fixing_cr', ''), llm_reason=x.get('reason', '')[:300],
                     fix_basis=r['fix_basis'] + '+llm')


if __name__ == '__main__':
    sus = {s['id']: s for spec in SPECS for s in load_suspects(spec)}
    rows = [row(s) for s in sus.values()]
    if '--llm' in sys.argv: llm(rows, sus)
    with open(OUT, 'w', newline='') as f:
        w = csv.DictWriter(f, FIELDS); w.writeheader(); w.writerows(rows)
    from collections import Counter
    for (spec, st, basis), n in sorted(Counter((r['spec'], r['fix_status'], r['fix_basis']) for r in rows).items()):
        print(f'{spec}  {st:9} {basis:18} {n}')
    print(f'{len(rows)} rows -> {OUT}')
