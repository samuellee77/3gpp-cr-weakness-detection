"""P1: same field defined differently in two places (TS 38.321).
Usage: python a/p1_check.py <CR tdoc, e.g. 2208966 | all>"""
import collections, functools, json, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from common.data import _cr_rows, cr_clauses, snapshot, versions, vkey
from common.data import cr_versions as _cr_versions, latest as _latest

BITS = re.compile(r'^- ?([^:\n]{2,80}):[^\n]*?(?:length|size) of the (?:\S+ )?field is (\d+) bits?', re.M)
TEXT_RANGE = re.compile(r'from (\d+) to (\d+)')
ROW_RANGE = re.compile(r'^(\d+)\s*[-–]\s*(\d+) \|', re.M)
OUT = 'results/results_A.jsonl'


# Thin wrappers over common/data.py (c/p3_check.py imports these names)
def latest(spec='38.321'): return _latest(spec)
def cr_versions(cr, spec='38.321'): return _cr_versions(spec, cr)


@functools.cache
def snap(v, spec='38.321'):
    """{clause: text}. 24.501 v20.x snapshots hold only clauses 6+, so the rest comes from the previous version."""
    d = {c: r['text'] for c, r in snapshot(spec, v).items()}
    if '1' not in d: d = {**snap(max((x for x in versions(spec) if x < v), key=vkey), spec), **d}
    return d


# NAS (24.501): a message table row '<IEI> | <IE name> | <type>' + '<IE clause> | M/O/C | <format> | <length>', and the
# IE's own clause: 'is a type 4 information element with a minimum length of 3 octets and a maximum length of 15 octets'
IE_ROW = re.compile(r'^(?:[0-9A-F]{1,2}-?|C-)?\s*\|\s*([^|\n]+?)\s*\|\s*[^|\n]*\n(\d+(?:\.\d+)+)\s*\|\s*[MOC]\s*\|'
                    r'\s*(TLV-E|LV-E|TLV|LV|TV|V|T)\s*\|\s*(\d+)(?:-(\d+|n))?\s*$', re.M)
IE_DEF = re.compile(r'is a type [46] information element with (?:a )?minimum length of (\d+) octets? and a maximum length of (\d+|n) octets?')


def ie_lengths(clauses):
    """{key: detail} where a message table gives an IE a length its own definition does not allow.
    LV / LV-E rows carry no IEI, so they are one octet shorter; 'n' (no fixed maximum) matches anything."""
    defs, out = {}, {}
    for c, t in clauses.items():
        if m := IE_DEF.search(t.replace('\xa0', ' ')): defs[c] = (int(m[1]), m[2])
    for c, t in clauses.items():
        for name, ref, fmt, lo, hi in IE_ROW.findall(t):
            if ref not in defs: continue
            adj, (dlo, dhi) = (1 if fmt in ('LV', 'LV-E') else 0), defs[ref]
            hi_ok = 'n' in (hi, dhi) or int(hi or lo) == int(dhi) - adj
            if int(lo) != dlo - adj or not hi_ok:
                out[('ielen', c, ref, name)] = f'"{name}": {fmt} {lo}-{hi or lo} octets in {c}, but {ref} defines {dlo}-{dhi}'
    return out


def conflicts(clauses):
    """{key: detail} for bit-length mismatches across clauses, text-vs-table range mismatches and NAS IE lengths."""
    out, bits = ie_lengths(clauses), collections.defaultdict(set)
    for c, t in clauses.items():
        for name, n in BITS.findall(t): bits[name.strip()].add((int(n), c))
        rows = {(int(a), int(b)) for a, b in ROW_RANGE.findall(t)}
        for a, b in {(int(a), int(b)) for a, b in TEXT_RANGE.findall(t)} - rows:
            same = [r for r in rows if r[1] - r[0] == b - a]
            if same:
                x, y = min(same, key=lambda r: abs(r[0] - a))
                out[('range', c, a, b)] = f'{c}: text says {a}-{b}, table says {x}-{y}'
    for name, s in bits.items():
        if len({n for n, _ in s}) > 1: out[('bits', name)] = f'"{name}": ' + ', '.join(f'{n} bits in {c}' for n, c in sorted(s))
    return out


def report(cr):
    """Print the conflicts a CR introduced; return them as records for results_A.jsonl."""
    a, b = cr_versions(cr)
    now = latest()
    before, after, last = (conflicts(snap(v)) for v in (a, b, now))
    touched = cr_clauses('38.321', cr)
    print(f'CR {cr}: {a} -> {b}, latest {now}')
    out = []
    for k in after.keys() - before.keys():
        if not any((c + '.').startswith(t + '.') for t in touched for c in re.findall(r'\b\d+(?:\.\w+)+', after[k])): continue
        fix = 'UNFIXED' if k in last else 'FIXED'
        print(f"  INTRODUCED  {after[k]}  [{fix} in {now}]")
        out.append({'candidate_id': f'P1/{cr}/{len(out) + 1}', 'spec': '38.321', 'cr_id': cr, 'title': after[k],
                    'verdict': 'NEW_P1', 'category': 'A1', 'impact_tier': None, 'reason': 'p1_check: same field or range defined differently',
                    'evidence': [], 'version': b, 'fix_status': fix, 'reviewer': 'A'})
    return out


if __name__ == '__main__':
    if sys.argv[1] != 'all': report(sys.argv[1])
    else:  # every 38.321 CR; new finds go to results_A.jsonl (replacing earlier P1 rows) for the manual check
        crs = {m[1] for r in _cr_rows('38.321') if (m := re.search(r'R2-(\d+)', r.get('source_doc') or ''))}
        found = [x for cr in sorted(crs) for x in report(cr)]
        old = [l for l in open(OUT) if not l.startswith('{"candidate_id": "P1/')] if os.path.exists(OUT) else []
        open(OUT, 'w').writelines(old + [json.dumps(x) + '\n' for x in found])
