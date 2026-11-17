"""Download spec versions from the 3GPP archive and parse them into our snapshot format.
Archive: https://www.3gpp.org/ftp/Specs/archive/<series>_series/<spec>/<spec>-<code>.zip, where the code is the version
in base 36 (18.2.0 -> 'i20', 15.10.0 -> 'fa0'). Parsing reuses the Drive's spec_tools (s02_parse_snapshots.parse_docx),
so the output matches data/.../specs/<spec>/snapshots/vXX_XX_XX/clauses.jsonl, plus the unnumbered message / IE
headings of 38.331 (see _heading).
Usage: python tools/fetch_spec.py 38.331 --list            # versions in the archive
       python tools/fetch_spec.py 38.331 18.1.0 18.2.0 latest
       python tools/fetch_spec.py 38.331 --refetch 18.2.0   # parse again versions already on disk"""
import io, json, os, re, sys, urllib.request, zipfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from common.data import ROOT, dotted, tag, vkey
from common.xref import CACHE

sys.path.insert(0, os.path.join(ROOT, 'spec_tools'))
import s02_parse_snapshots  # noqa: E402

_numbered, _last = s02_parse_snapshots.parse_heading_text, ['']


def _heading(text):
    """parse_heading_text, plus the unnumbered '–<tab>SIB1' headings 38.331 uses for every message and IE in clause 6.
    spec_tools drops the text under such a heading (ASN.1 and field descriptions); here it becomes clause
    '<last numbered clause>.<name>', e.g. '6.3.1.SIB1', so parent_of() still finds 6.3.1."""
    parsed = _numbered(text)
    if parsed: _last[0] = parsed[0]; return parsed
    m = re.match(r'^[–-]\s*([A-Za-z][\w-]*)', text.strip())
    return (f'{_last[0]}.{m[1]}', m[1]) if m and _last[0] else None


s02_parse_snapshots.parse_heading_text = _heading


def parse_docx(path, cfg):
    _last[0] = ''
    return s02_parse_snapshots.parse_docx(path, cfg)

ARCHIVE = 'https://www.3gpp.org/ftp/Specs/archive'
B36 = '0123456789abcdefghijklmnopqrstuvwxyz'
PARSING = {'parsing': {'heading_style_prefix': 'Heading', 'max_heading_level': 9,  # same as spec_tools/config.yaml
                       'skip_before_first_match': True, 'void_title_pattern': r'(?i)^\s*\(?void\)?\s*$'}}


def get(url, timeout=300):
    """GET with a browser-like user agent (the archive answers 403 to Python's default one)."""
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (spec-fetcher)'})
    return urllib.request.urlopen(req, timeout=timeout).read()


def folder(spec): return f"{ARCHIVE}/{spec.split('.')[0]}_series/{spec}/"
def code(v): return ''.join(B36[x] for x in vkey(v))
def from_code(c): return '.'.join(str(B36.index(ch)) for ch in c)


def archive_versions(spec):
    """Dotted versions the archive holds for a spec, oldest first (3-character codes only). Also caches their
    publication dates in data/cache/archive/<spec>.json, which common/xref.py uses to align versions across specs."""
    html = get(folder(spec), 60).decode('utf-8', 'replace')
    rows = re.findall(rf"{spec.replace('.', '')}-([0-9a-z]{{3}})\.zip</a>\s*</td>\s*<td[^>]*>\s*(\d{{4}})/(\d\d)/(\d\d)", html)
    found = {from_code(c): f'{y}-{m}-{d}' for c, y, m, d in rows}
    os.makedirs(CACHE, exist_ok=True)
    with open(os.path.join(CACHE, f'{spec}.json'), 'w') as f: json.dump(found, f, indent=0, sort_keys=True)
    return sorted(found, key=vkey)


def fetch(spec, v):
    """Download one version, parse its .docx and write clauses.jsonl; returns the clause count."""
    out_dir = os.path.join(ROOT, 'specs', spec.replace('.', ''), 'snapshots', tag(v))
    out = os.path.join(out_dir, 'clauses.jsonl')
    if os.path.exists(out): return None
    url = f"{folder(spec)}{spec.replace('.', '')}-{code(v)}.zip"
    z = zipfile.ZipFile(io.BytesIO(get(url)))
    docx = [n for n in z.namelist() if n.lower().endswith('.docx')]
    if not docx: raise ValueError(f'{url}: no .docx inside ({z.namelist()})')
    os.makedirs(out_dir, exist_ok=True)
    src = os.path.join(out_dir, 'source.docx')
    with open(src, 'wb') as f: f.write(z.read(max(docx, key=lambda n: z.getinfo(n).file_size)))
    clauses = parse_docx(src, PARSING)
    os.remove(src)  # ~5-10 MB a version and only needed to parse; the archive keeps it
    with open(out, 'w', encoding='utf-8') as f: f.writelines(json.dumps(c, ensure_ascii=False) + '\n' for c in clauses)
    return len(clauses)


if __name__ == '__main__':
    spec, *wanted = sys.argv[1:]
    refetch = '--refetch' in wanted
    wanted = [w for w in wanted if w != '--refetch']
    have = archive_versions(spec)
    if refetch:
        from common.data import versions
        wanted = wanted or versions(spec)
        for v in wanted:
            out = os.path.join(ROOT, 'specs', spec.replace('.', ''), 'snapshots', tag(dotted(v)), 'clauses.jsonl')
            if os.path.exists(out): os.remove(out)
    if wanted == ['--list']: print(' '.join(have)); sys.exit()
    for v in (have[-1] if w == 'latest' else dotted(w) for w in wanted):
        if v not in have: print(f'{spec} {v}: not in the archive'); continue
        try: n = fetch(spec, v)
        except Exception as e: print(f'{spec} {v}: FAILED {e}', flush=True); continue
        print(f'{spec} {v}: ' + ('already there' if n is None else f'{n} clauses'), flush=True)
