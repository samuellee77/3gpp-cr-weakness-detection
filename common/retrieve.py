"""Shared retrieval (v0): given a CR, find the spec passages needed to judge it.
Channels: terms (same identifiers), citations ('clause X' in either direction), structure (same/parent clause).
See docs/retrieval_design.md. Usage: python -m common.retrieve <CR tdoc> [k]"""
import math, re, sys, unicodedata
from dataclasses import dataclass, field, replace
from common.data import cr_clauses, cr_versions, snapshot
from common.passages import Passage, by_clause, corpus
from common.xref import aligned, xrefs

STOP = {'The', 'A', 'An', 'All', 'Each', 'This', 'That', 'If', 'When', 'For', 'And', 'Or'}
IDENT = re.compile(r'\b[a-z][a-z0-9]*(?:-[A-Za-z0-9]+)+\b|\b[a-z]+[A-Z][A-Za-z0-9]*(?:-[A-Za-z0-9]+)*\b'  # sr-ProhibitTimer, timeAlignmentTimer
                   r'|\b[A-Z][a-z]+(?:[A-Z][a-z0-9]+){2,}\b')                                    # VarMeasReportList (38.331 UE variables, IEs)
MAC_CE = re.compile(r'\b((?:[A-Z][\w-]*\s+){0,3}[A-Z][\w-]*)\s+MAC CE\b')                              # Extended Short BSR MAC CE
FIELD_NAME = re.compile(r'^-\s?([A-Z][^:\n]{1,60}):\s')                                                 # - Cell info IDij: ...
MESSAGE = re.compile(r'\b[A-Z]{4,}(?: [A-Z]{4,})+\b')                                                   # DEREGISTRATION REQUEST, not 'MAC PDU'
CLAUSE_REF = re.compile(r'\bclauses? (\d+(?:\.\d+)*[a-z]?)(?![\w.]*\s+(?:of|in) (?:TS|\[))')          # local refs only
TABLE_REF = re.compile(r'\bTables? (\d+(?:\.\d+)*-\d+[a-z]?)')                                          # Tables 6.2.4-1
ROW_KEY = re.compile(r'^(\d+)(?:\s*[-–]\s*(\d+))?\s*\|')                                                # '23-38 | ...'
RRF_K = 60


def norm(s): return ' '.join(unicodedata.normalize('NFKC', s).lower().split())


def extract_terms(texts):
    """Identifiers worth searching for, in first-seen order."""
    out = []
    for t in texts:
        found = [m for m in IDENT.findall(t) if re.search(r'[A-Z0-9]', m)]
        for m in MAC_CE.findall(t):
            words = [w for w in m.split() if w not in STOP]
            if words: found += [' '.join(words) + ' MAC CE', words[-1] + ' MAC CE']
        found += FIELD_NAME.findall(t) + MESSAGE.findall(t)
        out += [f.strip() for f in found if f.strip() not in out]
    return list(dict.fromkeys(out))


def refs(text): return set(CLAUSE_REF.findall(text))


@dataclass
class Change:
    spec: str
    cr: str
    before: str
    after: str
    clauses: list            # clauses the CR changed (in the 'after' version)
    added: list              # passages in 'after' that are not in 'before' (same clause)
    removed: list            # passages in 'before' that are not in 'after'
    terms: list = field(default_factory=list)

    def only(self, clauses):
        """The same change restricted to some clauses, e.g. the clause a suspect is about."""
        keep = lambda ps: [p for p in ps if p.clause in clauses]
        added, removed = keep(self.added), keep(self.removed)
        return replace(self, clauses=[c for c in self.clauses if c in clauses], added=added, removed=removed,
                       terms=extract_terms(p.text for p in added + removed))


