"""Sanity test: P2 checker must rediscover the confirmed weaknesses. Usage: python b/test_p2.py"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from fix_track import clauses_of, suspect
from p2_check import changed_groups, check

# CR2098 (R2-2506229): the TAT branches '2> if <one TAG> / 2> if <two TAGs> / 2> else if <measured TA>'.
# 5.2 is still wrong in the latest spec; 5.36.3 was rewritten later (CR2123 turned the second 'if' into 'else if').
EXPECTED = {('38.321', '2506229'): [('5.2: "2> else if the UE has successfully measured the Timing Advance', 'UNFIXED'),
                                    ('5.36.3: "3> else if the UE is configured with UE-based Timing Advance', 'FIXED')],
            # New find (not in the candidate list): 'if ... SDT not on-going: start DelayTimer / if ... SDT on-going /
            # else: stop DelayTimer' -> with SDT not on-going the first if and the else both run (start, then stop).
            ('38.321', '2206862'): [('5.4.5: "1> else:" only excludes', 'FIXED')]}

for (spec, cr), wants in EXPECTED.items():
    _, _, found = check(spec, cr)
    for prefix, status in wants:
        assert any(d.startswith(prefix) and st == status for d, st in found), f'CR {cr}: missed {prefix} [{status}]'
    print(f'PASS {cr}')

# CR 233975 (24.501, slide 12): the edited group is the one under 4.4.6 b) "valid 5G NAS security context".
s = suspect('24501-233975-A2-01')
gs = changed_groups(s['spec'], s['cr_id'], clauses_of(s))
assert any(c == '4.4.6' and 'valid 5G NAS security context' in new[0].path()[0].text
           and any('DEREGISTRATION REQUEST' in x.text for x in new) for c, _, new in gs), 'CR 233975: 4.4.6 b) group not found'
print('PASS 233975')
