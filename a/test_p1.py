"""Sanity test: P1 checker must rediscover the confirmed weaknesses. Usage: python a/test_p1.py"""
from p1_check import conflicts, cr_versions, snap

EXPECTED = {'2208966': '"Cell info IDij": 14 bits in 6.1.3.62, 15 bits in 6.1.3.61',
            '2314030': '6.2.4: text says 21-36, table says 23-38'}

for cr, want in EXPECTED.items():
    a, b = cr_versions(cr)
    new = conflicts(snap(b)).items() - conflicts(snap(a)).items()
    assert want in {d for _, d in new}, f'CR {cr}: missed {want}'
    print(f'PASS {cr}')
