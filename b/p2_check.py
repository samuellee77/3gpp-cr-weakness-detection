"""P2: branches and applicable conditions. Under what conditions does a rule run, and do the sibling cases
overlap, leave a gap, or override each other?
Two branch styles are parsed into one tree:
  38.321 / 38.331:  '1> if ...', '2> else if ...', '2> else:'
  24.501 / 33.501:  'a) If ...', '1) if ...', 'i) if ...'  (letter > digit > roman)
Mechanical rules (flagged before/after/latest like p1 and p3):
  else-after-ifs  ('N>' style only) an 'else if' / 'else' follows two or more plain 'if' siblings whose last two
                  test nearly the same thing (e.g. 'not configured with two TAGs' / 'configured with two TAGs'), so
                  they read as one chain, yet the else only excludes the last one and the earlier 'if' can fire
                  together with it (CR2098, TS 38.321 5.2). Independent 'if's before an else are normal 3GPP style,
                  and in 'a) 1) i)' lists 'otherwise' means 'none of the above', so neither is flagged.
  same-condition  two sibling branches test the same complete condition
Usage: python b/p2_check.py <spec> <CR tdoc>       e.g. 38.321 2506229
       python b/p2_check.py <suspect id>             branch groups the suspect's CR changed in its clauses"""
import os, re, sys
from dataclasses import dataclass, field
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.dirname(__file__))
from common.data import cr_versions, snapshot
from common.retrieve import norm
from cr_doc import edited, key
from fix_track import clauses_of, last_seen, suspect

ARROW = re.compile(r'^(\d+)>\s*(.*)')
ITEM = re.compile(r'^([a-z]{1,4}|\d{1,2})\)\s+(.*)')
ROMAN = {'i', 'ii', 'iii', 'iv', 'v', 'vi', 'vii', 'viii', 'ix', 'x', 'xi', 'xii'}
KIND = re.compile(r'^(else if|elseif|otherwise,? if|else|otherwise|if|when|unless)\b[,:]?\s*', re.I)
COND_END = re.compile(r'[,:;]\s*(?:the (?:UE|MAC entity|network|AMF|SMF)\b|then\b|it\b).*$|:\s*$')
OPEN_END = re.compile(r'\b(?:and|or)\s*:?$')      # 'if X and:' continues in its children
TOKEN = re.compile(r'[a-z0-9-]+')
CHAIN = 0.6                                       # CR2098's two TAG branches score 0.70


def similarity(a, b):
    """Token Jaccard of two conditions."""
    x, y = set(TOKEN.findall(a)), set(TOKEN.findall(b))
    return len(x & y) / len(x | y) if x | y else 0


@dataclass
class Branch:
    clause: str
    line: int          # index of the line in the clause text
    depth: int
    kind: str          # 'if' | 'elif' | 'else' | 'item' (a list item that is not a condition)
    text: str          # the whole line
    cond: str          # normalized condition ('' for else / item)
    children: list = field(default_factory=list)
    parent: 'Branch' = field(default=None, repr=False)
    start: bool = False  # first of a new list: numbering restarts ('a)', '1)', 'i)') or prose came before it

    def path(self):
        """Enclosing branches, outermost first: the conditions this branch already sits under."""
        out, p = [], self.parent
        while p: out, p = [p] + out, p.parent
        return out


def _kind(body):
    m = KIND.match(body)
    if not m: return 'item', ''
    k = m[1].lower()
    k = 'elif' if k.startswith(('else if', 'elseif', 'otherwise')) and 'if' in k else 'else' if k in ('else', 'otherwise') else 'if'
    cond = '' if k == 'else' else norm(COND_END.sub('', body[m.end():]))
    return k, cond


def _item_depth(marker, prev_letter):
    """'a)' -> 1, '1)' -> 2, 'i)' -> 3; 'i)' right after 'h)' is a letter."""
    if marker.isdigit(): return 2
    if marker in ROMAN and not (len(marker) == 1 and prev_letter == chr(ord(marker) - 1)): return 3
    return 1


def parse(clause, text):
    """Top-level Branch list for one clause; children hang off their parent branch."""
    root, stack, prev_letter, prose = [], [], '', True
    for i, line in enumerate(l.strip() for l in text.split('\n')):
        if not line: continue
        if m := ARROW.match(line): depth, body, first = int(m[1]), m[2], False
        elif m := ITEM.match(line):
            depth = _item_depth(m[1], prev_letter)
            if depth == 1: prev_letter = m[1]
            body, first = m[2], m[1] in ('a', '1', 'i')
        else:
            prose = True
            continue
        k, cond = _kind(body)
        while stack and stack[-1].depth >= depth: stack.pop()
        b = Branch(clause, i, depth, k, line, cond, parent=stack[-1] if stack else None,
                   start=first or (prose and not stack))
        prose = False
        (stack[-1].children if stack else root).append(b)
        stack.append(b)
    return root


