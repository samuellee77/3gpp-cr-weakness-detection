"""P3: state that is started or triggered but not released.
1. Paired cancellation rules (TS 38.321): a rule like "All pending SR(s) ... triggered according to the BSR procedure
   (clause 5.4.5) shall be cancelled when ... this PDU includes a Long or Short BSR MAC CE" depends on the cited clause's
   own cancellation rule; a CR that adds a MAC CE to one list but not the other leaves a state uncancelled.
2. Timer lifecycles (any spec, e.g. TS 24.501 T3xxx): a timer some clause starts, but that no clause stops, or whose
   expiry nothing handles. A timer with a row in a timers table (start / normal stop / on expiry columns) is covered.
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


T = r'T\d{3,4}'
STARTS = re.compile(rf'\b(?:re)?starts?\s+(?:the\s+)?(?:timers?\s+)?({T})\b', re.I)
STOPS = re.compile(rf'\bstop(?:s|ped)?\s+(?:the\s+)?(?:timers?\s+)?((?:{T}(?:,\s*|\s+and\s+|\s+or\s+)?)+)|\b({T})\b[^.\n]{{0,40}}\bstopped\b', re.I)
EXPIRES = re.compile(rf'\bexpir(?:y|ation|es|ed)\b[^.\n]{{0,40}}?\b({T})\b|\b({T})\b[^.\n]{{0,20}}\bexpir', re.I)
TABLE_ROW = re.compile(rf'^({T})\s*\|', re.M)


def timers(clauses):
    """{key: detail} for timers started somewhere but never stopped, or with no expiry handling, in this version."""
    started, stopped, expired = {}, set(), set()
    for c, t in clauses.items():
        for x in STARTS.findall(t): started.setdefault(x, set()).add(c)
        for lst, one in STOPS.findall(t): stopped |= set(re.findall(T, lst)) | ({one} - {''})
        for a, b in EXPIRES.findall(t): expired |= {a, b} - {''}
        stopped |= set(TABLE_ROW.findall(t)); expired |= set(TABLE_ROW.findall(t))
    out = {}
    for x, where in started.items():
        cl = ', '.join(sorted(where)[:4]) + (' ...' if len(where) > 4 else '')
        if x not in stopped: out[('timer-no-stop', x)] = f'timer {x} is started in {cl} but no clause stops it'
        if x not in expired: out[('timer-no-expiry', x)] = f'timer {x} is started in {cl} but no clause says what happens on its expiry'
    return out


def conflicts(clauses):
    """{key: detail} for dependent cancellation rules whose MAC CE list differs from the cited clause's rule,
    and for timers with an incomplete lifecycle."""
    rs, out = rules(clauses), timers(clauses)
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
