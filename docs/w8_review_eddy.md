# W8 manual review (Eddy): slide cases and the 57 fix-status disagreements

## 1. Do our tools find the slide cases?

| Slide | Case | Found? | How |
|---|---|---|---|
| 4 | CR1171 (R2-2204250), BSR vs SR cancellation | Yes | P3 `c/test_p3.py` PASS |
| 5 | CR2098 (R2-2506229), if/if/else-if TA | Yes | P2 `b/test_p2.py` PASS; LLM REAL (2506229__c1/W1) |
| 6 | CR1695 (R2-2314030), LCID 21-36 vs 23-38 | Yes | P1 `a/test_p1.py` PASS |
| 7 | CR4729 eRedCap (R2-2405979), TS 38.331 | Retrieval only | `tests/test_retrieve.py` PASS (rank 8/20). 38.331 is not in the candidate list, so no verdict |
| 8 | CR4693 UAV (R2-2406043), TS 38.331 | No | retrieval known miss (rank 26/300) |
| 9 | R2-2005797, Fi vs Resource IDi index | Yes | LLM REAL (2005797__c4/W1). P1 finds a different issue in the same CR (Resource IDi 7 vs 8 bits) |
| 10 | R2-2208966, Cell info IDij 14 vs 15 bits | Yes | P1 PASS; LLM REAL |
| 11 | R2-2313577, DRX cycle as on-duration candidate | Yes | LLM REAL (A2, tier 3; slide says B1) |
| 12 | CR 233975, DEREGISTRATION REQUEST gap | Yes | P2 branch group PASS; LLM REAL (A2 and B1) |
| 13 | 33.501 182579, NAS COUNT reconstruction | Yes | LLM REAL (A2, tier 2; slide says tier 1) |
| 13 | 24.501 233872, IPv4 rejected after IPv6 | Yes | LLM REAL (233872-B2-01, tier 2) |

38.331 was fetched with `tools/fetch_spec.py 38.331 18.1.0 18.2.0 latest`. On macOS this needs `SSL_CERT_FILE=/etc/ssl/cert.pem`.

## 2. The 57 disagreements (`review_57.csv`)

The 57 are the 54 suspects that we marked FIXED or PARTIAL and the Drive marks UNFIXED, plus the 3 that the Drive marks PARTIALLY_FIXED and we marked UNFIXED. Each was checked against the latest spec text with the 4 steps: understand the claim, check the evidence, try to disprove it, record the result. The CSV columns `evidence_check`, `disproof` and `conclusion` hold the result for each suspect.

**Rule used.** FIXED means the conflicting or missing text is gone in the latest version. PARTIAL means a targeted CR repaired one of several places or aspects, and the core remains. UNFIXED means the core text is unchanged. Changes only nearby, or changes that only lower the probability, count as UNFIXED.

| | Drive right | Ours right (or closer) |
|---|---|---|
| 54 we marked fixed or partial | 46 | 8 |
| 3 we marked unfixed | 2 | 1 |
| **Total** | **48** | **9** |

Manual result: UNFIXED 47, PARTIAL 9, FIXED 1. Our LLM fix step therefore over-calls fixes.

**Why our LLM was wrong** (`error_type` column):

| Error | n | What happened |
|---|---|---|
| side_change_as_partial | 23 | A nearby sentence changed while the weakness text stayed. The LLM still called it PARTIAL, often after stating that "the core remains" |
| preexisting_text_as_new | 7 | The "repair" was already in the spec at the CR's version |
| mirror_cr | 3 | The "fixing CR" is the Category A mirror of the same CR in the next release (same title in CRDB) |
| format_change_as_edit | 3 | A 24.501 table re-render at 18.13.0 -> 18.14.0 looked like an edit (only CR: the unrelated C1-263539) |
| wrong_branch / misread_structure / misread_edit / rename_as_fix | 9 | The edit was in another branch, an `else` was attached to the wrong `if`, or a rename was read as a fix |

**Fixes to make in `b/fix_status.py` / `b/fix_track.py`:**

1. Drop CRDB rows with Category A and the same subject as the suspect's CR from the fixing-CR candidates.
2. Ignore diffs whose normalized text (table cells merged) is unchanged.
3. Tell the prompt that PARTIAL needs a change to the weakness text itself, and that the evidence quotes must come from that text.
4. Before accepting FIXED or PARTIAL, check whether the quoted "new" text already existed at the introduced version.

### Categories (decision tree)

Each of the 57 suspects was classified with the decision tree in the README (Q1 conflict -> A1, Q2 missing/ambiguous -> A2, Q3 infeasible -> B1, Q4 wrong behavior -> B2), stopping at the first "yes". `category_reason` gives the question path and the tier basis. `drive_category` and `llm_category` are kept beside `manual_category` for comparison.

Result: A2 41, A1 10, B2 5, B1 1. Tier 1: 2, tier 2: 31, tier 3: 24. The manual category matches the Drive in 56 of 57 suspects and the LLM in 53. The differences:

| Suspect | Drive | LLM | Manual | Why |
|---|---|---|---|---|
| 33501-234821-G1 | B2 | A2 | B2 | the discard rule is clear; it rejects valid SNPN traffic |
| 24501-241250-A1-01 | A1 | A2 | A1 | an optional timer vs a fixed "a-3" endpoint is a direct conflict |
| 2314031__c1/W1 | A1 | A2 | A1 | 5.4.4 always prioritizes the SR; 5.22.1.3.5 prioritizes the SL-PRS |
| 24501-241834-B1-01 | B1 | B1 | A1 | 5.3.26 "duration if known" vs 5.5.2.2.1 "shall include the duration": Q1 comes before Q3 |

## 3. Weaknesses to report

- **33501-251127-SC-054 (tier 1, unfixed in 20.3.0).** MRI in a UDP Option is encrypted with "the same selected cipher suite, including the same security keys" as the QUIC connection application data, and "Further details are implementation specific". Clause 18.2 (Forwarded mode) defines its own keys and a nonce (VCID'||C), but clause 18.3 defines none. If an implementation reuses the nonce of the associated QUIC packet, AEAD nonce reuse breaks MRI confidentiality and integrity under the QUIC key. If the two sides pick different nonces, the MRI cannot be decrypted. Whether it is exploitable depends on the implementation, because the spec leaves the choice open.
- **33501-182590-G1 (tier 1, mitigated).** The UE configures NAS security from the NASC before it verifies the NAS MAC (6.9.2.3.4, still in 20.3.0). From 15.2.0 to 15.4.0, a forged NASC with a fresh COUNT could be applied. Since 15.5.0 (S3-191607), a failed check aborts the handover and discards the new context.
- **2204026 (side find).** In the latest 5.2, a TA Command received during RRC_INACTIVE positioning SRS also starts the PTAG timeAlignmentTimer, because the `else` belongs to the CG-SDT `if`. This is the same if/if/else shape as CR2098. The text at 17.0.0 was correct, so a later CR introduced it and the attribution to 2204026 is wrong.
