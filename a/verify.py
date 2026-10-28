"""Ask an LLM "is this really a bug?", then check every quote exists in the spec.
Usage: python a/verify.py <task_id>/<local_id>, e.g. 2208966__c1/W1"""
import json, os, re, sys
from p1_check import cr_versions, snap

W = 'data/26Fall-ProjectI/38321_project/unfixed_weaknesses.json'
PROMPT = """You review one suspected weakness in 3GPP TS 38.321 v{v}, the version right after CR {cr}.
Many suspects are false alarms: the "missing" behavior is often stated in another clause. Read all clauses below before deciding.
Verdicts: REAL, FALSE_POSITIVE, NOT_INTRODUCED_BY_CR, UNCERTAIN.
Categories: A1 two explicit statements contradict; A2 missing case or two readings; B1 a step cannot be carried out; B2 runs but breaks another rule.
Impact tier: 1 security guarantee fails; 2 service fails or recovery blocked; 3 wasted resources, energy or latency.
Copy every evidence quote word for word from the clauses below.

<suspect>
{w}
</suspect>

<clauses version="{v}">
{clauses}
</clauses>"""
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


def build(cid):
    w = next(x for x in json.load(open(W)) if f"{x['task_id']}/{x['local_id']}" == cid)
    v = cr_versions(w['cr_id'])[1]
    spec = snap(v)
    nums = set(re.findall(r'\b\d+(?:\.\w+)+\b', w['clause_at_cr'] + ' ' + w['clause_in_latest'] + ' ' + w['description']))
    clauses = '\n\n'.join(f'[{c}]\n{spec[c]}' for c in sorted(nums & spec.keys()))
    return w, v, spec, PROMPT.format(v=v, cr=w['cr_id'], w=json.dumps(w, indent=1), clauses=clauses)


def run(cid):
    """One record in the group output format."""
    import anthropic
    w, v, spec, prompt = build(cid)
    r = anthropic.Anthropic().beta.messages.create(
        model=os.environ['LLM_MODEL'], max_tokens=16000,
        betas=['server-side-fallback-2026-07-01'], fallbacks='default',
        output_config={'effort': 'high', 'format': {'type': 'json_schema', 'schema': SCHEMA}},
        messages=[{'role': 'user', 'content': prompt}])
    out = json.loads(next(b.text for b in r.content if b.type == 'text'))
    if not check_quotes(out['evidence'], spec): out['verdict'] = 'UNCERTAIN'
    return {'candidate_id': cid, **out, 'version': v, 'fix_status': w['latest_status'], 'reviewer': 'A'}


if __name__ == '__main__':
    print(json.dumps(run(sys.argv[1]), indent=1))
