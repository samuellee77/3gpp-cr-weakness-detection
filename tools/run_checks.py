"""Run P1, P2 and P3 on every candidate CR of every spec and write their finds to results_checks.jsonl.
A find counts for a CR only if it involves a clause that CR edited: the paragraphs its .docx tracked changes touch,
else the clauses its cover page lists, else every clause its version step changed (attribution says which).
Usage: python tools/run_checks.py [spec ...]   (default: 38.321 24.501 33.501)"""
import collections, functools, json, os, re, sys
ROOT = os.path.join(os.path.dirname(__file__), '..')
sys.path[:0] = [ROOT] + [os.path.join(ROOT, d) for d in ('a', 'b', 'c')]
from common.data import SPECS, cr_clauses, cr_versions, latest, load_suspects, snapshot
import cr_doc, p1_check, p2_check, p3_check

OUT = 'results/results_checks.jsonl'
CLAUSE = re.compile(r'\b\d+(?:\.\w+)+')


def text(spec, v): return p1_check.snap(v, spec)  # {clause: text}; fills 24.501 v20.x partial snapshots
def under(c, roots): return any((c + '.').startswith(r + '.') for r in roots)


@functools.cache
def finds(checker, spec, v):
    """{key: (detail, clauses involved)} for one checker on one version (cached: many CRs share versions)."""
    if checker == 'P1':
        return {k: (d, set(CLAUSE.findall(d))) for k, d in p1_check.conflicts(text(spec, v)).items()}
    if checker == 'P2':
        return {k: (d, {k[1]}) for k, d in p2_check.scan(snapshot(spec, v)).items()}
    return {k: (d, set(CLAUSE.findall(d))) for k, d in p3_check.conflicts(text(spec, v)).items()}


def still_there(checker, spec, key, clauses):
    """Is the find still present in the latest version? (P2 reads each clause's latest snapshot holding it.)"""
    if checker == 'P2': return key in p2_check.scan(p2_check.latest_view(spec, clauses))
    return key in finds(checker, spec, latest(spec))


@functools.cache
def own(spec, cr):
    """(clauses this CR edited, how we know): .docx tracked changes, else listed clauses, else the whole version step."""
    a, b = cr_versions(spec, cr)
    sa, sb = snapshot(spec, a), snapshot(spec, b)
    changed = {c for c, r in sb.items() if c not in sa or sa[c]['content_hash'] != r['content_hash']}
    keys = set(cr_doc.edited(spec, cr) or ())
    mine = {c for c in changed if any(cr_doc.key(line) in keys for line in sb[c]['text'].split('\n') if line.strip())}
    if mine: return mine, 'cr-docx'
    listed = cr_clauses(spec, cr)
    if listed and (mine := {c for c in changed if under(c, listed)}): return mine, 'listed-clauses'
    return changed, 'version-step'


WORD = re.compile(r'[A-Za-z0-9][A-Za-z0-9_]+')  # numbers count: '21-36' must match 'LCID from 21 to 36'
STOP = {'the', 'and', 'for', 'not', 'but', 'only', 'text', 'says', 'table', 'bits', 'cancels', 'missing', 'near-identical',
        'excludes', 'two', 'sibling', 'branches', 'test', 'else', 'with', 'this', 'that', 'shall', 'which'}


def words(s): return {w.lower() for w in WORD.findall(s)} - STOP


def owns(spec, cr, a, b, clauses, detail):
    """With the CR's .docx: did the CR itself edit a line, in the find's clauses, that changed between a and b and shares
    at least two words with the find? (Several CRs edit one clause per version; only the one that wrote the line counts.)"""
    keys = set(cr_doc.edited(spec, cr) or ())
    sa, sb, want = snapshot(spec, a), snapshot(spec, b), words(detail)
    for c in clauses:
        old = set(sa[c]['text'].split('\n')) if c in sa else set()
        for line in sb.get(c, {}).get('text', '').split('\n'):
            if line.strip() and line not in old and cr_doc.key(line) in keys and len(words(line) & want) >= 2: return True
    return False


def check(spec, cr):
    """Records for every P1/P2/P3 find this CR introduced in the clauses it edited."""
    a, b = cr_versions(spec, cr)
    mine, how = own(spec, cr)
    out = []
    for checker in ('P1', 'P2', 'P3'):
        before, after = finds(checker, spec, a), finds(checker, spec, b)
        for k in after.keys() - before.keys():
            detail, clauses = after[k]
            if not any(under(c, mine) for c in clauses): continue
            if how == 'cr-docx' and not owns(spec, cr, a, b, clauses, detail): continue
            out.append({'id': f'{checker}/{spec}/{cr}/{len(out) + 1}', 'spec': spec, 'cr_id': cr, 'checker': checker,
                        'finding': detail, 'clauses': sorted(clauses), 'before': a, 'version': b,
                        'fix_status': 'UNFIXED' if still_there(checker, spec, k, clauses) else 'FIXED', 'attribution': how})
    return out


if __name__ == '__main__':
    specs = sys.argv[1:] or list(SPECS)
    rows, errors = [], collections.Counter()
    for spec in specs:
        for cr in sorted({x['cr_id'] for x in load_suspects(spec)}):
            try: rows += check(spec, cr)
            except Exception as e: errors[f'{spec} {type(e).__name__}: {e}'[:120]] += 1
    keep = [l for l in open(OUT) if json.loads(l)['spec'] not in specs] if os.path.exists(OUT) else []
    with open(OUT, 'w') as f: f.writelines(keep + [json.dumps(r) + '\n' for r in rows])
    for (s, ch), n in sorted(collections.Counter((r['spec'], r['checker']) for r in rows).items()): print(f'{s} {ch}: {n} finds')
    for e, n in errors.items(): print(f'ERROR x{n}: {e}')
    print(f'{len(rows)} finds -> {OUT}')
