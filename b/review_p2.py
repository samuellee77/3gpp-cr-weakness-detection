"""Manual review of P2 finds in results_checks.jsonl (written by tools/run_checks.py).
The same find is often attributed to several CRs of one version step, so finds are grouped by their text.
Usage: python b/review_p2.py list            numbered unique finds: rule, clause, version, CRs, fix status
       python b/review_p2.py show <n>        the find + the branch lines around it in the spec version it appeared in
       python b/review_p2.py sheet           -> p2_review.csv (one row per unique find, fill in verdict / note)
b/p2_review_old_rule.csv is the hand check of the 36 finds of the rules before the '; or' / complement fix."""
import collections, csv, json, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from common.data import snapshot

QUOTE = re.compile(r'"([^"]{8,}?)(?:\.\.\.)?"')


def finds():
    rows = [json.loads(l) for l in open('results/results_checks.jsonl')]
    groups = collections.defaultdict(list)
    for r in rows:
        if r['checker'] == 'P2': groups[(r['spec'], r['finding'])].append(r)
    return [(spec, f, rs) for (spec, f), rs in sorted(groups.items(), key=lambda g: (g[0][0], g[1][0]['version'], g[0][1]))]


def rule(f): return 'else-after-ifs' if 'only excludes' in f else 'same-condition'


def show(spec, f, rs, width=12):
    r = rs[0]
    print(f'[{rule(f)}] {spec} {r["version"]} (before {r["before"]})  fix={r["fix_status"]}  CRs={",".join(x["cr_id"] for x in rs)}')
    print(f'  {f}\n')
    clause = r['clauses'][0]
    lines = snapshot(spec, r['version']).get(clause, {}).get('text', '').split('\n')
    keys = [q.strip()[:50].lower() for q in QUOTE.findall(f)]
    hits = [i for i, l in enumerate(lines) if any(k and k in l.lower() for k in keys)]
    if not hits: print('  (branch lines not found in the snapshot text)'); return
    for i in range(max(0, min(hits) - width), min(len(lines), max(hits) + width + 1)):
        print(f'{">>" if i in hits else "  "} {lines[i][:220]}')


if __name__ == '__main__':
    cmd, fs = (sys.argv[1] if len(sys.argv) > 1 else 'list'), finds()
    if cmd == 'list':
        for n, (spec, f, rs) in enumerate(fs, 1):
            print(f'{n:3} {rule(f):15} {rs[0]["version"]:8} {rs[0]["fix_status"]:8} {len(rs)} CR  {f[:110]}')
    elif cmd == 'show':
        show(*fs[int(sys.argv[2]) - 1])
    elif cmd == 'sheet':
        with open('results/p2_review.csv', 'w', newline='') as fh:
            w = csv.writer(fh)
            w.writerow(['n', 'rule', 'spec', 'clause', 'version', 'fix_status', 'crs', 'finding', 'verdict', 'note'])
            for n, (spec, f, rs) in enumerate(fs, 1):
                w.writerow([n, rule(f), spec, rs[0]['clauses'][0], rs[0]['version'], rs[0]['fix_status'],
                            ' '.join(x['cr_id'] for x in rs), f, '', ''])
        print(f'{len(fs)} finds -> p2_review.csv')
