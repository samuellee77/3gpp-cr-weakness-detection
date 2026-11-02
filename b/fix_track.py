"""Fix tracker: did a later CR repair a suspect, or is it still in the latest spec?
1. Snapshot diffs say *when* a suspect's clauses changed after the CR (the CRDB has no clause column).
2. The CRDB says *which* CRs went into each of those versions; they are ranked by words shared with the suspect.
3. Optionally an LLM reads the later text and says FIXED / PARTIAL / UNFIXED (quotes are checked).
A clause that never changed again is UNFIXED for certain; a changed one needs step 3 or a human.
Usage: python b/fix_track.py <suspect id, e.g. 24501-250714-B2-01> [--llm]"""
import collections, functools, json, math, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.dirname(__file__))
from common.data import dotted, load_suspects, snapshot, versions, vkey
from common.passages import by_clause
from common.retrieve import norm
from crdb import crs, into

CLAUSE = re.compile(r'\b(?:\d+|[A-Z])(?:\.\d+[a-z]?)+\b')
WORD = re.compile(r'[A-Za-z][A-Za-z0-9-]{3,}')
COMMON = {'shall', 'with', 'that', 'this', 'when', 'from', 'which', 'there', 'their', 'should', 'clause', 'procedure',
          'message', 'request', 'network', 'case', 'does', 'have', 'been', 'only', 'also', 'into', 'after', 'before',
          'corrections', 'correction', 'clarification', 'update', 'other', 'than', 'then', 'still', 'used'}


def suspect(sid):
    for spec in ('24.501', '33.501', '38.321'):
        for s in load_suspects(spec):
            if s['id'] == sid: return s
    raise KeyError(sid)


def clauses_of(s):
    """Clause numbers a suspect is about that exist in some snapshot ('9.11.3.x' and bare '8' are dropped).
    clause_in_latest can name a clause that only appears after the CR (e.g. a renumbered annex)."""
    raw = s['clause_at_cr'] + ' ' + s['raw'].get('clause_in_latest', '')
    return [c for c in dict.fromkeys(CLAUSE.findall(raw)) if last_seen(s['spec'], c)]


def _covers(snap, clause):
    """Whether a snapshot parsed the part of the spec this clause lives in.
    24.501 v20.0.0 and v20.1.0 only hold clauses 6-8, so a missing 5.x clause there means 'not parsed', not 'deleted'."""
    return clause in snap or any(c.split('.')[0] == clause.split('.')[0] for c in snap)


def history(spec, clause, since):
    """[(before, after)] version steps after `since` where the clause's text changed, appeared or disappeared."""
    vs = [v for v in versions(spec) if vkey(v) >= vkey(since) and _covers(snapshot(spec, v), clause)]
    out = []
    for a, b in zip(vs, vs[1:]):
        x, y = snapshot(spec, a).get(clause), snapshot(spec, b).get(clause)
        if (x or y) and (not x or not y or x['content_hash'] != y['content_hash']): out.append((a, b))
        if x and not y: break
    return out


@functools.cache
def last_seen(spec, clause):
    """Latest version whose snapshot holds the clause (the 'latest' to judge FIXED/UNFIXED against)."""
    return next((v for v in reversed(versions(spec)) if clause in snapshot(spec, v)), None)


def diff(spec, clause, a, b):
    """(removed, added) passage texts of one clause between two versions."""
    pa, pb = by_clause(spec, a).get(clause, []), by_clause(spec, b).get(clause, [])
    old, new = {norm(p.text) for p in pa}, {norm(p.text) for p in pb}
    return [p.text for p in pa if norm(p.text) not in new], [p.text for p in pb if norm(p.text) not in old]


def words(text): return {w.lower() for w in WORD.findall(text)} - COMMON


@functools.cache
def _idf(spec):
    """Rare subject words ('SOR-SNPN-SI-LS') say more about a CR than common ones ('registration')."""
    rows = crs(spec)
    df = collections.Counter(w for r in rows for w in words(r['subject']))
    return {w: math.log(len(rows) / n) for w, n in df.items()}


def rank_crs(spec, v, s, changed_text):
    """CRs that went into version v, most likely fixers first (rare subject words shared with the suspect and the change)."""
    want = words(s['title'] + ' ' + s['description']) | words(' '.join(changed_text))
    idf = _idf(spec)
    rows = [r for r in into(spec, v) if r.get('wg_tdoc', '').split('-')[-1] != s['cr_id']]
    scored = [(round(sum(idf.get(w, 0) for w in want & words(r['subject'])), 1), r) for r in rows]
    return [dict(r, score=n) for n, r in sorted(scored, key=lambda x: -x[0])]


