# 24501-256489-B2-01: slice authorization bypass after time-validity recovery

Eddy, for the meeting with Chenwei on Dec 5. This follows the four checks in his email. Spec text: TS 24.501 v20.1.0 (full text from the 3GPP archive; the Drive copy holds only clauses 6-8), TS 23.501 v20.3.0 and TS 23.502 v20.3.0.

## Verdict

- **At the spec level the bypass is confirmed.** No clause in 24.501, 23.501 or 23.502 stops it. The stage-2 text in 23.501 5.15.16 has the same gap, and 24.501 copied it.
- **Whether it can be exploited depends on the AMF implementation.** 23.501 5.15.10 makes the AMF *retain* the NSSAA status per S-NSSAI, but no clause makes the AMF *consult* that status before it restores a slice. An AMF that follows 4.6.2.8 to the letter restores the slice. An AMF that also checks the retained status does not.
- **It reaches the user plane.** Once the slice is in the Allowed NSSAI, PDU session establishment for it has no NSSAA check (24.501 5.4.5.2.3, 23.502 4.3.2.2.1).
- **Who is affected:** UEs that support NSSAA but have not indicated S-NSSAI time-validity support. This includes every Rel-16/17 UE, since time validity is a Rel-18 feature.

## Execution path

### Initial state

| # | Condition | Source |
|---|---|---|
| S1 | UE sets the NSSAA bit to "supported" and the TempNS bit to "not supported" in the 5GMM capability IE | 24.501 4.6.2.4, 4.6.2.8 |
| S2 | UE is subscribed to S-NSSAI X, and X is subject to NSSAA in the subscription | 24.501 4.6.2.4 |
| S3 | The network has time validity for X (OAM, UDM or NSSF), and the AMF supports temporarily available slices | 23.501 5.15.16 |
| S4 | UE is RM-REGISTERED (so the AMF holds its NSSAA status) | 23.501 5.15.10 |

### Trigger sequence and checks

| Step | Event | What the spec says happens | Source |
|---|---|---|---|
| T1 | While X is available, NSSAA for X fails, or it succeeds and the AAA-S later revokes it | AMF removes X from the Allowed NSSAI and sends a rejected NSSAI for the failed or revoked NSSAA with X. The AMF "shall retain the authentication and authorization status". | 24.501 4.6.2.4; 23.501 5.15.10 |
| T2 | X's validity time ends | 4.6.2.8 b) ii) acts only "if the AMF detects that the S-NSSAI is included in the allowed NSSAI". X is not, so nothing happens. | 24.501 4.6.2.8 |
| T3 | X becomes available again | "the AMF **shall** update the allowed NSSAI or partially allowed NSSAI including the S-NSSAI to a UE which has not indicated that it supports S-NSSAI time validity information by sending CONFIGURATION UPDATE COMMAND message **if the UE is subscribed to the S-NSSAI**." No NSSAA condition. Stage 2 is the same: "update the Allowed NSSAI to include the S-NSSAI via a UE Configuration Update procedure". | 24.501 4.6.2.8; 23.501 5.15.16 |
| T4 | UE receives the CONFIGURATION UPDATE COMMAND | UE shall "remove from the stored rejected NSSAI for the failed or revoked NSSAA, the S-NSSAI(s) ... included in the new allowed NSSAI". | 24.501 4.6.2.2 |
| T5 | UE requests a PDU session on X | No item in the UE's "shall not request a PDU session establishment" list a)-g) covers NSSAA. | 24.501 6.4.1.1 |
| T6 | AMF handles the UL NAS TRANSPORT | AMF selects X from the Allowed NSSAI, selects the SMF and forwards the request. The only NSSAA-related block is for an S-NSSAI "for which the AMF **is performing** NSSAA", and only "based on local policy". | 24.501 5.4.5.2.3, 5.4.5.2.4 |
| T7 | SMF establishes the session | AMF sends "the S-NSSAI of the Serving PLMN from the Allowed NSSAI" to the SMF. The SMF checks the subscription, and X is still subscribed. No NSSAA check. | 23.502 4.3.2.2.1 |

