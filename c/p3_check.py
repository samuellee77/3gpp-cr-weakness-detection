"""P3: paired cancellation rules that list different MAC CEs (TS 38.321).
A rule like "All pending SR(s) ... triggered according to the BSR procedure (clause 5.4.5) shall be
cancelled when ... this PDU includes a Long or Short BSR MAC CE" depends on the cited clause's own
cancellation rule; a CR that adds a MAC CE to one list but not the other leaves a state uncancelled.
Usage: python c/p3_check.py <CR tdoc, e.g. 2204250>"""
import os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'a'))  # shared helpers live in a/ for now
from p1_check import cr_versions, latest, snap

SENT = re.compile(r'(?<=\.)\s+(?=[A-Z])')
CANCEL = re.compile(r'^(.*?) shall be cancelled.*?this PDU includes (.+?MAC CE)(?: which| that|\.|$)', re.S)
CITE = re.compile(r'\((?:see )?clause ([\d.]+)\)')
ITEM_SEP = re.compile(r',\s*(?:or |and )?|\s+(?:or|and)\s+')
ARTICLE = re.compile(r'^(?:the corresponding |the |an |a )')


def mac_ces(phrase):
    """'a Long, Extended Long, Short, or Extended Short BSR MAC CE' -> {'Long BSR', 'Extended Long BSR', ...}"""
    items = [ARTICLE.sub('', i.strip()).removesuffix(' MAC CE') for i in ITEM_SEP.split(phrase) if i.strip()]
    head = items[-1].split()[-1]
    return frozenset(i if i.split()[-1] == head else f'{i} {head}' for i in items)


def rules(clauses):
    """[(clause, cited clause or None, MAC CE set)] for every 'shall be cancelled when ... includes' sentence."""
    out = []
    for c, t in clauses.items():
        for s in SENT.split(' '.join(t.split())):
            m = CANCEL.match(s)
            if m:
                cite = CITE.search(m[1])
                out.append((c, cite and cite[1], mac_ces(m[2])))
    return out


def conflicts(clauses):
    """{key: detail} for dependent cancellation rules whose MAC CE list differs from the cited clause's rule."""
    rs, out = rules(clauses), {}
    for c, cited, ces in rs:
        own = [x for d, k, x in rs if d == cited and k is None and x & ces]
        if not own: continue
        base = max(own, key=lambda x: len(x & ces))
        if base != ces:
            missing = ', '.join(sorted(base - ces)) or '-'
            out[('cancel', c, cited)] = f'{c} cancels on {{{", ".join(sorted(ces))}}} but {cited} on {{{", ".join(sorted(base))}}} (missing in {c}: {missing})'
    return out


if __name__ == '__main__':
    a, b = cr_versions(sys.argv[1])
    now = latest()
    before, after, last = (conflicts(snap(v)) for v in (a, b, now))
    print(f'CR {sys.argv[1]}: {a} -> {b}, latest {now}')
    for k in after.keys() - before.keys():
        print(f"  INTRODUCED  {after[k]}  [{'UNFIXED: ' + last[k] if k in last else 'FIXED'} in {now}]")