def track(s, top=5):
    """{clause: {'latest', 'changes': [{'step', 'removed', 'added', 'crs'}]}} plus a mechanical fix_status."""
    spec, since = s['spec'], dotted(s['introduced_version'])
    out = {}
    for c in clauses_of(s):
        changes = []
        for a, b in history(spec, c, since):
            removed, added = diff(spec, c, a, b)
            if not removed and not added: continue  # hash changed, passages did not (formatting)
            changes.append({'step': f'{a} -> {b}', 'removed': removed, 'added': added,
                            'crs': rank_crs(spec, b, s, removed + added)[:top]})
        out[c] = {'latest': last_seen(spec, c), 'changes': changes}
    # Nothing touched the clauses again: the suspect text is still there word for word.
    status = 'UNFIXED' if out and not any(x['changes'] for x in out.values()) else 'CHECK'
    return {'candidate_id': s['id'], 'fix_status': status, 'clauses': out}


PROMPT = """A suspected weakness was introduced into 3GPP TS {spec} by CR {cr} (version {v}).
Below are the later edits to the clauses it concerns, with the CRs that went into each version.
Decide whether the later edits repair the weakness:
FIXED: the weakness is gone; PARTIAL: some of it is repaired, some remains; UNFIXED: the edits do not address it.
fixing_cr: the WG tdoc (e.g. C1-255654) of the CR that made the repair, or "" if none.
Copy every evidence quote word for word from the edits below.

<suspect>
{w}
</suspect>

<later_edits>
{edits}
</later_edits>"""
SCHEMA = {'type': 'object', 'additionalProperties': False,
          'required': ['fix_status', 'fixing_cr', 'reason', 'evidence'],
          'properties': {
              'fix_status': {'enum': ['FIXED', 'PARTIAL', 'UNFIXED']},
              'fixing_cr': {'type': 'string'},
              'reason': {'type': 'string'},
              'evidence': {'type': 'array', 'items': {'type': 'object', 'additionalProperties': False,
                           'required': ['clause', 'quote'],
                           'properties': {'clause': {'type': 'string'}, 'quote': {'type': 'string'}}}}}}


def edits_text(t):
    out = []
    for c, x in t['clauses'].items():
        for ch in x['changes']:
            crs = '; '.join(f"{r['wg_tdoc']} \"{r['subject']}\"" for r in ch['crs'])
            out.append(f"[{c}] {ch['step']}  CRs: {crs}\n" + '\n'.join(f'- {l}' for l in ch['removed'])
                       + '\n' + '\n'.join(f'+ {l}' for l in ch['added']))
    return '\n\n'.join(out)


def ask_llm(s, t):
    """Turn a CHECK into FIXED / PARTIAL / UNFIXED. Same client setup as a/verify.py."""
    import anthropic
    prompt = PROMPT.format(spec=s['spec'], cr=s['cr_id'], v=dotted(s['introduced_version']),
                           w=json.dumps({k: s['raw'].get(k) for k in ('title', 'description', 'clause_at_cr')}, indent=1),
                           edits=edits_text(t))
    r = anthropic.Anthropic().beta.messages.create(
        model=os.environ['LLM_MODEL'], max_tokens=16000,
        betas=['server-side-fallback-2026-07-01'], fallbacks='default',
        output_config={'effort': 'high', 'format': {'type': 'json_schema', 'schema': SCHEMA}},
        messages=[{'role': 'user', 'content': prompt}])
    out = json.loads(next(b.text for b in r.content if b.type == 'text'))
    added = norm(edits_text(t))
    for e in out['evidence']: e['found'] = norm(e['quote']) in added
    if not all(e['found'] for e in out['evidence']): out['fix_status'] = 'UNCERTAIN'
    return out


def run(sid, llm=False):
    """One fix record: candidate_id, fix_status, fixing_cr (+ the evidence behind it)."""
    s = suspect(sid)
    t = track(s)
    rec = {'candidate_id': sid, 'fix_status': t['fix_status'], 'fixing_cr': '', 'clauses': t['clauses']}
    if llm and t['fix_status'] == 'CHECK': rec.update(ask_llm(s, t))
    return rec


if __name__ == '__main__':
    rec = run(sys.argv[1], '--llm' in sys.argv)
    print(f"{rec['candidate_id']}: {rec['fix_status']} {rec['fixing_cr']}")
    for c, x in rec['clauses'].items():
        print(f"  {c}  (latest with this clause: {x['latest']}, {len(x['changes'])} later change(s))")
        for ch in x['changes']:
            print(f"    {ch['step']}: -{len(ch['removed'])} +{len(ch['added'])} passages; top CRs: "
                  + ', '.join(f"{r['wg_tdoc']}({r['score']})" for r in ch['crs'][:3]))
