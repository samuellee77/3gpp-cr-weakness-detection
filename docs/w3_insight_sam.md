# W3 insight: CR1171, R2-2208966, CR1695, R2-2005797 (Sam)

For each known 38.321 weakness: the logic chain that makes it a weakness, and how our tools find it. Text is from our snapshots: the version the CR produced, and 19.3.0 (latest) for the fix status. Summary:

| CR | version | type | fix status (19.3.0) | P1/P3 | LLM suspect | retrieval |
|---|---|---|---|---|---|---|
| CR1171 (R2-2204250) | 17.0.0 | B2, incorrect behaviour | UNFIXED | P3 | none on this issue | gold, rank 1 |
| R2-2208966 | 17.2.0 | A1, conflicting lengths | UNFIXED | P1 | `2208966__c1/W1` REAL 3/3 | gold, rank 13 |
| CR1695 (R2-2314030) | 18.0.0 | A1, text vs table | UNFIXED | P1 | none on this issue | gold, rank 8 |
| R2-2005797 | 16.1.0 | A1, conflicting indexing | UNFIXED | none (not a length) | `2005797__c4/W1` REAL 3/3 | not a gold test; rank 9 |

## CR1171 (R2-2204250), TS 38.321 v17.0.0, clauses 5.4.4 and 5.4.5: B2, P3

**Text after the CR:**
```
5.4.5  All BSRs triggered prior to MAC PDU assembly shall be cancelled when a MAC PDU is transmitted and this PDU
       includes a Long, Extended Long, Short, or Extended Short BSR MAC CE which contains buffer status up to ...
5.4.4  All pending SR(s) for BSR triggered according to the BSR procedure (clause 5.4.5) prior to the MAC PDU assembly
       shall be cancelled and each respective sr-ProhibitTimer shall be stopped when the MAC PDU is transmitted and
       this PDU includes a Long or Short BSR MAC CE which contains buffer status up to ...
```
**Logic chain.**
1. The CR added the Extended Long and Extended Short BSR MAC CEs for IAB (LCG space extension). It added them to the BSR cancellation condition in 5.4.5.
2. The SR cancellation condition in 5.4.4 is the same sentence with the same purpose, but it still lists only Long and Short.
3. When a MAC PDU with an Extended BSR is sent, the BSR is cancelled, but the SR that the BSR triggered stays pending and its sr-ProhibitTimer keeps running.
4. The UE can still send that SR on PUCCH. The gNB answers with a UL grant the UE has nothing to send on, and the UE stays awake longer. The SR is only cleared later, for example when the grant can carry all pending data or when sr-TransMax is reached.

**Fix status.** UNFIXED. In 19.3.0 a later CR added "Refined Long" to both lists, but 5.4.4 still lacks the two Extended types.

**How the tools find it.** `c/` (P3) compares the cancellation lists of paired cancel rules. Its find reads "5.4.4 cancels on {Long BSR, Short BSR} but 5.4.5 on {Extended Long BSR, Extended Short BSR, Long BSR, Short BSR}". `tools/run_checks.py` ties the find to the CR through the CR document. None of the LLM suspects for this CR is about this issue: both are about the Guard Symbols MAC CE variants, which the LLM judged REAL. So for this weakness P3 is the only detector. Retrieval works: the gold test (whole CR, 17.0.0) puts the 5.4.4 SR sentence at rank 1, through the shared term "Short BSR MAC CE" and the citation of 5.4.5. The find is also tied to CR 2204220 (two CRs in the same version step).

## R2-2208966, TS 38.321 v17.2.0, clauses 6.1.3.61 and 6.1.3.62: A1, P1

**Text after the CR:**
```
6.1.3.62 (IAB-MT Recommended Beam Indication)
  - Cell info IDij: ... The length of the field is 14 bits.
6.1.3.61 (Child IAB-DU Restricted Beam Indication)
  - Cell info type IDij: ... IAB-DU cell in the first nine bits of the field, and the IAB-MT Serving Cell index
    into the next 5 bits ... or ... setting the remaining five bits to zero.
  - Cell info IDij: ... The length of the field is 15 bits;
```
**Logic chain.**
1. The CR set the Cell info IDij field to 14 bits in one of the two IAB beam MAC CEs, but left the other at 15 bits. In our snapshots 6.1.3.62 says 14 bits and 6.1.3.61 says 15 bits. The project slide has the two clause numbers the other way round.
2. The content in 6.1.3.61 fills only 9 + 5 = 14 bits, so its own text does not say where a 15th bit goes or what value it has.
3. The parent IAB node sends this field to its child. If one node implements 14 bits and the other 15, the receiver reads the field one bit off and takes the first bit of the next field into this one, so every later field in the MAC CE is decoded wrong.

**Fix status.** UNFIXED. 6.1.3.61 still says 15 bits in 19.3.0.

