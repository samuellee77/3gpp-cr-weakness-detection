"""CRDB_20260925.xlsx, filtered to our three specs and cached as JSONL (the sheet XML is ~500 MB).
The CRDB has no clause column: it says which CRs went into which version, not what they touched.
Usage: python b/crdb.py [spec]   (first run builds data/cache/crdb.jsonl, ~1-2 min)"""
import functools, json, os, sys, zipfile
import xml.etree.ElementTree as ET
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from common.data import ROOT, SPECS, dotted, vkey

XLSX = os.path.join(ROOT, 'CRDB_20260925.xlsx')
CACHE = os.path.join(ROOT, '..', 'cache', 'crdb.jsonl')
NS = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
COLS = {'A': 'spec', 'B': 'cr_number', 'C': 'revision', 'D': 'subject', 'F': 'wg_status', 'H': 'tsg_status',
        'K': 'wg_tdoc', 'L': 'category', 'M': 'release', 'N': 'version_current', 'O': 'version_new', 'P': 'date'}


def _strings(z):
    out = []
    for _, e in ET.iterparse(z.open('xl/sharedStrings.xml')):
        if e.tag == NS + 'si':
            out.append(''.join(t.text or '' for t in e.iter(NS + 't')))
            e.clear()
    return out


def build():
    """Stream the sheet once and keep only rows for 38.321 / 24.501 / 33.501."""
    z = zipfile.ZipFile(XLSX)
    ss, rows = _strings(z), []
    for _, e in ET.iterparse(z.open('xl/worksheets/sheet1.xml')):
        if e.tag != NS + 'row': continue
        rec = {}
        for c in e.iter(NS + 'c'):
            col = c.get('r').rstrip('0123456789')
            v = c.find(NS + 'v')
            if col in COLS and v is not None:
                rec[COLS[col]] = ss[int(v.text)] if c.get('t') == 's' else v.text
        if rec.get('spec') in SPECS: rows.append(rec)
        e.clear()
    os.makedirs(os.path.dirname(CACHE), exist_ok=True)
    with open(CACHE, 'w') as f:
        for r in rows: f.write(json.dumps(r) + '\n')


@functools.cache
def crs(spec):
    """All CRDB rows for one spec. 'version_new' is the spec version the CR went into ('' if never implemented)."""
    if not os.path.exists(CACHE): build()
    return [r for r in map(json.loads, open(CACHE)) if r['spec'] == spec]


def implemented(r): return r.get('tsg_status', '').lower() in ('agreed', 'approved') and bool(r.get('version_new'))


def into(spec, v):
    """CRs implemented in exactly version v of spec."""
    v = dotted(v)
    return [r for r in crs(spec) if implemented(r) and _same(r['version_new'], v)]


def _same(a, b):
    try: return vkey(a) == vkey(b)
    except ValueError: return False


def find(spec, cr):
    """CRDB rows whose CR number or WG tdoc matches, e.g. '2098', '7190' or '263762' (tdoc C1-263762)."""
    return [r for r in crs(spec) if r.get('cr_number', '').lstrip('0') == cr.lstrip('0') or r.get('wg_tdoc', '').split('-')[-1] == cr]


if __name__ == '__main__':
    spec = sys.argv[1] if len(sys.argv) > 1 else '24.501'
    rows = crs(spec)
    print(f'{spec}: {len(rows)} CRDB rows, {sum(map(implemented, rows))} implemented')
    for r in rows[:5]: print(' ', r)
