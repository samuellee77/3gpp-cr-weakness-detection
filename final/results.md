# Final results

Source: results_combined.jsonl, 470 LLM suspects and 10 checker finds. Manual verdicts override the LLM where a row was checked (145 rows). Duplicates counted once: 5.

## Final verdict of the LLM suspects (manual where checked)

| spec | REAL | FALSE_POSITIVE | UNCERTAIN | NOT_INTRODUCED_BY_CR | total |
|---|---|---|---|---|---|
| 38.321 | 259 | 51 | 5 | 3 | 318 |
| 24.501 | 109 | 14 | 0 | 0 | 123 |
| 33.501 | 27 | 2 | 0 | 0 | 29 |

## Unique REAL weaknesses by tier (1 = security, 2 = service, 3 = efficiency)

| spec | tier 1 | tier 2 | tier 3 | total |
|---|---|---|---|---|
| 38.321 | 0 | 110 | 153 | 263 |
| 24.501 | 2 | 76 | 31 | 109 |
| 33.501 | 4 | 10 | 10 | 24 |
| all | 6 | 196 | 194 | 396 |

## Unique REAL weaknesses by category

| spec | A1 conflict | A2 ambiguity / gap | B1 cannot execute | B2 breaks a rule |
|---|---|---|---|---|
| 38.321 | 21 | 228 | 8 | 6 |
| 24.501 | 33 | 57 | 7 | 12 |
| 33.501 | 3 | 19 | 1 | 1 |

## Fix status of the unique REAL weaknesses in the latest version

| spec | UNFIXED | PARTIAL | FIXED | UNKNOWN |
|---|---|---|---|---|
| 38.321 | 255 | 5 | 3 | 0 |
| 24.501 | 103 | 5 | 1 | 0 |
| 33.501 | 12 | 2 | 1 | 9 |

## Which detector found each unique REAL weakness

| detector | n |
|---|---|
| LLM | 390 |
| P2 | 2 |
| LLM + P1 | 1 |
| LLM + P2 | 1 |
| P3 | 1 |
| P1 | 1 |

## Manual check: LLM REAL verdicts that held

| group | held | checked | rate |
|---|---|---|---|
| 38.321 sample, 3/3 agreement | 9 | 10 | 90% |
| 38.321 sample, 2/3 agreement | 4 | 6 | 67% |
| 24.501 sample, 3/3 agreement | 10 | 10 | 100% |
| 24.501 sample, 2/3 agreement | 6 | 6 | 100% |
| 33.501, all checked | 14 | 14 | 100% |

## Manual check: LLM UNCERTAIN rows resolved

| spec | REAL | FALSE_POSITIVE | still UNCERTAIN |
|---|---|---|---|
| 38.321 | 4 | 5 | 3 |
| 24.501 | 7 | 4 | 0 |
| 33.501 | 9 | 2 | 0 |

## Checker finds after the manual check

| checker | REAL | FALSE_POSITIVE | NOT_INTRODUCED_BY_CR | UNCERTAIN |
|---|---|---|---|---|
| P1 | 2 | 2 | 0 | 1 |
| P2 | 3 | 0 | 0 | 0 |
| P3 | 1 | 0 | 1 | 0 |

## Tier-1 (security) weaknesses

| id | category | fix | title |
|---|---|---|---|
| 24501-234077-A2-01 | A2 | UNFIXED | Dual access context validity |
| 24501-256489-B2-01 | B2 | UNFIXED | Slice validity-time restoration rule may clear a still-valid rejection due to NSSAA failure |
| 33501-182590-G1 | A2 | PARTIAL | NAS security configuration precedes NAS MAC verification in the no-KAMF-change path |
| 33501-210750-SC-007 | A2 | UNFIXED | CR 210750 removed the receiving SEPP’s required check that information elements were encrypted according to the encryption policy. |
| 33501-243433-SC-004 | A1 | UNKNOWN | The new bulk registration text permits the MSGin5G Server to trust Non-MSGin5G UEs without Gateway-to-Server authentication, but does not de |
| 33501-251127-SC-054 | A2 | UNFIXED | The new UDP Option procedure calls for MRI ciphertext to use the QUIC connection’s cipher suite and keys but does not define a nonce that is |
