"""P1: same field defined differently in two places (TS 38.321).
Usage: python a/p1_check.py <CR tdoc, e.g. 2208966>"""
import collections, glob, json, re, sys

D = 'data/26Fall-ProjectI/specs/38321/'
BITS = re.compile(r'^- ?([^:\n]{2,80}):[^\n]*?(?:length|size) of the (?:\S+ )?field is (\d+) bits?', re.M)
TEXT_RANGE = re.compile(r'from (\d+) to (\d+)')
ROW_RANGE = re.compile(r'^(\d+)\s*[-–]\s*(\d+) \|', re.M)


def tag(v): return 'v' + '_'.join(f'{int(x):02d}' for x in v.split('.'))
def snap(v): return {r['clause_num']: r['text'] for r in map(json.loads, open(f'{D}snapshots/{tag(v)}/clauses.jsonl'))}
def latest(): return '.'.join(str(int(x)) for x in sorted(glob.glob(D + 'snapshots/*/clauses.jsonl'))[-1].split('/')[-2][1:].split('_'))


def cr_versions(cr):
    for r in map(json.loads, open(D + 'cr_clause_changes.jsonl')):
        if cr in r['source_doc']: return r['from_version'], r['to_version']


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


if __name__ == '__main__':
    a, b = cr_versions(sys.argv[1])
    now = latest()
    before, after, last = (conflicts(snap(v)) for v in (a, b, now))
    print(f'CR {sys.argv[1]}: {a} -> {b}, latest {now}')
    for k in after.keys() - before.keys():
        print(f"  INTRODUCED  {after[k]}  [{'UNFIXED' if k in last else 'FIXED'} in {now}]")
