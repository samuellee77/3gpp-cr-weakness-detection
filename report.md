# Results

0 of 470 suspects verified by the LLM.


## Fix check (deterministic, all suspects)

| spec | quote_status | n |
|---|---|---|
| 24.501 | gone | 4 |
| 24.501 | kept | 21 |
| 24.501 | no_quote | 98 |
| 33.501 | gone | 5 |
| 33.501 | kept | 13 |
| 33.501 | no_quote | 11 |
| 38.321 | gone | 120 |
| 38.321 | kept | 169 |
| 38.321 | no_quote | 29 |

## Verdicts

| spec | verdict | n |
|---|---|---|
| 38.321 | NEW_P1 | 8 |

## REAL weaknesses by category and impact tier

| spec | category | impact_tier | n |
|---|---|---|---|

## REAL weaknesses (manual check list, tier 1 first)

| id | cat | tier | fix | quotes in latest | title |
|---|---|---|---|---|---|

## P1 finds, deterministic (8): check by hand

| id | fix | conflict |
|---|---|---|
| P1/2002405/1 | UNFIXED | "Timing Advance Command": 6 bits in 6.1.3.4, 12 bits in 6.1.3.4a |
| P1/2002413/1 | UNFIXED | "Timing Advance Command": 6 bits in 6.1.3.4, 12 bits in 6.1.3.4a |
| P1/2005797/1 | UNFIXED | "Resource IDi": 7 bits in 6.1.3.17, 8 bits in 6.1.3.26, 8 bits in 6.1.3.29 |
| P1/2206790/1 | UNFIXED | "IAB-MT Resource set IDi": 4 bits in 6.1.3.64, 8 bits in 6.1.3.62, 8 bits in 6.1.3.63 |
| P1/2208966/1 | UNFIXED | "Cell info IDij": 14 bits in 6.1.3.62, 15 bits in 6.1.3.61 |
| P1/2314017/1 | UNFIXED | 6.2.4: text says 21-36, table says 23-38 |
| P1/2314030/1 | UNFIXED | 6.2.4: text says 21-36, table says 23-38 |
| P1/2314040/1 | UNFIXED | 6.2.4: text says 21-36, table says 23-38 |

## UNCERTAIN (0): check by hand


