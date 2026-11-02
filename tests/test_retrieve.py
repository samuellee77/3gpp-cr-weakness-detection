"""Gold test: retrieval must return the passage each confirmed weakness depends on. Usage: python tests/test_retrieve.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from common.retrieve import cr_change, retrieve

K = 20


def whole(cr): return cr_change('38.321', cr)
def narrowed(cr, clause): return cr_change('38.321', cr).only([clause])
def edited(cr, clause, text): return next(p for p in cr_change('38.321', cr).added if p.clause == clause and text in p.text)


# (CR, query, version, clause that must come back, text it must contain)
GOLD = [
    ('2204250', lambda: whole('2204250'), '17.0.0', '5.4.4', 'All pending SR(s) for BSR triggered'),             # CR1171: BSR vs SR cancellation
    ('2208966', lambda: narrowed('2208966', '6.1.3.62'), '17.2.0', '6.1.3.61', '- Cell info IDij:'),           # 14 vs 15 bits
    ('2314030', lambda: edited('2314030', '6.2.4', 'from 21 to 36'), '18.0.0', '6.2.4', '23-38 |'),             # CR1695: text vs LCID table
]

for cr, query, version, clause, text in GOLD:
    hits = retrieve(query(), '38.321', version, K)
    rank = next((i for i, h in enumerate(hits, 1) if h.passage.clause == clause and text in h.passage.text), None)
    assert rank, f'CR {cr}: {clause} "{text}" not in top {K}'
    print(f'PASS {cr}  rank {rank}/{K}  {hits[rank - 1].reasons}')
