"""Cross-spec references: 'as specified in TS 38.331 [5]', 'clause 18 of TS 38.213 [6]', 'TS 23.501 [2], clause 5.8'.
Finds them in text and picks which version of the other spec to read next to spec@version: the newest version on disk
published by that version's date (dates come from the 3GPP archive, cached by tools/fetch_spec.py)."""
import datetime, functools, json, os, re
from common.data import ROOT, versions, vkey, snapshot

CACHE = os.path.join(ROOT, '..', 'cache', 'archive')
XREF = re.compile(r'(?:clauses?\s+(?P<c1>\d+(?:\.\d+)*[a-z]?)\s+(?:of|in)\s+)?(?:3GPP\s+)?TS\s+(?P<spec>\d{2}\.\d{3})'
                  r'(?:\s*\[\w+\])?(?:,?\s*clauses?\s+(?P<c2>\d+(?:\.\d+)*[a-z]?))?')
REF_LINE = re.compile(r'^\[(\w+)\]\s*3GPP\s+T[SR]\s+(\d{2}\.\d{3})', re.M)
SLACK = datetime.timedelta(days=30)  # specs of one plenary are published within a few weeks of each other


def xrefs(text, spec):
    """[(other spec, clause or None)] referenced in text, in order, without repeats; refs to `spec` itself are skipped."""
    out = []
    for m in XREF.finditer(text.replace('\xa0', ' ')):
        r = (m['spec'], m['c1'] or m['c2'])
        if m['spec'] != spec and r not in out: out.append(r)
    return out


@functools.cache
def references(spec, version):
    """{'5': '38.331', ...} from the spec's clause 2 (References)."""
    text = snapshot(spec, version).get('2', {}).get('text', '').replace('\xa0', ' ')
    return dict(REF_LINE.findall(text))


@functools.cache
def dates(spec):
    """{version: date} from the cached archive listing, {} if tools/fetch_spec.py never listed this spec."""
    path = os.path.join(CACHE, f'{spec}.json')
    if not os.path.exists(path): return {}
    return {v: datetime.date.fromisoformat(d) for v, d in json.load(open(path)).items()}


def target(other, spec, version):
    """The version of `other` that belongs next to spec@version: the newest one of the same release published by its
    date (+30 days). Several releases are maintained side by side, so a Rel-17 version pairs with Rel-17."""
    d, od = dates(spec).get(version), dates(other)
    ok = [v for v, when in od.items() if d and when <= d + SLACK]
    same = [v for v in ok if vkey(v)[0] == vkey(version)[0]]
    return max(same or ok, key=vkey) if ok else None


def aligned(other, spec, version):
    """(version of `other` on disk to read next to spec@version, exact?), or (None, False).
    Exact when target() is on disk; otherwise the on-disk version closest to it (or to spec@version) in the same release."""
    have, want = versions(other), target(other, spec, version)
    if want in have: return want, True
    near = vkey(want or version)
    same = [v for v in have if vkey(v)[0] == near[0]]
    if not same: return None, False
    return min(same, key=lambda v: abs(vkey(v)[1] - near[1])), False
