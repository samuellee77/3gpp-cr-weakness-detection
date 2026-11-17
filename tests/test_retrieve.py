"""Gold test: retrieval must return the passage each confirmed weakness depends on. Usage: python tests/test_retrieve.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from common.data import versions
from common.retrieve import cr_change, retrieve

K = 20


def whole(cr, spec='38.321'): return cr_change(spec, cr)
def narrowed(cr, clause, spec='38.321'): return cr_change(spec, cr).only([clause])
def edited(cr, clause, text, spec='38.321'):
    return next(p for p in cr_change(spec, cr).added if p.clause == clause and text in p.text)


# (CR, spec the CR changed, query, version, spec + clause that must come back, text it must contain)
GOLD = [
    ('2204250', '38.321', lambda: whole('2204250'), '17.0.0', '38.321 5.4.4', 'All pending SR(s) for BSR triggered'),  # CR1171: BSR vs SR cancellation
    ('2208966', '38.321', lambda: narrowed('2208966', '6.1.3.62'), '17.2.0', '38.321 6.1.3.61', '- Cell info IDij:'),  # 14 vs 15 bits
    ('2314030', '38.321', lambda: edited('2314030', '6.2.4', 'from 21 to 36'), '18.0.0', '38.321 6.2.4', '23-38 |'),  # CR1695: text vs LCID table
    ('2405900', '38.321', lambda: narrowed('2405900', '5.1.2'), '18.2.0', '38.331 5.3.7.3', 'Upon selecting a suitable NR cell'),  # cites TS 38.331 5.3.7.3
    # eRedCap CR4729: the SIB1 field description now says to ignore cellBarred-eRedCap1Rx when 2Rx is notBarred,
    # but the SIB1 procedure still bars the cell on cellBarred-eRedCap1Rx alone
    ('2405979', '38.331', lambda: edited('2405979', '6.2.2.SIB1', 'shall ignore this field when cellBarred-eRedCap2Rx', '38.331'),
     '18.2.0', '38.331 5.2.2.4.2', 'if the cellBarred-eRedCap1Rx is present in the acquired SIB1 and is set to barred'),
    # UAV CR4693: 5.5.5 may now remove the VarMeasReportList entry of the measId that triggered the report, while
    # 5.5.4 still (re)creates that entry for the same measId. KNOWN MISS (rank 26): the only shared identifier,
    # VarMeasReportList, is in most of 5.5, so nothing ranks 5.5.4.1 above the rest of 5.5.5.1
    ('2406043*', '38.331', lambda: edited('2406043', '5.5.5.1', 'remove all other measurement reporting entries from the VarMeasReportList', '38.331'),
     '18.2.0', '38.331 5.5.4.1', 'include a measurement reporting entry within the VarMeasReportList for this measId'),
]

for cr, spec, query, version, where, text in GOLD:
    need = {spec, where.split()[0]} - {'38.321'}
    if any(not versions(s) for s in need):
        print(f'SKIP {cr}  TS {" / ".join(sorted(need))} not fetched (python tools/fetch_spec.py <spec> 18.1.0 18.2.0 latest)'); continue
    known_miss, cr = cr.endswith('*'), cr.rstrip('*')  # a case retrieval is known not to solve yet: report, don't fail
    hits = retrieve(query(), spec, version, 300 if known_miss else K)
    rank = next((i for i, h in enumerate(hits, 1) if f'{h.passage.spec} {h.passage.clause}' == where and text in h.passage.text), None)
    if known_miss: print(f'{"FIXED" if rank and rank <= K else "MISS"} {cr}  rank {rank}/{len(hits)} (known miss)'); continue
    assert rank, f'CR {cr}: {where} "{text}" not in top {K}'
    print(f'PASS {cr}  rank {rank}/{K}  {hits[rank - 1].reasons}')
