"""Ask an LLM "is this really a bug?", then check every quote exists in the spec.
Usage: python a/verify.py <id>, e.g. 2208966__c1/W1 or 24501-263762-A1-01"""
import json, os, re, sys
from p1_check import cr_versions, latest, snap
from common.data import SPECS, load_suspects
from common.retrieve import cr_change, retrieve

def cid(x): return x.get('weakness_id') or f"{x['task_id']}/{x['local_id']}"
def suspects(): return [(s, x['raw']) for s in SPECS for x in load_suspects(s)]
def version(s, x): return cr_versions(x['cr_id'], s)[1]
def clause_nums(x, spec):
    """Cited clauses; a clause the parser did not split out (5.5.1.3.6B, annex I.2.2) falls back to its parent."""
    out = set()
    for c in re.findall(r'\b(?:[A-Z]|\d+)(?:\.\w+)+\b', f"{x['clause_at_cr']} {x['clause_in_latest']} {x['description']}"):
        while c not in spec and ('.' in c or len(c) > 1): c = c[:-1].rstrip('.')
        if c in spec and ('.' in c or c.isalpha()): out.add(c)
    return out
PROMPT = """You review one suspected weakness in 3GPP TS {ts} v{v}, the version right after CR {cr}.
Many suspects are false alarms: the "missing" behavior is often stated in another clause. Read the cited clauses and the related passages from other clauses before deciding.
Verdicts: REAL, FALSE_POSITIVE, NOT_INTRODUCED_BY_CR, UNCERTAIN.
Categories: A1 two explicit statements contradict; A2 missing case or two readings; B1 a step cannot be carried out; B2 runs but breaks another rule.
Impact tier: 1 security guarantee fails; 2 service fails or recovery blocked; 3 wasted resources, energy or latency.
Copy every evidence quote word for word from the text below, and name the clause it is in.

<suspect>
{w}
</suspect>

<clauses version="{v}">
{clauses}
</clauses>

<related version="{v}" note="passages from other clauses picked by shared retrieval; why = reason picked">
{related}
</related>"""
SCHEMA = {'type': 'object', 'additionalProperties': False,
          'required': ['verdict', 'category', 'impact_tier', 'reason', 'evidence'],
          'properties': {
              'verdict': {'enum': ['REAL', 'FALSE_POSITIVE', 'NOT_INTRODUCED_BY_CR', 'UNCERTAIN']},
              'category': {'enum': ['A1', 'A2', 'B1', 'B2']},
              'impact_tier': {'enum': [1, 2, 3]},
              'reason': {'type': 'string'},
              'evidence': {'type': 'array', 'items': {'type': 'object', 'additionalProperties': False,
                           'required': ['clause', 'quote'],
                           'properties': {'clause': {'type': 'string'}, 'quote': {'type': 'string'}}}}}}


def norm(s): return ' '.join(s.split())


def check_quotes(evidence, spec):
    """Mark each quote found / not found in its clause's text."""
    for e in evidence: e['found'] = norm(e['quote']) in norm(spec.get(e['clause'], ''))
    return all(e['found'] for e in evidence)


def build(id_):
    s, w = next((s, x) for s, x in suspects() if cid(x) == id_)
    v = version(s, w)
    spec = snap(v, s)
    nums = clause_nums(w, spec)
    clauses = '\n\n'.join(f'[{c}]\n{spec[c]}' for c in sorted(nums))[:200_000]  # ~50k tokens
    return s, w, v, spec, PROMPT.format(ts=s, v=v, cr=w['cr_id'], w=json.dumps(w, indent=1), clauses=clauses, related=related(s, w, v, nums))


def related(s, w, v, nums, k=15):
    """Top-k passages outside the cited clauses (common/retrieve.py), seeded by the CR's edits in those clauses,
    else by the suspect's own text (one version step can bundle many CRs, so the whole step is too broad)."""
    try:
        ch = cr_change(s, w['cr_id']).only(nums)
        hits = retrieve(ch if ch.added else f"{w['title']} {w['description']}", s, v, k=k + 30)
    except (KeyError, FileNotFoundError, ValueError): return ''
    hits = [h for h in hits if h.passage.clause not in nums][:k]
    return '\n'.join(f'[{h.passage.clause}] {h.passage.text}  (why: {", ".join(h.reasons)})' for h in hits)


def run(id_):
    """One record in the group output format."""
    import anthropic
    s, w, v, spec, prompt = build(id_)
    r = anthropic.Anthropic().beta.messages.create(
        model=os.environ['LLM_MODEL'], max_tokens=16000,
        betas=['server-side-fallback-2026-07-01'], fallbacks='default',
        output_config={'effort': 'high', 'format': {'type': 'json_schema', 'schema': SCHEMA}},
        messages=[{'role': 'user', 'content': prompt}])
    out = json.loads(next(b.text for b in r.content if b.type == 'text'))
    if not check_quotes(out['evidence'], spec): out['verdict'] = 'UNCERTAIN'
    now = snap(latest(s), s)
    still = all(norm(e['quote']) in norm(now.get(e['clause'], '')) for e in out['evidence'])
    return {'candidate_id': id_, 'spec': s, 'cr_id': w['cr_id'], 'title': w['title'], **out, 'version': v,
            'fix_status': w['latest_status'] if still else 'CHECK_FIXED', 'reviewer': 'A'}


if __name__ == '__main__':
    print(json.dumps(run(sys.argv[1]), indent=1))
