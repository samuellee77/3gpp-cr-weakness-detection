"""Split clause text into passages: the unit everyone retrieves, quotes and compares.
Snapshot text has one paragraph per line; field definitions ('- LCID: ...'), branch lines ('1> if ...')
and table rows ('23-38 | ...') stay whole, plain paragraphs are split into sentences."""
import functools, re
from dataclasses import dataclass
from common.data import snapshot

SENT = re.compile(r'(?<=[.;])\s+(?=[A-Z])')
BRANCH = re.compile(r'^(\d+)>\s')
FIELD = re.compile(r'^-\s?[^:\n]{1,80}:\s')
CAPTION = re.compile(r'^Table (\S+?):')


@dataclass(frozen=True)
class Passage:
    spec: str       # '38.321'
    version: str    # '17.0.0': the version the text is from, never 'latest'
    clause: str     # '5.4.4'
    pid: str        # '38.321@17.0.0#5.4.4#12': stable id
    text: str       # exact text, so quotes can be checked against it
    kind: str       # 'sentence' | 'field' | 'branch' | 'table_row'
    depth: int = 0  # branch level for 'N>' lines, else 0
    pos: int = 0    # index within the clause
    table: str = '' # for table rows: the table id from the caption line above, e.g. '6.2.4-1'


def split(text):
    """[(kind, depth, table, text)] for one clause body."""
    out, table = [], ''
    for line in filter(None, (l.strip() for l in text.split('\n'))):
        if ' | ' in line and not BRANCH.match(line):
            out.append(('table_row', 0, table, line))
            continue
        table = m[1] if (m := CAPTION.match(line)) else ''
        if m := BRANCH.match(line): out.append(('branch', int(m[1]), '', line))
        elif FIELD.match(line): out.append(('field', 0, '', line))
        else: out += [('sentence', 0, '', s) for s in SENT.split(line)]
    return out


@functools.cache
def corpus(spec, version):
    """All passages of one spec at one version, in document order."""
    return tuple(Passage(spec, version, c, f'{spec}@{version}#{c}#{i}', t, kind, depth, i, table)
                 for c, r in snapshot(spec, version).items()
                 for i, (kind, depth, table, t) in enumerate(split(r['text'])))


@functools.cache
def by_clause(spec, version):
    """{clause: [Passage]} for one version."""
    out = {}
    for p in corpus(spec, version): out.setdefault(p.clause, []).append(p)
    return out
