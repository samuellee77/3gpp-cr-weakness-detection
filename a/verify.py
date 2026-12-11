"""Ask an LLM "is this really a bug?", then check every quote exists in the spec.
Usage: python a/verify.py <id>, e.g. 2208966__c1/W1 or 24501-263762-A1-01"""
import collections, functools, json, os, re, sys
from p1_check import cr_versions, latest, snap
from common.data import SPECS, load_suspects
from common.llm import ask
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
Verdicts:
- REAL: the weakness is in the text and the CR introduced it. An ambiguity or a missing case is itself a weakness (A2): if the text supports two readings with different behaviour, the verdict is REAL, not UNCERTAIN.
- FALSE_POSITIVE: the text (this clause, another clause, or a related passage) already settles the question.
- NOT_INTRODUCED_BY_CR: the weakness exists, but the text was already like this before the CR.
- UNCERTAIN: only when the text you were given is not enough to decide, e.g. the deciding rule is in another spec that is not shown.
Categories: A1 two explicit statements contradict; A2 missing case or two readings; B1 a step cannot be carried out; B2 runs but breaks another rule.
Impact tier: 1 security guarantee fails; 2 service fails or recovery blocked; 3 wasted resources, energy or latency.
Copy every evidence quote word for word from the text below, and name the clause it is in.

<suspect>
{w}
</suspect>

<clauses version="{v}">
{clauses}
</clauses>

<related version="{v}" note="passages from other clauses, and from other specs ([TS xx.xxx clause], at the version matching this one), picked by shared retrieval; why = reason picked">
{related}
</related>

<checker_findings note="what the deterministic checkers flagged for this CR: P1 = same field, range or IE length defined differently; P2 = overlapping or missing branch conditions; P3 = state or timer not released. Leads to check against the text, not proof; they may concern a different issue than the suspect">
{checks}
</checker_findings>"""
CHECKS = 'results/results_checks.jsonl'  # written by tools/run_checks.py


@functools.cache
def checker_finds():
    """{(spec, cr_id): [P1/P2/P3 records]}; empty if tools/run_checks.py has not been run."""
    out = collections.defaultdict(list)
    if os.path.exists(CHECKS):
        for r in map(json.loads, open(CHECKS)): out[(r['spec'], r['cr_id'])].append(r)
    return out


def checks_text(s, cr):
    rows = checker_finds().get((s, cr), [])
    return '\n'.join(f"[{r['checker']}] {r['finding']} (clauses {', '.join(r['clauses'])}; {r['fix_status']} in the latest version)"
                     for r in rows) or 'none'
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


MARKS = str.maketrans({'‘': "'", '’': "'", '“': '"', '”': '"', '–': '-', '—': '-'})
LEVEL = re.compile(r'(?:^|(?<=\s))\d+>\s')  # branch markers '3> ': models often copy the words but not the level
def norm(s): return ' '.join(LEVEL.sub('', s.translate(MARKS)).split())


def clause_of(label, spec):
    """Snapshot clause for a model label such as '5.1.1 NOTE 2', '5.4.4.5(c)' or '6.1.3.29 Fi': the leading number, else its parent."""
    c = re.split(r'[\s(]', label.strip())[0]
    while c not in spec and '.' in c: c = c.rsplit('.', 1)[0]
    return c


def check_quotes(evidence, spec):
    """Mark each quote found / not found word for word in this version: in its labelled clause, else in any clause
    (the label is then wrong, the quote is still real). 'found_in' names the clause it was found in."""
    text = {c: norm(t) for c, t in spec.items()}
    for e in evidence:
        q, c = norm(e['quote']), clause_of(e['clause'], spec)
        e['found_in'] = c if q in text.get(c, '') else next((k for k, t in text.items() if q in t), None)
        e['found'] = e['found_in'] is not None
    return all(e['found'] for e in evidence)


def build(id_):
    s, w = next((s, x) for s, x in suspects() if cid(x) == id_)
    v = version(s, w)
    spec = snap(v, s)
    nums = clause_nums(w, spec)
    clauses = '\n\n'.join(f'[{c}]\n{spec[c]}' for c in sorted(nums))[:200_000]  # ~50k tokens
    rel, other = related(s, w, v, nums)
    # quotes may come from another spec's passage: its clause joins the text the quote check searches
    return s, w, v, {**spec, **other}, PROMPT.format(ts=s, v=v, cr=w['cr_id'], w=json.dumps(w, indent=1), clauses=clauses,
                                                     related=rel, checks=checks_text(s, w['cr_id']))


def label(p, s):
    """'5.4.4' for the spec under review, 'TS 38.331 5.3.7.3' for a passage of another spec."""
    return p.clause if p.spec == s else f'TS {p.spec} {p.clause}'


def related(s, w, v, nums, k=15):
    """Top-k passages outside the cited clauses (common/retrieve.py), seeded by the CR's edits in those clauses,
    else by the suspect's own text (one version step can bundle many CRs, so the whole step is too broad).
    Returns the prompt text and {label: clause text} for the other specs' clauses it shows."""
    try:
        ch = cr_change(s, w['cr_id']).only(nums)
        hits = retrieve(ch if ch.added else f"{w['title']} {w['description']}", s, v, k=k + 30)
    except (KeyError, FileNotFoundError, ValueError): return '', {}
    hits = [h for h in hits if h.passage.spec != s or h.passage.clause not in nums][:k]
    other = {label(h.passage, s): snap(h.passage.version, h.passage.spec)[h.passage.clause] for h in hits if h.passage.spec != s}
    return '\n'.join(f'[{label(h.passage, s)}] {h.passage.text}  (why: {", ".join(h.reasons)})' for h in hits), other


def run(id_):
    """One record in the group output format."""
    s, w, v, spec, prompt = build(id_)
    out = ask(prompt, SCHEMA)
    out['llm_verdict'] = out['verdict']  # kept even when the quote check overrides it
    if not check_quotes(out['evidence'], spec): out['verdict'] = 'UNCERTAIN'
    now = snap(latest(s), s)
    still = all(norm(e['quote']) in norm(now.get(e.get('found_in') or e['clause'], ''))
                for e in out['evidence'] if not (e.get('found_in') or '').startswith('TS '))  # fix status: this spec's text only
    return {'candidate_id': id_, 'spec': s, 'cr_id': w['cr_id'], 'title': w['title'], **out, 'version': v,
            'fix_status': w['latest_status'] if still else 'CHECK_FIXED', 'reviewer': 'A',
            'checker_finds': len(checker_finds().get((s, w['cr_id']), [])),
            'xref_clauses': sorted(k for k in spec if k.startswith('TS '))}


if __name__ == '__main__':
    print(json.dumps(run(sys.argv[1]), indent=1))