def cr_change(spec, cr):
    """What a CR edited, from the snapshot diff of its before/after versions.
    One version step can hold several CRs: for 38.321 only clauses under the CR's listed clauses are kept
    (listed clauses can be coarse, e.g. '6', so they are treated as prefixes)."""
    before, after = cr_versions(spec, cr)
    a, b = snapshot(spec, before), snapshot(spec, after)
    changed = [c for c, r in b.items() if c not in a or a[c]['content_hash'] != r['content_hash']]
    listed = cr_clauses(spec, cr)
    if listed: changed = [c for c in changed if any(c == p or c.startswith(p + '.') for p in listed)]
    pa, pb = by_clause(spec, before), by_clause(spec, after)
    added, removed = [], []
    for c in changed:
        old, new = {norm(p.text) for p in pa.get(c, [])}, {norm(p.text) for p in pb.get(c, [])}
        added += [p for p in pb.get(c, []) if norm(p.text) not in old]
        removed += [p for p in pa.get(c, []) if norm(p.text) not in new]
    return Change(spec, cr, before, after, changed, added, removed, extract_terms(p.text for p in added + removed))


@dataclass
class Hit:
    passage: Passage
    score: float
    reasons: list


def _seeds(query, version):
    """(seed passages, terms, clauses) for a Change, a Passage or free text."""
    if isinstance(query, Change):
        seeds = query.added if query.after == version else []
        return seeds, query.terms, set(query.clauses)
    if isinstance(query, Passage):
        return [query], extract_terms([query.text]), {query.clause}
    return [], extract_terms([query]), refs(query)


def _defines(p): return FIELD_NAME.findall(p.text) if p.kind == 'field' else []


def _terms(ps, seeds, terms):
    """Passages sharing identifiers with the query; rarer identifiers count more.
    A field the query (re)defines ('- Cell info IDij: ...') puts other definitions of that field first."""
    if not terms: return []
    redefined = {n for s in seeds for n in _defines(s)}
    texts = [norm(p.text) for p in ps]
    df = {t: sum(norm(t) in x for x in texts) for t in terms}
    idf = lambda t: math.log(len(ps) / df[t]) if df.get(t) else 0
    scored = []
    for p, x in zip(ps, texts):
        hit = [t for t in terms if df[t] and norm(t) in x]
        same = [n for n in _defines(p) if n in redefined]
        if hit: scored.append((sum(map(idf, same)), sum(map(idf, hit)), p,
                               [f'defines:{n}' for n in same] + [f'term:{t}' for t in hit]))
    return [(p, r) for *_, p, r in sorted(scored, key=lambda s: (-s[0], -s[1]))]


def _numbers(texts): return {int(n) for t in texts for n in re.findall(r'\b\d+\b', t)}


def _row_hits(row, nums):
    """How many query numbers fall inside a table row's index or index range."""
    m = ROW_KEY.match(row.text)
    if not m: return 0
    lo, hi = int(m[1]), int(m[2] or m[1])
    return sum(lo <= n <= hi for n in nums)


def _citations(ps, seeds, clauses, terms):
    """Passages that cite a changed clause, rows of tables the change cites, then passages of clauses the change cites."""
    texts = [p.text for p in seeds]
    cited = set().union(*map(refs, texts)) - clauses if seeds else set()
    tables = {t for x in texts for t in TABLE_REF.findall(x)}
    nums = _numbers(texts)
    overlap = lambda p: -sum(norm(t) in norm(p.text) for t in terms)
    incoming = [(p, [f'cites:{c}' for c in sorted(refs(p.text) & clauses)]) for p in ps
                if p.clause not in clauses and refs(p.text) & clauses]
    rows = [(p, [f'table:{p.table}']) for p in ps if p.kind == 'table_row' and p.table in tables]
    outgoing = [(p, [f'cited:{p.clause}']) for p in ps if p.clause in cited]
    return (sorted(incoming, key=lambda h: overlap(h[0]))
            + sorted(rows, key=lambda h: (-_row_hits(h[0], nums), h[0].pos))
            + sorted(outgoing, key=lambda h: (overlap(h[0]), h[0].pos)))


