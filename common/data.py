"""Shared loaders for the Drive data (unzipped into data/, see README)."""
import collections, functools, glob, json, os, re

ROOT = os.path.join(os.path.dirname(__file__), '..', 'data', '26Fall-ProjectI')
SPECS = {'38.321': '38321', '24.501': '24501', '33.501': '33501'}
MISSING = {('38.321', '2203553'): ('16.7.0', '17.0.0'), ('38.321', '2314028'): ('17.6.0', '18.0.0'),  # not in cr_clause_changes; from CRDB_20260925.xlsx
           ('38.331', '2406043'): ('18.1.0', '18.2.0'), ('38.331', '2405979'): ('18.1.0', '18.2.0')}  # 38.331 example CRs (UAV CR4693, eRedCap CR4729)


def spec_dir(spec): return os.path.join(ROOT, 'specs', spec.replace('.', ''))  # also specs fetched by tools/fetch_spec.py
def vkey(v): return tuple(int(x) for x in dotted(v).split('.'))
def tag(v): return 'v' + '_'.join(f'{x:02d}' for x in vkey(v))


def dotted(v):
    """'v17_00_00', 'V17.00.00' or '17.0.0' -> '17.0.0'."""
    return '.'.join(str(int(x)) for x in re.split(r'[._]', v.lstrip('vV')))


@functools.cache
def versions(spec):
    """Versions that have a parsed snapshot, oldest first (some folders only hold a PDF)."""
    paths = glob.glob(os.path.join(spec_dir(spec), 'snapshots', '*', 'clauses.jsonl'))
    return sorted((dotted(os.path.basename(os.path.dirname(p))) for p in paths), key=vkey)


def latest(spec): return versions(spec)[-1]


@functools.cache
def snapshot(spec, v):
    """{clause_num: clause record} for one version; records carry 'text', 'parent', 'content_hash'."""
    path = os.path.join(spec_dir(spec), 'snapshots', tag(v), 'clauses.jsonl')
    return {r['clause_num']: r for r in map(json.loads, open(path))}


@functools.cache
def _cr_rows(spec):
    path = os.path.join(spec_dir(spec), 'cr_clause_changes.jsonl')
    return [json.loads(l) for l in open(path)] if os.path.exists(path) else []


def cr_versions(spec, cr):
    """(before, after) versions for a CR tdoc number such as '2204250'.
    38.321 uses cr_clause_changes.jsonl; the other specs fall back to the suspect list."""
    pairs = collections.Counter((r['from_version'], r['to_version']) for r in _cr_rows(spec) if cr in r['source_doc'])
    if pairs: return pairs.most_common(1)[0][0]
    if (spec, cr) in MISSING: return MISSING[spec, cr]
    for s in load_suspects(spec):
        if s['cr_id'] == cr and s['base_version'] and s['introduced_version']:
            return dotted(s['base_version']), dotted(s['introduced_version'])
    raise KeyError(f'CR {cr} not found for {spec}')


def cr_clauses(spec, cr):
    """Clauses the CR cover page lists as affected (may be coarse, e.g. '6'); empty if unknown."""
    return sorted({r['clause_num'] for r in _cr_rows(spec) if cr in r['source_doc']})


@functools.cache
def load_suspects(spec):
    """The suspect list for one spec in one shape: the three JSON files name their fields differently."""
    rows = json.load(open(os.path.join(ROOT, f'{SPECS[spec]}_project', 'unfixed_weaknesses.json')))
    return [{'id': r.get('weakness_id') or f"{r['task_id']}/{r['local_id']}",
             'spec': spec, 'cr_id': r['cr_id'], 'category': r['category'], 'title': r['title'],
             'description': r['description'], 'clause_at_cr': r.get('clause_at_cr', ''),
             'base_version': r.get('base_version'), 'introduced_version': r.get('introduced_version'),
             'raw': r} for r in rows]