**How the tools find it.**
- `a/p1_check.py` compares the stated length of a field across clauses: "Cell info IDij: 14 bits in 6.1.3.62, 15 bits in 6.1.3.61". The find is tied to the CR.
- The LLM also confirms it: `2208966__c1/W1` is REAL in 3 of 3 runs (A2, tier 2) and points to the 9 + 5 = 14 content.
- Retrieval: the gold test (the CR narrowed to 6.1.3.62, 17.2.0) returns the 6.1.3.61 definition at rank 13 through `defines:Cell info IDij`. It was rank 9 before the 38.331 re-parse added more cross-spec candidates. It still passes, but it is the closest to the top-20 cutoff.

## CR1695 (R2-2314030), TS 38.321 v18.0.0, clause 6.2.4: A1, P1

**Text after the CR:**
```
- LCID: ... The values of LCID from 21 to 36 identify the logical channels used to send duplicated RLC SDUs from
  logical channels of which the values of LCID from 4 to 19 respectively in sequential order. ...
Table 6.2.4-1:
  20    | SCCH carrying PC5-S messages ("Direct Security Mode Command" ...) which is used for duplication
  21    | SCCH carrying other PC5-S messages that are protected which is used for duplication
  22    | SCCH carrying PC5-RRC messages which is used for duplication
  23-38 | Identity of the logical channel which is used for duplication
```
**Logic chain.**
1. The table now gives 20–22 to duplicated SCCHs and 23–38 to duplicated logical channels.
2. The field description still maps duplicates of LCID 4–19 to 21–36.
3. LCID 21 and 22 therefore have two meanings (an SCCH, or the duplicate of LCID 4 or 5), and 37–38 are used by the table but not by the text.
4. Two UEs that follow different parts of 6.2.4 send a duplicated packet to different RLC entities, or the receiver discards it.

**Fix status.** UNFIXED. 19.3.0 has the same text and table. Later CRs edited this clause but not these two places.

**How the tools find it.**
- `a/p1_check.py` compares ranges in the text with the table rows of the same clause: "6.2.4: text says 21-36, table says 23-38". The find is tied to the CR.
- None of this CR's LLM suspects is about the LCID table (the CR is the large Rel-18 sidelink CR, and its suspects are about SL-U and SL CA procedures). P1 is the only detector.
- Retrieval: the gold test (the CR's "from 21 to 36" passage, 18.0.0) returns the "23-38" row at rank 8 through `table:6.2.4-1`. This is because the passage cites Tables 6.2.4-1 and the row index range contains the query's numbers.

## R2-2005797, TS 38.321 v16.1.0, clause 6.1.3.29: A1, LLM

**Text after the CR:**
```
- Fi: ... F0 refers to the first SRS resource which is indicated SRS Resource ID1, F1 to the second one and so on. ...
- Resource IDi: ... Resource ID0 refers to the first SRS resource which is indicated SRS Resource ID0,
  Resource ID1 to the second one and so on. If Fi is set to 0, ...
```
**Logic chain.**
1. Fi and Resource IDi describe the same spatial relation resource for the same SRS resource i. Fi says which type of resource it is, and Resource IDi says which one.
2. Fi indexes from SRS Resource ID1 and Resource IDi from SRS Resource ID0, so the "first SRS resource" is a different field in each.
3. Read as written, F0 gives the type for one SRS resource and Resource ID0 the ID for another. A UE that follows Fi can take a CSI-RS index as an SSB or SRS index, or the other way round.
4. The UE then sends SRS on the wrong spatial relation (beam), and the gNB may not detect it.

**Fix status.** UNFIXED. 19.3.0 has the same two sentences.

**How the tools find it.**
- The LLM finds it: `2005797__c4/W1` is REAL in 3 of 3 runs (A2, tier 2), with the two index statements as evidence.
- P1 cannot find it. This is an index offset, not a length, and P2 and P3 do not cover it either.
- The P1 find for this CR ("Resource IDi: 7 bits in 6.1.3.17, 8 bits in 6.1.3.26 and 6.1.3.29") is a different issue. It still needs a manual check in W8, since the MAC CEs may differ on purpose.
- Retrieval: this case is not a gold test. Querying with the CR's Fi passage at 16.1.0 returns the Resource IDi passage at rank 9 (`term:Fi`, `same-clause`). The test should be added.

## What the four cases say about the tools

- **Each detector catches a different shape.**
  - P1 catches lengths and ranges that disagree (R2-2208966, CR1695).
  - P3 catches a cancellation list that was updated in one place but not its twin (CR1171).
  - The LLM catches meaning-level conflicts with no number or list to compare (R2-2005797).
  - No single detector finds all four, which is why the TA asked for P1, P2 and P3 on every CR next to the LLM step.
- **Big CRs hide narrow weaknesses from the LLM.** CR1171 and CR1695 are large feature CRs (IAB and SL evolution). Their suspect lists focus on new procedures, and the LLM was never asked about the BSR/SR or LCID-table problems. Running the deterministic checkers on every CR covers this.
- **All four are UNFIXED in 19.3.0.** This includes CR1695, where later CRs edited 6.2.4. Fix tracking has to check the conflicting text itself, not only whether the clause changed.
- **Retrieval reaches the second passage of each conflict in the top 20**, but R2-2208966 is at rank 13, down from 9, after the 38.331 cross-spec passages were added. The ranks should be watched when more specs are fetched.