def _structure(spec, version, seeds, clauses):
    """Unchanged passages of the changed clauses (nearest to an edit first), then their parent clauses."""
    snap, groups = snapshot(spec, version), by_clause(spec, version)
    out = []
    for c in sorted(clauses):
        pos = [s.pos for s in seeds if s.clause == c] or [0]
        same = sorted(groups.get(c, []), key=lambda p: min(abs(p.pos - x) for x in pos))
        out += [(p, ['same-clause']) for p in same]
    for parent in sorted({snap[c]['parent'] for c in clauses if c in snap and snap[c]['parent']} - clauses):
        out += [(p, [f'parent:{parent}']) for p in groups.get(parent, [])]
    return out


def _xrefs(spec, version, texts, terms, per=8):
    """Passages of other specs the query refers to ('clause 18 of TS 38.213 [6]', 'as specified in TS 38.331 [5]'),
    read at the version aligned with spec@version (common/xref.py): the cited clause and its subclauses, else the
    passages sharing the referencing text's identifiers. Specs not fetched yet are skipped."""
    out = []
    for t in texts:
        local = extract_terms([t]) or terms
        for other, clause in xrefs(t, spec):
            v, exact = aligned(other, spec, version)
            if v is None or (not clause and not local): continue
            tag = f"xref:{other}{' ' + clause if clause else ''}@{v}{'' if exact else '~'}"
            ops = corpus(other, v)
            if clause:
                part = [p for p in ops if p.clause == clause or p.clause.startswith(clause + '.')]
                ranked = sorted(part, key=lambda p: -sum(norm(x) in norm(p.text) for x in local))
            else:  # Scope, References and the Change history annex name every spec, term and CR: they match anything
                titles = snapshot(other, v)
                ranked = [p for p, _ in _terms([p for p in ops if p.clause not in ('1', '2')
                                                and 'change history' not in titles[p.clause]['clause_title'].lower()], [], local)]
            out += [(p, [tag]) for p in ranked[:per]]
    return out


def retrieve(query, spec, version, k=20, exclude=(), cross_spec=True):
    """Top-k passages of spec@version related to a Change, a Passage or free text, plus (cross_spec) passages of other
    specs it refers to. The query's own passages are not returned. Rankings are merged by reciprocal rank fusion."""
    ps = corpus(spec, version)
    seeds, terms, clauses = _seeds(query, version)
    skip = {p.pid for p in seeds} | set(exclude)
    channels = [_terms(ps, seeds, terms), _citations(ps, seeds, clauses, terms), _structure(spec, version, seeds, clauses)]
    if cross_spec: channels.append(_xrefs(spec, version, [p.text for p in seeds] or [query if isinstance(query, str) else ''], terms))
    hits = {}
    for ranked in channels:
        for rank, (p, why) in enumerate((h for h in ranked if h[0].pid not in skip), 1):
            h = hits.setdefault(p.pid, Hit(p, 0.0, []))
            h.score += 1 / (RRF_K + rank)
            h.reasons += [w for w in why if w not in h.reasons]
    return sorted(hits.values(), key=lambda h: -h.score)[:k]


if __name__ == '__main__':
    ch = cr_change('38.321', sys.argv[1])
    print(f'CR {ch.cr}: {ch.before} -> {ch.after}, clauses {ch.clauses}, {len(ch.added)} added / {len(ch.removed)} removed')
    print('terms:', ', '.join(ch.terms[:15]))
    for h in retrieve(ch, '38.321', ch.after, int(sys.argv[2]) if len(sys.argv) > 2 else 10):
        where = h.passage.clause if h.passage.spec == '38.321' else f'{h.passage.spec} {h.passage.clause}'
        print(f'{h.score:.4f} {where:<16} {",".join(h.reasons)[:60]:<60} {h.passage.text[:90]}')