### Observable outcome

- A CONFIGURATION UPDATE COMMAND carrying X in the Allowed NSSAI after X's NSSAA failed or was revoked.
- A PDU SESSION ESTABLISHMENT ACCEPT on X.
- The UE uses the slice without a valid NSSAA, until the AAA-S runs re-authentication or revokes the authorization again.

## Disproof attempts: what could stop it, and why it does not

| Candidate rule | Why it does not stop the path | Source |
|---|---|---|
| "The AMF informs the UE about S-NSSAI(s) for which NSSAA procedure is completed as success in the allowed NSSAI" | Descriptive. It does not say "only". | 24.501 4.6.2.4 |
| Registration accept rules exclude S-NSSAIs subject to NSSAA unless NSSAA succeeded (also for UEs without NSSAA support) | They cover the REGISTRATION ACCEPT. T3 uses the CONFIGURATION UPDATE COMMAND, which bypasses them. | 24.501 5.5.1.2.4, 5.5.1.3.4 |
| Slice replacement: "If the alternative S-NSSAI is subject to NSSAA, ... the AMF shall perform NSSAA ... after the NSSAA procedure ... is completed as success" | This shows the drafters add an NSSAA gate where they intend one. 4.6.2.8 has none. | 24.501 4.6.2.7 |
| NSSAA status is stored, and "when the NSSAA is completed the S-NSSAI becomes either part of the Allowed NSSAI or a Rejected S-NSSAI" | The status is retained, but no rule says to check it before restoration. **This is the main implementation-level mitigation.** | 23.501 5.15.10 |
| AMF may not forward a 5GSM message during NSSAA | Applies only while NSSAA is in progress, and it is optional. | 24.501 5.4.5.2.4 |
| Secondary authentication by a DN-AAA | Per DNN and optional. It does not replace slice authorization. | 23.502 4.3.2.3 |

## History and prior reports

- **Introduced by** C1-256488 (Rel-18, 18.13.0) and its mirror C1-256489 (Rel-19, 19.5.0; ZTE, Ericsson, Nokia, Samsung). Before these CRs, the AMF updated the *configured* NSSAI, which grants no access.
- **Reason for change:** align 24.501 with SA2 23.501 CR#6018 (S2-2507958), so that a slice removed for time validity comes back. The CR cover page never mentions NSSAA.
- **Still present** in 24.501 v20.1.0, the latest.
- **No later CR** in the CRDB touches 4.6.2.8 for this.
- **No public report or discussion found:** a web search found only spec mirrors and patents.

## Variants

- **Literal reading:** T3 needs only "if the UE is subscribed". So it also covers a subscribed UE that never requested X, or whose NSSAA for X failed at registration. Such a UE gets X with no NSSAA ever completed.
- **Location validity:** the same CR made the same change in 4.6.2.10 for the NS-AoS ("the AMF may update the allowed NSSAI or partially allowed NSSAI to include the S-NSSAI"), but there it is a "may".

## Suggested fix

Add a condition to 24.501 4.6.2.8 (and 23.501 5.15.16), worded like 4.6.2.7:

> "... if the UE is subscribed to the S-NSSAI and the S-NSSAI is not subject to network slice-specific authentication and authorization, or the network slice-specific authentication and authorization for the S-NSSAI has been successfully performed and not revoked."

## Open questions for the meeting

1. Do real AMFs check the retained NSSAA status before restoring a slice? This needs vendor input or a lab test, since open-source cores may not implement time validity yet.
2. Should we also read TS 29.518 (AMF services), which 24.501 cites for the NSSAA status, to see whether it defines how the status is used?
3. Should we report this to CT1 and SA2, given that both the stage-2 and stage-3 text carry it?
