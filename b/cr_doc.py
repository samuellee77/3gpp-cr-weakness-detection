"""What a CR itself edited, from the tracked changes (w:ins / w:del) in its .docx.
A 24.501 version step holds 100+ CRs, so a snapshot diff alone mixes in other CRs' edits.
Old binary .doc files (most of 33.501) cannot be read; edited() returns None for them.
Usage: python b/cr_doc.py <spec> <CR tdoc>"""
import functools, glob, os, re, sys, zipfile
import xml.etree.ElementTree as ET
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from common.data import ROOT, SPECS

W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'


def key(text):
    """Match key for a paragraph: docx drops the tab after '1)', snapshots keep a space, so ignore whitespace."""
    return re.sub(r'\s+', '', text.lower())[:100]


def path(spec, cr):
    hits = [p for p in glob.glob(os.path.join(ROOT, f'{SPECS[spec]}_project', 'CR', '*'))
            if re.search(rf'(?<!\d){cr}(?!\d)', os.path.basename(p))]
    return next((p for p in hits if p.endswith('.docx')), hits[0] if hits else None)


@functools.cache
def edited(spec, cr):
    """{key: paragraph text as it reads after the CR} for paragraphs with an insertion or deletion; None if unreadable."""
    p = path(spec, cr)
    if not p or not p.endswith('.docx'): return None
    root = ET.fromstring(zipfile.ZipFile(p).read('word/document.xml'))
    out = {}
    for para in root.iter(W + 'p'):
        changed = [t.text for tag in ('ins', 'del') for e in para.iter(W + tag)
                   for t in e.iter() if t.tag in (W + 't', W + 'delText') and (t.text or '').strip()]
        if changed:
            after = ''.join(t.text or '' for t in para.iter(W + 't'))   # inserted text is in w:t, deleted in w:delText
            if after.strip(): out[key(after)] = after
    return out


if __name__ == '__main__':
    e = edited(*sys.argv[1:3])
    print(f'{path(*sys.argv[1:3])}: ' + ('unreadable (.doc)' if e is None else f'{len(e)} edited paragraphs'))
    for t in list((e or {}).values())[:10]: print('  ', t[:120])
