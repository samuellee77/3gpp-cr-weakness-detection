"""P1: same field defined differently in two places (TS 38.321).
Usage: python a/p1_check.py <CR tdoc, e.g. 2208966 | all>"""
import collections, functools, glob, json, re, sys

S = 'data/26Fall-ProjectI/specs/'
D = S + '38321/'
BITS = re.compile(r'^- ?([^:\n]{2,80}):[^\n]*?(?:length|size) of the (?:\S+ )?field is (\d+) bits?', re.M)
TEXT_RANGE = re.compile(r'from (\d+) to (\d+)')
ROW_RANGE = re.compile(r'^(\d+)\s*[-–]\s*(\d+) \|', re.M)


def tag(v): return 'v' + '_'.join(f'{int(x):02d}' for x in v.lstrip('Vv').split('.'))
def dotted(t): return '.'.join(str(int(x)) for x in t[1:].split('_'))
def tags(spec): return sorted(p.split('/')[-2] for p in glob.glob(f'{S}{spec}/snapshots/*/clauses.jsonl'))
def latest(spec='38321'): return dotted(tags(spec)[-1])


@functools.cache
def snap(v, spec='38321'):
    d = {r['clause_num']: r['text'] for r in map(json.loads, open(f'{S}{spec}/snapshots/{tag(v)}/clauses.jsonl'))}
    if '1' not in d:  # partial snapshot (24.501 v20 docx holds only clauses 6+): take the rest from the previous version
        d = {**snap(dotted(max(t for t in tags(spec) if t < tag(v))), spec), **d}
    return d


CHANGES = [json.loads(l) for l in open(D + 'cr_clause_changes.jsonl')]
MISSING = {'2203553': ('16.7.0', '17.0.0'), '2314028': ('17.6.0', '18.0.0')}  # not in cr_clause_changes; from CRDB_20260925.xlsx
def cr_rows(cr): return [r for r in CHANGES if cr in (r['source_doc'] or '')]
def cr_versions(cr): return MISSING.get(cr) or (cr_rows(cr)[0]['from_version'], cr_rows(cr)[0]['to_version'])


def conflicts(clauses):
    """{key: detail} for bit-length mismatches across clauses and text-vs-table range mismatches."""
    out, bits = {}, collections.defaultdict(set)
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
    a, b = cr_versions(cr)
    now = latest()
    before, after, last = (conflicts(snap(v)) for v in (a, b, now))
    touched = {r['clause_num'] for r in cr_rows(cr)}
    print(f'CR {cr}: {a} -> {b}, latest {now}')
    for k in after.keys() - before.keys():
        if not any((c + '.').startswith(t + '.') for t in touched for c in re.findall(r'\b\d+(?:\.\w+)+', after[k])): continue
        print(f"  INTRODUCED  {after[k]}  [{'UNFIXED' if k in last else 'FIXED'} in {now}]")


if __name__ == '__main__':
    if sys.argv[1] != 'all': report(sys.argv[1])
    else:
        crs = {re.search(r'R2-(\d+)', r['source_doc']).group(1) for r in CHANGES if re.search(r'R2-(\d+)', r.get('source_doc') or '')}
        for cr in sorted(crs): report(cr)
