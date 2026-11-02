"""Ask an LLM the P2 question for one suspect: in the branch groups its CR edited, do the cases overlap,
leave a gap, or override each other? Quotes are checked against the spec text, as in a/verify.py.
Context = each edited group with the conditions it sits under, before and after the CR, plus related
passages from common.retrieve (so "it is covered elsewhere" can be seen).
Usage: python b/verify_p2.py <suspect id, e.g. 24501-233975-A2-01>"""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.dirname(__file__))
from common.data import cr_versions, snapshot
from common.retrieve import cr_change, norm, retrieve
from fix_track import clauses_of, suspect
from p2_check import changed_groups, rules

MAX_GROUPS, K = 8, 10
PROMPT = """You review one suspected weakness in 3GPP TS {spec} v{v}, the version right after CR {cr}.
Your focus is P2, branches and applicable conditions: under what conditions does each edited rule run?
Check the edited branch groups below for
  OVERLAP   two sibling cases can both be true and prescribe different behavior
  GAP       a reachable situation is covered by no case (including cases the CR added to one list but not its sibling)
  OVERRIDE  an 'else' / 'otherwise' / later branch silently cancels or overwrites an earlier one
  NONE      the conditions are complete and exclusive, or the issue is resolved by text in another clause
Many suspects are false alarms: the "missing" case is often handled in another clause. Read the related passages first.
Judge only what CR {cr} introduced: compare BEFORE and AFTER.
Verdicts: REAL, FALSE_POSITIVE, NOT_INTRODUCED_BY_CR, UNCERTAIN.
Categories: A1 two explicit statements contradict; A2 missing case or two readings; B1 a step cannot be carried out; B2 runs but breaks another rule.
Impact tier: 1 security guarantee fails; 2 service fails or recovery blocked; 3 wasted resources, energy or latency.
Copy every evidence quote word for word from the AFTER text or the related passages, with its clause number.

<suspect>
{w}
</suspect>

<mechanical_flags>
{flags}
</mechanical_flags>

<edited_branch_groups>
{groups}
</edited_branch_groups>

<related_passages version="{v}">
{related}
</related_passages>"""
SCHEMA = {'type': 'object', 'additionalProperties': False,
          'required': ['verdict', 'category', 'p2_issue', 'impact_tier', 'reason', 'evidence'],
          'properties': {
              'verdict': {'enum': ['REAL', 'FALSE_POSITIVE', 'NOT_INTRODUCED_BY_CR', 'UNCERTAIN']},
              'category': {'enum': ['A1', 'A2', 'B1', 'B2']},
              'p2_issue': {'enum': ['OVERLAP', 'GAP', 'OVERRIDE', 'NONE']},
              'impact_tier': {'enum': [1, 2, 3]},
              'reason': {'type': 'string'},
              'evidence': {'type': 'array', 'items': {'type': 'object', 'additionalProperties': False,
                           'required': ['clause', 'quote'],
                           'properties': {'clause': {'type': 'string'}, 'quote': {'type': 'string'}}}}}}


def show(group):
    return '\n'.join(x.text for x in group) or '(none)'


def build(s):
    """(prompt, after-version snapshot) for one suspect, or (None, None) if its CR edited no branch group."""
    spec, cr = s['spec'], s['cr_id']
    a, b = cr_versions(spec, cr)
    clauses = clauses_of(s)
    gs = changed_groups(spec, cr, clauses)[:MAX_GROUPS]
    if not gs: return None, None
    snap = snapshot(spec, b)
    blocks = []
    for c, old, new in gs:
        under = '\n'.join(p.text for p in new[0].path()) or '(top level)'
        blocks.append(f'[{c}]\nUNDER:\n{under}\nBEFORE (v{a}):\n{show(old)}\nAFTER (v{b}):\n{show(new)}')
    before = {k for c in clauses if c in snapshot(spec, a) for k in rules(c, snapshot(spec, a)[c]['text'])}
    flags = [d for c in clauses if c in snap for k, d in rules(c, snap[c]['text']).items() if k not in before]
    hits = retrieve(cr_change(spec, cr).only(clauses), spec, b, K)
    related = '\n'.join(f'[{h.passage.clause}] {h.passage.text}' for h in hits)
    w = {k: s['raw'].get(k) for k in ('title', 'category', 'description', 'clause_at_cr')}
    return PROMPT.format(spec=spec, v=b, cr=cr, w=json.dumps(w, indent=1), flags='\n'.join(flags) or '(none)',
                         groups='\n\n'.join(blocks), related=related), snap


def check_quotes(evidence, snap):
    """Mark each quote found / not found in its clause's text."""
    for e in evidence: e['found'] = norm(e['quote']) in norm(snap.get(e['clause'], {}).get('text', ''))
    return all(e['found'] for e in evidence)


def run(sid):
    """P2 judgement for one suspect, or None if P2 does not apply (no edited branch group)."""
    import anthropic
    s = suspect(sid)
    prompt, snap = build(s)
    if prompt is None: return None
    r = anthropic.Anthropic().beta.messages.create(
        model=os.environ['LLM_MODEL'], max_tokens=16000,
        betas=['server-side-fallback-2026-07-01'], fallbacks='default',
        output_config={'effort': 'high', 'format': {'type': 'json_schema', 'schema': SCHEMA}},
        messages=[{'role': 'user', 'content': prompt}])
    out = json.loads(next(b.text for b in r.content if b.type == 'text'))
    if not check_quotes(out['evidence'], snap): out['verdict'] = 'UNCERTAIN'
    return out


if __name__ == '__main__':
    if '--prompt' in sys.argv: print(build(suspect(sys.argv[1]))[0])
    else: print(json.dumps(run(sys.argv[1]), indent=1))