def groups(branches):
    """Every sibling list in the tree (each is one place where cases are chosen).
    Children of one parent can hold several lists; a restart splits them."""
    out, cur = [], []
    for b in branches:
        if b.start and cur: out, cur = out + [cur], []
        cur.append(b)
    out += [cur] if cur else []
    for b in branches: out += groups(b.children)
    return out


def _short(s, n=90): return s if len(s) <= n else s[:n] + '...'


def rules(clause, text):
    """{key: detail} of mechanical P2 flags in one clause. Keys use branch text, not line numbers,
    so the same flag matches across versions."""
    out = {}
    for sib in groups(parse(clause, text)):
        run = []                                     # plain 'if' siblings since the last else / non-if
        for b in sib:
            if not ARROW.match(b.text): run = []
            elif b.kind == 'if': run.append(b)
            elif b.kind in ('elif', 'else'):
                if len(run) >= 2 and (s := similarity(run[-2].cond, run[-1].cond)) >= CHAIN:
                    out[('else-after-ifs', clause, norm(b.text)[:120])] = (
                        f'{clause}: "{_short(b.text)}" only excludes "{_short(run[-1].text, 60)}", '
                        f'not the near-identical "{_short(run[-2].text, 60)}" (similarity {s:.2f}), which can also fire')
                run = [] if b.kind == 'else' else run[-1:]
            else: run = []
        seen = {}
        for b in sib:
            if b.kind in ('if', 'elif') and len(b.cond) > 15 and not OPEN_END.search(b.cond):
                if b.cond in seen:
                    out[('same-condition', clause, b.cond[:120])] = f'{clause}: two sibling branches test "{_short(b.cond)}"'
                seen[b.cond] = b
    return out


def scan(snap, clauses=None):
    return {k: d for c, r in snap.items() if clauses is None or c in clauses for k, d in rules(c, r['text']).items()}


def latest_view(spec, clauses):
    """{clause: record} using, for each clause, the latest snapshot that holds it (24.501 v20.x is partial)."""
    out = {}
    for c in clauses:
        v = last_seen(spec, c)
        if v: out[c] = snapshot(spec, v)[c]
    return out


def check(spec, cr):
    """[(detail, 'FIXED' | 'UNFIXED')] for P2 flags the CR introduced."""
    a, b = cr_versions(spec, cr)
    before, after = scan(snapshot(spec, a)), scan(snapshot(spec, b))
    new = {k: d for k, d in after.items() if k not in before}
    last = scan(latest_view(spec, {k[1] for k in new}))
    return a, b, [(d, 'UNFIXED' if k in last else 'FIXED') for k, d in new.items()]


def changed_groups(spec, cr, clauses):
    """[(clause, before sibling list, after sibling list)] for branch groups the CR edited in the given clauses.
    A group is matched across versions by a line it shares; these are what the LLM step judges.
    When the CR .docx is readable, only groups holding a paragraph the CR itself edited are kept."""
    a, b = cr_versions(spec, cr)
    sa, sb = snapshot(spec, a), snapshot(spec, b)
    mine = edited(spec, cr)
    out = []
    for c in clauses:
        if c not in sb: continue
        old = groups(parse(c, sa[c]['text'])) if c in sa else []
        old_lines = {norm(x.text) for g in old for x in g}
        for g in groups(parse(c, sb[c]['text'])):
            if len(g) < 2 and not any(x.kind != 'item' for x in g): continue
            if all(norm(x.text) in old_lines for x in g) and any(
                    [norm(y.text) for y in o] == [norm(x.text) for x in g] for o in old): continue
            if mine is not None and not any(key(x.text) in mine for x in g): continue
            base = next((o for o in old if {norm(y.text) for y in o} & {norm(x.text) for x in g}), [])
            out.append((c, base, g))
    return out


if __name__ == '__main__':
    if len(sys.argv) == 3:
        spec, cr = sys.argv[1:]
        a, b, found = check(spec, cr)
        print(f'CR {cr} ({spec}): {a} -> {b}')
        for d, st in found: print(f'  INTRODUCED  {d}  [{st}]')
    else:
        s = suspect(sys.argv[1])
        cs = clauses_of(s)
        print(f"{s['id']} ({s['spec']}, CR {s['cr_id']}): clauses {cs}")
        for c, old, new in changed_groups(s['spec'], s['cr_id'], cs):
            print(f'  [{c}] branch group changed ({len(old)} -> {len(new)} siblings)')
            for p in new[0].path(): print(f'    under: {_short(p.text, 110)}')
            for x in new: print(f'    {"+" if norm(x.text) not in {norm(y.text) for y in old} else " "} {x.kind:<4} {_short(x.text, 110)}')
