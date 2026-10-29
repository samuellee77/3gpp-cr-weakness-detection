"""Sanity test: P3 checker must rediscover the confirmed weaknesses. Usage: python c/test_p3.py"""
from p3_check import conflicts, cr_versions, snap

EXPECTED = {'2204250': '5.4.4 cancels on {Long BSR, Short BSR} but 5.4.5 on {Extended Long BSR, Extended Short BSR, Long BSR, Short BSR} '
                       '(missing in 5.4.4: Extended Long BSR, Extended Short BSR)'}

for cr, want in EXPECTED.items():
    a, b = cr_versions(cr)
    new = conflicts(snap(b)).items() - conflicts(snap(a)).items()
    assert want in {d for _, d in new}, f'CR {cr}: missed {want}'
    print(f'PASS {cr}')
