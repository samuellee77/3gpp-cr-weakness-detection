# W3 insight: CR2098, CR 233975, eRedCap / UAV (Eddy)

For each known weakness: the logic chain that makes it a weakness, and how our tools find it.

## CR2098 (R2-2506229), TS 38.321 v19.0.0, clause 5.2 and 5.36.3: A1/A2, P2

**Text after the CR (5.2, conditional LTM cell switch):**
```
2> if the CLTM candidate cell is not configured with two TAGs and the ltm-Candidate-TimeAlignmentTimer ... is running:
   3> apply the stored TA value ... for the PTAG; start the timeAlignmentTimer ...
2> if the CLTM candidate cell is configured with two TAGs and the ltm-Candidate-TimeAlignmentTimer(TAG2) ... is running:
   3> apply the stored TA value ... for the PTAG; start the timeAlignmentTimer ...
2> else if the UE has successfully measured the Timing Advance as in clause 5.18.35:
   3> apply the measured Timing Advance for the PTAG; start the timeAlignmentTimer ...
```
**Logic chain.**
1. The first two branches are complements ("not configured with two TAGs" / "configured with two TAGs"), so a reader takes them as one if/else.
2. In 38.321 an `else if` only excludes the `if` right before it, here the two-TAG branch.
3. A one-TAG cell with a running timer and a measured TA therefore runs both the first branch (stored TA) and the `else if` (measured TA).
4. The spec does not say which TA the PTAG ends up with. Two UEs can apply different uplink timing (A1 conflict, or A2 ambiguity).

**Fix status.** 5.2 is unchanged in the latest version (UNFIXED). The same shape in 5.36.3 was fixed by CR2123, which turned the second `if` into `else if`.

**How the tools find it.** `b/p2_check.py` rule `else-after-ifs`: an `else`/`else if` after two plain `if` siblings that are complements (one negates a phrase the other states), with the earlier `if` not excluded. `tools/run_checks.py` ties the find to CR2098 because the lines are in the CR's tracked changes, and checks the latest version for the fix status. Gold test: `b/test_p2.py`.

**Same shape, new find: R2-2206862 (v17.1.0, 5.4.5, Regular BSR).** "`1> if` ... SDT procedure is **not** on-going: start logicalChannelSR-DelayTimer / `1> if` ... SDT procedure is on-going: start sdt-LogicalChannelSR-DelayTimer / `1> else`: stop logicalChannelSR-DelayTimer." With SDT not on-going, the UE starts the timer and then stops it in the same step, so the SR delay never applies. A later version fixed it. This is not in the candidate list (the only suspect for this CR is about configuredGrantTimer).

**Rule quality.** On the 38.321 candidate CRs, the first rule (similar wording, threshold 0.6) gave 36 distinct finds, of which 3 were real (`b/p2_review_old_rule.csv`). The false alarms were:
- lines joined by `; or` / `; and`
- a new `if` chain after an `else if`
- independent `if`s that are meant to run together
- accumulating `if`s ("includes 8 / 4 / 2")

The current rule (joined lines folded, complements only) gives exactly the 3 real ones, in any 38.321 version.

## CR 233975 (C1-233975), TS 24.501 v18.3.0, clause 4.4.6: A2 (gap), P2

**What the CR did.** It made the Unavailability period duration IE a non-cleartext IE, so it must travel protected inside the NAS message container (initial NAS message protection, 4.4.6).

**Logic chain.**
1. 4.4.6 has two cases: a) no valid 5G NAS security context, where only cleartext IEs are sent and the container is used after the security mode control procedure; and b) a valid context, where items 1)–4) say how non-cleartext IEs travel.
2. After the CR, a UE that has no context but must send a DEREGISTRATION REQUEST with the unavailability information has no path: case a) only gives the container route for REGISTRATION REQUEST.
3. The required IE cannot be sent, so the network does not learn the unavailability period (A2: a missing case). The suspect list says v20 keeps the gap with a renamed IE.
4. A second suspect (24501-233975-B1-01) is the opposite branch. A permitted DEREGISTRATION REQUEST without a container can fail the integrity check and trigger a response that assumes a container that was never sent (B1).

**How the tools find it.**
- `b/p2_check.py <suspect>` finds the branch group the CR edited: 4.4.6 b), items 1) and 3) (gold test in `b/test_p2.py`).
- `b/verify_p2.py` gives that group, its parent conditions and the retrieved context to the LLM, which judges GAP / OVERLAP / OVERRIDE.

There is no mechanical rule for it. 24.501 writes conditions as list items under an `If ... and:` parent, and a gap (a case nobody handles) needs to know which cases must exist, so the LLM step judges it.

**Fix status note.** `fix_status.csv` says CHECK / evidence-gone for the A2 suspect: one of 9 quotes left the text at 18.4.0 → 18.5.0. The suspect list says the gap remains with a renamed IE, so a quote that disappeared does not mean the weakness was fixed. This is why `--llm` or a reviewer decides the CHECK rows.

## eRedCap (CR4729) and UAV: TS 38.331
Both weaknesses are in TS 38.331 (RRC). The Drive data has no 38.331 snapshots, so we could not reproduce them with the Drive data alone, and they are not in our gold tests. Sam has since fetched 38.331 from the 3GPP archive (`tools/fetch_spec.py`, 37 versions; 15.1.0–15.4.0 exist only as `.doc`). Adding the two as gold tests is on the tracker (Sam).
