# Results

470 of 470 suspects verified by the LLM (source: results/results_combined.jsonl).


## Fix status (b/fix_status.py; +llm = decided by the LLM from the later edits)

| spec | fix_status | fix_basis | n |
|---|---|---|---|
| 24.501 | FIXED | clause-changed+llm | 1 |
| 24.501 | PARTIAL | clause-changed+llm | 2 |
| 24.501 | PARTIAL | clause-changed+llm+manual | 1 |
| 24.501 | PARTIAL | evidence-gone+llm | 1 |
| 24.501 | PARTIAL | evidence-gone+llm+manual | 1 |
| 24.501 | PARTIAL | evidence-kept+llm | 1 |
| 24.501 | UNFIXED | clause-changed+llm | 77 |
| 24.501 | UNFIXED | clause-changed+llm+manual | 10 |
| 24.501 | UNFIXED | clause-unchanged | 10 |
| 24.501 | UNFIXED | evidence-gone+llm | 1 |
| 24.501 | UNFIXED | evidence-gone+llm+manual | 1 |
| 24.501 | UNFIXED | evidence-kept+llm | 14 |
| 24.501 | UNFIXED | evidence-kept+llm+manual | 2 |
| 24.501 | UNKNOWN | no-clause | 1 |
| 33.501 | FIXED | evidence-gone+llm | 1 |
| 33.501 | PARTIAL | evidence-gone+llm+manual | 1 |
| 33.501 | PARTIAL | evidence-kept+llm+manual | 1 |
| 33.501 | UNFIXED | clause-unchanged | 6 |
| 33.501 | UNFIXED | evidence-gone+llm | 2 |
| 33.501 | UNFIXED | evidence-gone+llm+manual | 1 |
| 33.501 | UNFIXED | evidence-kept+llm | 4 |
| 33.501 | UNFIXED | evidence-kept+llm+manual | 2 |
| 33.501 | UNFIXED | no-clause+manual | 8 |
| 33.501 | UNKNOWN | no-clause | 3 |
| 38.321 | FIXED | evidence-gone+llm+manual | 1 |
| 38.321 | PARTIAL | clause-changed+llm+manual | 1 |
| 38.321 | PARTIAL | evidence-gone+llm+manual | 2 |
| 38.321 | PARTIAL | evidence-kept+llm+manual | 2 |
| 38.321 | UNFIXED | clause-changed+llm | 26 |
| 38.321 | UNFIXED | clause-unchanged | 17 |
| 38.321 | UNFIXED | evidence-gone+llm | 93 |
| 38.321 | UNFIXED | evidence-gone+llm+manual | 18 |
| 38.321 | UNFIXED | evidence-kept+llm | 145 |
| 38.321 | UNFIXED | evidence-kept+llm+manual | 13 |

## Verdicts

| spec | verdict | n |
|---|---|---|
| 24.501 | FALSE_POSITIVE | 10 |
| 24.501 | REAL | 102 |
| 24.501 | UNCERTAIN | 11 |
| 33.501 | REAL | 18 |
| 33.501 | UNCERTAIN | 11 |
| 38.321 | FALSE_POSITIVE | 46 |
| 38.321 | NOT_INTRODUCED_BY_CR | 2 |
| 38.321 | REAL | 257 |
| 38.321 | UNCERTAIN | 13 |

## Agreement between runs (split = no majority, counted as UNCERTAIN)

| spec | agreement | n |
|---|---|---|
| 24.501 | 2/3 | 27 |
| 24.501 | 3/3 | 95 |
| 24.501 | split | 1 |
| 33.501 | 2/3 | 3 |
| 33.501 | 3/3 | 26 |
| 38.321 | 2/3 | 75 |
| 38.321 | 3/3 | 242 |
| 38.321 | split | 1 |

## REAL weaknesses by category and impact tier

| spec | category | impact_tier | n |
|---|---|---|---|
| 24.501 | A1 | 2 | 21 |
| 24.501 | A1 | 3 | 5 |
| 24.501 | A2 | 1 | 1 |
| 24.501 | A2 | 2 | 41 |
| 24.501 | A2 | 3 | 14 |
| 24.501 | B1 | 2 | 5 |
| 24.501 | B1 | 3 | 3 |
| 24.501 | B2 | 1 | 1 |
| 24.501 | B2 | 2 | 7 |
| 24.501 | B2 | 3 | 4 |
| 33.501 | A1 | 2 | 1 |
| 33.501 | A2 | 1 | 9 |
| 33.501 | A2 | 2 | 7 |
| 33.501 | B2 | 2 | 1 |
| 38.321 | A1 | 2 | 12 |
| 38.321 | A1 | 3 | 5 |
| 38.321 | A2 | 2 | 92 |
| 38.321 | A2 | 3 | 135 |
| 38.321 | B1 | 2 | 5 |
| 38.321 | B1 | 3 | 3 |
| 38.321 | B2 | 3 | 5 |

## REAL weaknesses by fix status

| spec | fix_status | n |
|---|---|---|
| 24.501 | FIXED | 1 |
| 24.501 | PARTIAL | 5 |
| 24.501 | UNFIXED | 96 |
| 33.501 | FIXED | 1 |
| 33.501 | PARTIAL | 2 |
| 33.501 | UNFIXED | 15 |
| 38.321 | FIXED | 1 |
| 38.321 | PARTIAL | 5 |
| 38.321 | UNFIXED | 251 |

## Checked by hand (136): fix status and category after the check

| spec | manual_fix_status | manual_category | n |
|---|---|---|---|
| 24.501 |  | A1 | 7 |
| 24.501 |  | A2 | 15 |
| 24.501 |  | B1 | 3 |
| 24.501 |  | B2 | 1 |
| 24.501 | PARTIAL | A1 | 1 |
| 24.501 | PARTIAL | A2 | 1 |
| 24.501 | UNFIXED | A1 | 6 |
| 24.501 | UNFIXED | A2 | 5 |
| 24.501 | UNFIXED | B2 | 2 |
| 33.501 |  | A1 | 1 |
| 33.501 |  | A2 | 13 |
| 33.501 |  | B1 | 2 |
| 33.501 | PARTIAL | A2 | 2 |
| 33.501 | UNFIXED | A1 | 2 |
| 33.501 | UNFIXED | A2 | 7 |
| 33.501 | UNFIXED | B1 | 1 |
| 33.501 | UNFIXED | B2 | 1 |
| 38.321 |  | A1 | 2 |
| 38.321 |  | A2 | 26 |
| 38.321 |  | B1 | 1 |
| 38.321 | FIXED | A1 | 1 |
| 38.321 | PARTIAL | A2 | 5 |
| 38.321 | UNFIXED | A1 | 2 |
| 38.321 | UNFIXED | A2 | 26 |
| 38.321 | UNFIXED | B1 | 1 |
| 38.321 | UNFIXED | B2 | 2 |

## REAL weaknesses (manual check list, tier 1 first)

| id | cat | tier | fix | fixing CR | votes | title |
|---|---|---|---|---|---|---|
| 24501-234077-A2-01 | A2 | 1 | UNFIXED |  | 2/3 | Dual access context validity |
| 24501-256489-B2-01 | B2 | 1 | UNFIXED | C1-260502 | 2/3 | Slice validity-time restoration rule may clear a still-valid rejection due to NSSAA failure |
| 33501-181982-SC-003 | A2 | 1 | UNFIXED | S3-183219 | 3/3 | The CR makes certificate absence a mandatory failure only when the UE requested the certificate, but leaves certificate validation unconditional. The procedure does not specify how the UE handles an unrequested, absent certificate. |
| 33501-182590-G1 | A2 | 1 | PARTIAL | S3-191607 | 3/3 | NAS security configuration precedes NAS MAC verification in the no-KAMF-change path |
| 33501-210750-SC-007 | A2 | 1 | UNFIXED | S3-235046 | 3/3 | CR 210750 removed the receiving SEPP’s required check that information elements were encrypted according to the encryption policy. |
| 33501-223955-SC-003 | A2 | 1 | UNFIXED | S3-233941 | 3/3 | CR 223955 introduced an ambiguous NF Service Set ID validation requirement: when a token carries that claim, it does not specify that the producer must match the claimed ID to its own service set. |
| 33501-233376-SC-002 | A2 | 1 | UNFIXED | S3-223202 | 3/3 | The CR permits AF authorization by local configuration and makes token generation conditional, but step 3 still requires the NEF to authorize the subscription using an AF token and its claims. The clause does not specify how step 3 works when authorization uses a tokenless mechanism. |
| 33501-233380-SC-002 | A2 | 1 | UNFIXED |  | 3/3 | The CR permits AF authorization by NEF local configuration without a token, but step 3 still requires the NEF to check the requested subscription using an AF token and its claims. The procedure does not specify how that check works when no token is issued. |
| 33501-242391-SC-001 | A2 | 1 | UNFIXED | S3-242392 | 2/3 | The CR permits the AUSF to authorize a serving network from the name supplied in the authentication request when the originating-network header is absent, without specifying how to establish that the requesting SEAF is entitled to use that name. |
| 33501-242392-SC-001 | A2 | 1 | UNFIXED |  | 3/3 | CR 242392 adds an optional path for the AUSF to authorize a serving network when the 3gpp-Sbi-Originating-Network-Id header is absent, using the serving network name supplied in the request. It gives no independent basis for determining whether the requesting SEAF is entitled to use that name. |
| 33501-251127-SC-054 | A2 | 1 | UNFIXED | S3-251801 | 3/3 | The new UDP Option procedure calls for MRI ciphertext to use the QUIC connection’s cipher suite and keys but does not define a nonce that is unique across MRI and QUIC packet encryption, or how the UPF obtains it for decryption. |
| 24501-233872-A2-02 | A2 | 2 | UNFIXED | C1-254126 | 3/3 | SNPN timer-deactivated branch omits update-event predicate after selected subscriber-data entry, leaving exit condition incomplete; V20 reta |
| 24501-233872-B2-01 | B2 | 2 | UNFIXED | C1-255316 | 3/3 | SNPN cause #50 branch prohibits any retry for same DNN/slice/subscription even with an allowed PDU session type; PLMN branch limits prohibit |
| 24501-233975-B1-01 | B1 | 2 | UNFIXED | C1-243636 | 3/3 | Permitted no-container DEREGISTRATION REQUEST can fail integrity and trigger RINMR, whose prescribed response requires a prior container abs |
| 24501-234056-A1-02 | A1 | 2 | PARTIAL | C1-237925 | 2/3 | N3gpp path switch no uplink exclusion |
| 24501-234214-A2-01 | A2 | 2 | UNFIXED | C1-235617 | 2/3 | Uas c2 valid uuaa result |
| 24501-234214-A2-02 | A2 | 2 | UNFIXED | C1-235617 | 3/3 | Uas c2 result no payload |
| 24501-234375-A2-01 | A2 | 2 | UNFIXED | C1-235617 | 3/3 | Mbs psi overlap |
| 24501-234375-A2-02 | A2 | 2 | UNFIXED | C1-235617 | 3/3 | Mbs uplink ie exclusion |
| 24501-234380-A1-01 | A1 | 2 | UNFIXED | C1-244977 | 2/3 | Eps attach failure state |
| 24501-235617-A1-01 | A1 | 2 | UNFIXED | C1-239265 | 3/3 | Multicast-associated PDU session in a non-allowed area is required to both include and omit the Uplink data status IE |
| 24501-235687-A1-01 | A1 | 2 | UNFIXED | C1-255261 | 3/3 | PDU session for which user-plane resources are to be established over the new non-3GPP access is required to be both included and excluded |
| 24501-235928-B2-01 | B2 | 2 | UNFIXED | C1-255683 | 3/3 | Rejected localized-service SNPN is additionally added to the regular forbidden list |
| 24501-236001-A2-01 | A2 | 2 | UNFIXED | C1-238852 | 3/3 | Mbsr Config Update Grant |
| 24501-236013-A2-01 | A2 | 2 | UNFIXED | C1-241273 | 3/3 | Aun3 Mac Mauri |
| 24501-236244-A2-01 | A2 | 2 | UNFIXED | C1-244536 | 3/3 | Nsac Cross Set Quantifier |
| 24501-236374-A1-01 | A1 | 2 | UNFIXED | C1-237289 | 3/3 | Non3Gpp Delay Budget Layout |
| 24501-236473-A1-01 | A2 | 2 | UNFIXED | C1-237828 | 2/3 | Snpn Time Validity Offset |
| 24501-236473-A1-02 | A1 | 2 | UNFIXED | C1-237828 | 3/3 | Cag Time Validity Length |
| 24501-236483-B2-01 | B2 | 2 | UNFIXED | C1-252130 | 3/3 | Cag Emergency Request Abort |
| 24501-236538-A2-01 | A2 | 2 | UNFIXED | C1-255316 | 3/3 | SNPN T3585 stop rule incorrectly selects the access based on a different authentication command |
| 24501-236538-A2-02 | A2 | 2 | UNFIXED | C1-255316 | 3/3 | Zero-value T3585 reject path incorrectly selects the access based on a release command |
| 24501-236571-A2-01 | A2 | 2 | FIXED | C1-241284 | 3/3 | Missing replacement rule in the registration response when SOR-SNPN-SI-LS is provided alone |
| 24501-236572-A1-01 | A1 | 2 | UNFIXED | C1-263532 | 3/3 | Abnormal case for the modification command requires the UE to send a network-side reject message |
| 24501-237734-A1-01 | A1 | 2 | UNFIXED | C1-242605 | 3/3 | Conflict between a future unavailability start time and the rule that the UE is unreachable upon receipt of the information |
| 24501-237734-B1-01 | B1 | 2 | UNFIXED | C1-242605 | 3/3 | AMF is still required to determine a value when the unavailability duration is unknown and cannot be derived |
| 24501-237801-A2-02 | A2 | 2 | PARTIAL | C1-244985 | 3/3 | CIoT prohibition outside the NS-AoS does not identify the affected PDU session |
| 24501-237808-A1-01 | A2 | 2 | UNFIXED | C1-251831 | 2/3 | Case zq requested NSSAI subset rule excludes another valid ordinary S-NSSAI |
| 24501-237809-B1-01 | A2 | 2 | UNFIXED | C1-245802 | 3/3 | Fully allowed S-NSSAI is treated as not being in the partially allowed NSSAI and handover is prohibited |
| 24501-237925-A1-01 | A1 | 2 | UNFIXED | C1-242605 | 3/3 | non-3GPP path switch request requires both retaining and releasing the same PDU session |
| 24501-238627-A2-01 | A2 | 2 | UNFIXED | C1-255683 | 3/3 | Rule for reporting emergency fallback failure to upper layers is lost after an ordinary SERVICE REJECT |
| 24501-239142-A2-01 | A2 | 2 | UNFIXED | C1-251827 | 3/3 | Missing fallback rule after the AMF selects a partially allowed S-NSSAI that is not available in the current TA |
| 24501-239283-B2-01 | A2 | 2 | UNFIXED | C1-251831 | 3/3 | 3GPP partially allowed TA prohibition incorrectly blocks non-3GPP access |
| 24501-239317-A2-02 | A2 | 2 | UNFIXED | C1-255683 | 3/3 | No rule to keep the current value of the MCS bit in an MPS-only update |
| 24501-239331-A2-01 | A2 | 2 | UNFIXED | C1-245811 | 3/3 | No terrestrial EPC precedence check when satellite EPC search fails |
| 24501-239353-A1-01 | A1 | 2 | UNFIXED | C1-256594 | 2/3 | Message definition of the Additional information IE in the LCS container conflicts with the UE-AMF path |
| 24501-239648-A1-01 | A2 | 2 | UNFIXED | C1-243551 | 3/3 | RRC resume failure with pending NAS requires both registration update and service request |
| 24501-239653-A2-01 | A2 | 2 | UNFIXED | C1-245802 | 3/3 | No rule for replacing the old value after an SNPN provides on-demand NSSAI |
| 24501-241250-A1-01 | A2 | 2 | UNFIXED | C1-244536 | 2/3 | On-demand NSSAI entry with an omittable timer conflicts with fixed octet endpoint |
| 24501-241380-B1-01 | B1 | 2 | UNFIXED | C1-257385 | 3/3 | Complete SNPN identity required to be obtained from a 5G-GUTI that does not contain a NID |
| 24501-241818-A1-01 | A1 | 2 | UNFIXED | C1-243405 | 2/3 | UE emergency-registered over S1 moving to N1 is required to use two registration types simultaneously |
| 24501-241834-B1-01 | B1 | 2 | UNFIXED | C1-242605 | 3/3 | De-registration message still required to contain an exact duration when the unavailability period duration is unknown |
| 24501-241835-A2-01 | A2 | 2 | UNFIXED | C1-243551 | 3/3 | LADN dynamic configuration conversion condition lacks a temporal qualifier distinguishing historical and current state |
| 24501-242613-A2-01 | A2 | 2 | UNFIXED | C1-253585 | 3/3 | No container construction rule for a non-LADN CIoT session outside the LADN service area |
| 24501-242698-A2-01 | A2 | 2 | UNFIXED | C1-260502 | 2/3 | Emergency exception in non-allowed areas does not restrict which sessions may be re-established |
| 24501-243264-A1-01 | A1 | 2 | UNFIXED | C1-255683 | 3/3 | Expiry of the only allowed slice requires sending an empty Allowed NSSAI that cannot be encoded |
| 24501-243660-A2-01 | A2 | 2 | UNFIXED | C1-255683 | 3/3 | No abnormal-case handling path for erroneous cause values in a cell shared by a PLMN and an SNPN |
| 24501-243942-A1-01 | A2 | 2 | UNFIXED | C1-234332 | 3/3 | Local 5GSM back-off prohibition conflicts with the mandatory sending of RELEASE COMPLETE |
| 24501-244360-A2-01 | A2 | 2 | UNFIXED | C1-245545 | 3/3 | Request type added to the NSSAA network abort rule lacks a corresponding UE-side exception |
| 24501-244619-A1-01 | A1 | 2 | UNFIXED | C1-253707 | 3/3 | Two different 5GMM states required after an unprotected non-3GPP SERVICE REJECT with cause #36 |
| 24501-244985-A1-02 | A1 | 2 | UNFIXED | C1-255262 | 3/3 | Mandatory reporting of PS data off activation outside NS-AoS conflicts with the 5GSM prohibition |
| 24501-244995-A2-01 | A2 | 2 | UNFIXED | C1-245109 | 3/3 | Unclear timing of the running check on eCall timers that were stopped earlier |
| 24501-250511-A2-01 | A2 | 2 | UNFIXED | C1-260502 | 3/3 | No state coordination after a failed LP-WUSPS update without a new 5G-GUTI |
| 24501-250799-A2-01 | A2 | 2 | UNFIXED | C1-260524 | 3/3 | Network fallback without LP-WUSPS update IE still makes the UE use non-existent new information |
| 24501-250800-A1-01 | A1 | 2 | UNFIXED | C1-260223 | 3/3 | Requirement to keep both new and old LP-WUSPS information conflicts with requirement to delete old information |
| 24501-251176-A2-01 | A2 | 2 | UNFIXED | C1-255683 | 3/3 | No subsequent 5GMM state for initial registration reject with cause #15 containing protected extended IEs |
| 24501-251181-A1-01 | A1 | 2 | UNFIXED | C1-256354 | 3/3 | Immediate disaster roaming registration conflicts with the wait timer when valid and invalid access identities coexist |
| 24501-251195-A1-01 | A1 | 2 | UNFIXED | C1-263870 | 3/3 | ATSSS-LL any mode fallback conditions require both all modes and active-standby only |
| 24501-252231-A1-01 | A1 | 2 | UNFIXED | C1-260575 | 3/3 | Listing relay authentication as a specific procedure conflicts with the single-procedure rule |
| 24501-252266-A2-01 | A2 | 2 | UNFIXED | C1-260502 | 3/3 | No local derivation rule when mapped values of the partially allowed NSSAI are omitted |
| 24501-253663-B1-01 | B1 | 2 | UNFIXED | C1-255268 | 3/3 | Permitted 255-octet MID tag cannot be represented by the single-octet outer length |
| 24501-253708-A2-01 | A2 | 2 | UNFIXED | C1-255316 | 3/3 | T3585 applicable only to the current access is not stopped after successful CIoT transmission |
| 24501-256488-B2-01 | B2 | 2 | UNFIXED | C1-245802 | 3/3 | Time-validity restoration re-advertises an S-NSSAI that failed NSSAA as allowed |
| 24501-256595-A1-01 | A1 | 2 | UNFIXED | C1-260502 | 3/3 | Configuration update containing partially allowed NSSAI requires both releasing and keeping the N1 connection |
| 24501-256596-A2-01 | A2 | 2 | UNFIXED | C1-260507 | 2/3 | Undefined name HPAEP makes the network policy capability condition unclear |
| 24501-257468-A2-01 | A2 | 2 | PARTIAL | C1-257471 | 3/3 | Partially allowed alternative S-NSSAI lacks a PDU session establishment replacement branch |
| 24501-257469-A2-01 | A2 | 2 | UNFIXED |  | 3/3 | PDU-triggered alternative S-NSSAI update lacks a partially allowed NSSAI branch |
| 24501-257470-A2-01 | A2 | 2 | UNFIXED | C1-256602 | 3/3 | Missing timer-stop guidance after the alternative S-NSSAI becomes available for a UE not supporting partially allowed NSSAI |
| 24501-257560-A2-01 | A2 | 2 | UNFIXED | C1-260502 | 3/3 | Missing rule for the AMF to stop the slice deregistration inactivity timer when a zero value is received but not sent |
| 24501-260524-A1-01 | A1 | 2 | UNFIXED | C1-261484 | 3/3 | AMF is required to both store and delete the status in the same LP-WUS disabled branch |
| 24501-261620-B2-01 | B2 | 2 | UNFIXED |  | 2/3 | Ending disaster roaming stores a regional provision of service restriction in the forbidden TAIs for roaming list |
| 24501-261620-B2-02 | B2 | 2 | UNFIXED |  | 3/3 | Ending disaster roaming restricted by access technology broadens the restriction to the entire tracking area |
| 24501-262561-A1-01 | A1 | 2 | UNFIXED | C1-263540 | 3/3 | Conflicting sources for the geographical location of non-satellite exclusion list entries |
| 24501-262561-A2-01 | A2 | 2 | UNFIXED |  | 3/3 | Incomplete trigger condition for PLMN selection after removal of a list entry in limited service state |
| 24501-262561-B2-01 | B2 | 2 | UNFIXED | C1-263540 | 3/3 | Condition for sending cause #78 over non-satellite access exceeds its applicability scope |
| 33501-182579-SC-004 | A2 | 2 | UNFIXED | S3-183618 | 3/3 | CR 182579 introduced an ambiguous requirement for the UE to reconstruct the full downlink NAS COUNT from its stored count and four received low-order bits. The stated greater-than constraint does not select a unique value. The instruction to store the “received” count is also ambiguous because only four bits were received. |
| 33501-183685-SC-003 | A2 | 2 | FIXED | S3-210750 | 3/3 | The v15.03.00 text retains an encoded index for encrypted HTTP header values after removing the rule that gives the index its meaning and replacing the encrypted-value array with a JSON patch document. |
| 33501-190556-SC-004 | A2 | 2 | PARTIAL | 191783 | 3/3 | The added rule for an access that is not CM-CONNECTED fails to identify which NAS security context the AMF and UE must activate on that access after an SMC on the other access. |
| 33501-210750-SC-005 | A1 | 2 | UNFIXED |  | 3/3 | The first published snapshot combines an RFC 6902 patch-document definition with a requirement for an array of attribute values addressed by index, without a rule resolving the conflict. |
| 33501-211686-SC-002 | A2 | 2 | UNFIXED |  | 3/3 | The added AAA-S authorization check has no specified failure outcome in the revocation procedure. |
| 33501-214446-SC-065 | A2 | 2 | UNFIXED |  | 2/3 | The new AAA-based primary authentication procedure requires the AUSF to invoke Nnssaaf_AIWF_Authenticate, but the specified NSSAAF service is named Nnssaaf_AIW_Authenticate. The required operation is therefore undefined. |
| 33501-234821-G1 | A2 | 2 | UNFIXED | S3-231607 | 3/3 | SNPN identity is matched only against PLMN identities in SEPP forwarding rules |
| 33501-234822-G1 | B2 | 2 | UNFIXED | S3-251686 | 3/3 | SNPN identity is matched only against PLMN identities in SEPP forwarding rules |
| 33501-254742-SC-005 | A2 | 2 | UNFIXED |  | 3/3 | For PRINS via an RI, the new abnormal-PLMN-ID check depends on an RI-to-PLMN mapping that the introduced clause only says the SEPP should maintain; behavior for an absent mapping is unspecified. |
| 1803796__c2/W2 | A2 | 2 | UNFIXED | R2-1902350 | 3/3 | PUCCH spatial relation MAC CE: no UE behaviour when more than one Si is set to 1 |
| 1803854__c5/W2 | A1 | 2 | UNFIXED | R2-1911530 | 3/3 | 'Ignore UL grant indicating SUL switch during RA' conflicts with contention resolution that requires that UL grant |
| 1809200__c1/W1 | A2 | 2 | UNFIXED | R2-1813020 | 3/3 | BFR CSI-RS fallback to QCL'd SSB uses two different, undefined trigger conditions for preamble and PRACH occasion |
| 1809243__c1/W3 | B1 | 2 | UNFIXED | R2-1813034 | 3/3 | Query triggered when the prohibit timer is not configured can never be sent or cancelled, and blocks later requests |
| 2001467__c1/W2 | A2 | 2 | UNFIXED | R2-2506232 | 3/3 | No normative action for resuming the delayed RA transmission when the matching PDCCH order arrives |
| 2002382__c2/W1 | A2 | 2 | UNFIXED | R2-2006080 | 3/3 | "that Serving Cell" has no clear referent when the BWP-switching PDCCH targets several Serving Cells or a dormancy SCell group |
| 2002382__c2/W2 | A1 | 2 | UNFIXED | R2-2006323 | 3/3 | Mandatory RA re-initiation after switching an SCell into the dormant BWP conflicts with the ban on UL/RACH in the dormant BWP |
| 2002400__c1/W1 | A2 | 2 | UNFIXED | R2-2506304 | 3/3 | Mapping of Spatial Relation for Resource IDi to the i-th Positioning SRS resource is undefined |
| 2002400__c1/W2 | A2 | 2 | UNFIXED | R2-2306893 | 3/3 | With C=0, the Cell ID/BWP ID field claims to locate 'all resources', including SSB/DL-PRS resources identified by PCI or DL-PRS ID |
| 2002413__c2/W2 | A2 | 2 | UNFIXED | R2-2008650 | 2/3 | No defined behaviour when the 2-step group carried over has no 4-step counterpart |
| 2002413__c3/W1 | A2 | 2 | UNFIXED | R2-2006323 | 3/3 | MSGA payload size mismatch when the UE falls back from 2-step CFRA to 2-step CBRA is not handled |
| 2002413__c6/W1 | A2 | 2 | UNFIXED | R2-2102484 | 3/3 | BWP-switching rule depends on RA completion 'upon reception of this PDCCH', but in 2-step RA (5.1.4a) completion can only be known after the PDSCH is decoded |
| 2005760__c1/W1 | A2 | 2 | UNFIXED | R2-2102484 | 3/3 | DAPS non-DAPS-DRB 'shall not select' rule in 5.4.3.1.3 contradicts the mandatory selection rule of 5.4.3.1.2 |
| 2005797__c2/W1 | A2 | 2 | UNFIXED | R2-2010900 | 3/3 | The undefined term 'cell list' decides when the CORESET Pool ID field is ignored |
| 2005797__c2/W2 | A2 | 2 | UNFIXED | R2-2010166 | 3/3 | The scope of 'coresetPoolIndex is not configured for any CORESET' is not stated |
| 2005797__c4/W1 | A2 | 2 | UNFIXED | R2-2008562 | 3/3 | Inconsistent index mapping between Fi / Resource IDi and SRS Resource IDi in the Serving Cell Set based SRS Spatial Relation Indication MAC CE |
| 2005853__c1/W1 | A2 | 2 | UNFIXED | R2-2102484 | 3/3 | No rule left for which HARQ processes count as 'configured for a configured uplink grant' when harq-ProcID-Offset is configured |
| 2005853__c2/W1 | A2 | 2 | UNFIXED | R2-2102484 | 3/3 | Scope of 'lbt-FailureRecoveryConfig is not configured' in SR_COUNTER rule is undefined |
| 2005970__c3/W1 | A2 | 2 | UNFIXED | R2-2008529 | 3/3 | The 'activated configured sidelink grant' condition has no defined meaning for configured grant Type 1 |
| 2005970__c4/W1 | A2 | 2 | PARTIAL | R2-2203673 | 2/3 | HARQ Process ID of a dynamic SL grant is never explicitly 'set'/associated to a Sidelink process, yet the retransmission check depends on that association |
| 2005970__c5/W1 | A2 | 2 | UNFIXED | R2-2008651 | 2/3 | "PSFCH reception is absent" is undefined and does not exclude PSFCH occasions the TX UE itself did not monitor |
| 2006434__c1/W1 | A2 | 2 | UNFIXED | R2-2506304 | 2/3 | S field value and meaning not defined when A/D=0, creating a double presence condition for Spatial Relation fields |
| 2008180__c1/W1 | A1 | 2 | UNFIXED | R2-2401875 | 3/3 | New 'no RACH on dormant BWP' rule conflicts with mandatory RA re-initiation after PDCCH-triggered BWP switching to dormant BWP |
| 2010949__c1/W1 | A2 | 2 | UNFIXED | R2-2313973 | 3/3 | HARQ-buffer flush conditions refer to feedback for 'this transmission', which the 'generate a transmission' procedure evaluates before that feedback can exist |
| 2105042__c1/W1 | A2 | 2 | UNFIXED | R2-2405998 | 3/3 | SL CG HARQ Process ID uses PeriodicitySL via a dangling reference to 5.8.3, which never defines it |
| 2111426__c1/W1 | A2 | 2 | UNFIXED | R2-2213146 | 2/3 | Sidelink Redundancy version set to an undefined 'selected value' |
| 2203556__c1/W1 | A2 | 2 | UNFIXED | R2-2206217 | 3/3 | Two overlapping 'Upon initiation of the Random Access procedure' BWP rules for (e)RedCap UEs in RRC_IDLE/RRC_INACTIVE, with no defined relationship or precedence |
| 2203673__c1/W1 | A2 | 2 | UNFIXED | R2-2313367 | 3/3 | SL DRX timers are not tied to any DRX group or Serving Cell, but Active Time is defined per DRX group via 'running on any Serving Cell in the DRX group' |
| 2203673__c2/W3 | A2 | 2 | UNFIXED | R2-2405998 | 3/3 | No fallback when the received preferred resource set has no suitable resource and the UE has no own sensing result |
| 2203818__c2/W1 | A2 | 2 | UNFIXED | R2-2313965 | 2/3 | No padding LCID in the MBS broadcast LCID table, so broadcast MAC PDUs cannot signal padding |
| 2203946__c1/W1 | A1 | 2 | UNFIXED | R2-2206490 | 3/3 | 5-bit Destination Index cannot hold a sequential index across several destination lists |
| 2204216__c1/W1 | A1 | 2 | UNFIXED | R2-2206490 | 3/3 | Ongoing CG-SDT with cg-SDT-TimeAlignmentTimer not running forbids the Msg3 that a Random Access procedure during CG-SDT must send |
| 2204220__c1/W1 | A2 | 2 | UNFIXED | R2-2302296 | 3/3 | Unclear whether RA 'for beam failure recovery of both BFD-RS sets of SpCell' counts as 'SpCell beam failure recovery' for RA resource and parameter selection |
| 2204220__c4/W1 | A2 | 2 | UNFIXED | R2-2206862 | 3/3 | 3-bit Power Control Set IDi field carries a 1..8-valued PUCCH-PowerControlSetInfoId with no offset/encoding rule |
| 2204250__c1/W1 | A2 | 2 | UNFIXED |  | 3/3 | Desired Guard Symbol query procedure does not say which timing-mode variant of the Desired Guard Symbols MAC CE to generate |
| 2204250__c2/W1 | A2 | 2 | UNFIXED | R2-2313965 | 3/3 | The Guard Symbols procedure does not say which of the three Desired/Provided Guard Symbols MAC CE variants (Case-1, Case-6, Case-7) to use |
| 2206248__c1/W1 | A2 | 2 | UNFIXED | R2-2302296 | 2/3 | numEntry semantics self-contradictory (field = N-1 but 00 maps to N=2) |
| 2206319__c3/W2 | A2 | 2 | UNFIXED | R2-2405998 | 3/3 | Pre-emption reselection refers to a 'destination UE selected ... above' that 5.22.1.2a never selects |
| 2206379__c1/W1 | A1 | 2 | UNFIXED | R2-2401875 | 3/3 | Suspending PSCell CG Type 1 on SCG deactivation conflicts with the MAC reset that treats TATs as expired, which clears all configured grants |
| 2206771__c1/W1 | A2 | 2 | UNFIXED | R2-2313973 | 3/3 | NDI-toggle rules do not cover a HARQ process previously used for MCCH-RNTI / broadcast G-RNTI |
| 2206771__c1/W2 | A2 | 2 | UNFIXED | R2-2313790 | 2/3 | MAC reset exception refers to a single, undefined 'DL HARQ process being used for MBS broadcast' |
| 2206862__c1/W1 | A2 | 2 | UNFIXED | R2-2401875 | 3/3 | Any DL assignment stops configuredGrantTimer of the 'HARQ process for initial transmission with CCCH message', with no time limit |
| 2206866__c1/W1 | A2 | 2 | UNFIXED | R2-2401927 | 3/3 | NTN ra-ContentionResolutionTimer expiry: 'after the start of the timer' does not say which start (first start or latest restart) |
| 2208858__c1/W1 | A2 | 2 | UNFIXED | R2-2603231 | 3/3 | Configured SL grant without PUCCH: unclear which PSSCH transmission starts drx-HARQ-RTT-TimerSL |
| 2208966__c1/W1 | A2 | 2 | UNFIXED | R2-2309196 | 3/3 | Cell info IDij content shrunk to 14 bits but field length left at 15 bits in Child IAB-DU Restricted Beam Indication MAC CE |
| 2208966__c1/W2 | A2 | 2 | UNFIXED |  | 3/3 | Timing Case Indication MAC CE padding: disregarded fields counted among the N real fields; sender padding content no longer specified |
| 2209049__c1/W1 | A2 | 2 | UNFIXED | R2-2401875 | 3/3 | SI-request-on-SUL exception (monitor initialDownlinkBWP) conflicts with the generic RA-initiation BWP rule that uses the RedCap DL BWP / active DL BWP |
| 2209248__c1/W1 | A2 | 2 | UNFIXED | R2-2401873 | 3/3 | Unified TCI MAC CE: the codepoint mapping counts 'TCI state ID fields', but a codepoint with Pi=1 holds two such fields |
| 2212335__c1/W1 | A2 | 2 | UNFIXED | R2-2314039 | 3/3 | A TAR triggered after MAC PDU assembly is cancelled by a stale TAR MAC CE, and so are its SR and Random Access procedure |
| 2213354__c1/W1 | A2 | 2 | UNFIXED | R2-2314039 | 3/3 | BWP of TCI states for joint unifiedTCI-StateType left undefined when C=0 (only a UL BWP ID is signalled) |
| 2213354__c1/W2 | A2 | 2 | UNFIXED |  | 3/3 | Undefined 'reference BWP' and no selection rule between 'active BWP or the reference BWP' for CORESET#0 unified TCI states |
| 2302046__c1/W1 | A2 | 2 | UNFIXED | R2-2304760 | 3/3 | Unicast DCR reception uses the sl-DRX-GC-BC-Cycle offset equation, but no cycle or on-duration timer is selected for a unicast destination |
| 2302296__c1/W1 | A2 | 2 | UNFIXED | R2-2314039 | 3/3 | Switching between per-cell and per-BFD-RS-set BFD on DL BWP switch is not specified |
| 2313675__c1/W1 | B1 | 2 | UNFIXED | R2-2401873 | 3/3 | BRID/DAA fallback pool selection leads to a grant on which A2X data can never be multiplexed |
| 2313693__c1/W1 | A1 | 2 | UNFIXED | R2-2504799 | 3/3 | Resume with the pre-failure forwarding configuration conflicts with applying side control MAC CEs received during BFR |
| 2313823__c2/W1 | A2 | 2 | UNFIXED | R2-2404486 | 3/3 | DRX_SFN_COUNTER overflow/wrap-around behaviour undefined for non-integer DRX cycles |
| 2313823__c3/W1 | A2 | 2 | UNFIXED | R2-2401842 | 3/3 | PSI-based SDU discard MAC CE has room for only 8 DRBs; no rule for more than 8 eligible DRBs |
| 2313962__c1/W2 | A2 | 2 | UNFIXED | R2-2603468 | 3/3 | State-based trigger 'when the MAC entity is configured with rach-LessHO' leaves timing of NTA setting and TAT start undefined |
| 2313962__c2/W1 | A2 | 2 | UNFIXED | R2-2409699 | 3/3 | No validity rule for RACH-less CG occasions on a different SSB after the first/initial transmission |
| 2314028__c2/W1 | B1 | 2 | UNFIXED | R2-2401927 | 3/3 | Fallback to a higher Msg1 repetition number can never happen because the higher-repetition set is always 'not available' under 5.1.1c |
| 2314028__c2/W2 | A2 | 2 | UNFIXED | R2-2506229 | 3/3 | PRACH occasion set determined for an undefined 'Msg1 repetition number applicable', which may contain several values and is not updated after fallback |
| 2314028__c4/W2 | A2 | 2 | UNFIXED | R2-2405892 | 2/3 | Presence of 'PCMAX,f,c for assumed PUSCH' octet for the SpCell of the other MAC entity is undefined |
| 2314028__c4/W3 | A2 | 2 | PARTIAL | R2-2405361 | 3/3 | Omission rule for non-dynamic-power-sharing band combinations ignores the new assumed-PUSCH octets and the Ek bitmap |
| 2314030__c1/W1 | A2 | 2 | UNFIXED | R2-2603160 | 2/3 | MAC reset cancels triggered SL consistent LBT failure but does not say whether SL_LBT_COUNTER is reset |
| 2314030__c3/W1 | A1 | 2 | UNFIXED | R2-2405892 | 3/3 | NOTE 5 (no NACK-only in SL-U) contradicts the normative else-branch that mandates NACK-only groupcast feedback |
| 2314030__c3/W3 | A2 | 2 | UNFIXED | R2-2405998 | 3/3 | Per-carrier numConsecutiveDTX: no (re)initialization when a carrier is (re)selected and undefined set of 'carriers applied' |
| 2314030__c3/W4 | A2 | 2 | UNFIXED | R2-2411092 | 3/3 | RA fallback for SL consistent LBT failure SR initiated on unspecified 'the Serving Cell' |
| 2314030__c4/W1 | A2 | 2 | UNFIXED | R2-2405771 | 2/3 | sl-LBT-RecoveryTimer is said to be for mode 2 only, but the procedure starts it in every mode |
| 2314030__c4/W2 | A2 | 2 | UNFIXED | R2-2401873 | 3/3 | RLF condition 'triggered in all RB sets' does not say whether cancelled failures count |
| 2314031__c1/W2 | A2 | 2 | UNFIXED | R2-2401842 | 3/3 | The phrase 'inactivePosSRS-TimeAlignmentTimer or ...ValidityAreaTAT is not running' in the UL transmission restriction has two readings |
| 2314031__c3/W2 | A2 | 2 | UNFIXED | R2-2410176 | 3/3 | Inconsistent TS 38.212 SCI clause for dedicated SL-PRS pool resource reselection after pre-emption |
| 2314031__c4/W1 | A2 | 2 | UNFIXED | R2-2401873 | 2/3 | SL-PRS-over-UL prioritization in 5.22.1.3.5 is not recognised by the UL HARQ rule in 5.4.2.2, which only checks 5.22.1.3.1a |
| 2314031__c5/W2 | A2 | 2 | UNFIXED | R2-2401873 | 3/3 | Dedicated-pool SL-PRS ID matching uses undefined singular 'UE's source ID' / 'UE's destination layer-2 ID' |
| 2314039__c1/W1 | A2 | 2 | UNFIXED | R2-2404490 | 3/3 | Cross-RRH MAC CE TCI State ID for CORESET 0 omits the unified-TCI (dl-OrJoint-TCI-State) list that the TCI State Indication MAC CE it is an alternative to already supports |
| 2314040__c1/W1 | A2 | 2 | UNFIXED | R2-2508718 | 3/3 | PDCCH-ordered RA for an LTM candidate cell is completed before the LBT-failure handling is evaluated |
| 2314040__c2/W1 | A2 | 2 | UNFIXED | R2-2603231 | 3/3 | The 'ongoing RACH-less LTM cell switch' state has no end condition when the cell switch fails or is aborted |
| 2402048__c1/W1 | A2 | 2 | UNFIXED | R2-2411092 | 3/3 | Multiple Entry PHR: two PCMAX,f,c,k values are never obtained when phr-AssumedPUSCH-Reporting is configured, yet the STx2P CE is selected |
| 2402048__c1/W2 | A2 | 2 | UNFIXED | R2-2404490 | 3/3 | sTx-2Panel overlap definition does not cover RAR/MSGA grants, which have no srs-ResourceSetId/coresetPoolIndex |
| 2405998__c1/W1 | A1 | 2 | UNFIXED | R2-2407593 | 3/3 | Fallback pool selection for A2X data conflicts with LCP exclusion of A2X Destinations on non-A2X grants |
| 2405998__c1/W2 | A2 | 2 | UNFIXED | R2-2407593 | 3/3 | Per-pool sl-A2X-Service in pool selection vs list-level sl-A2X-Service in LCP Destination selection |
| 2406030__c1/W1 | A1 | 2 | UNFIXED | R2-2506229 | 3/3 | MAC CE Repetition number = 0 conflicts with the rach-ConfigDedicated Msg1 repetition branch for LTM CFRA |
| 2406030__c1/W2 | A2 | 2 | UNFIXED | R2-2407628 | 3/3 | No fallback when the (e)RedCap + Msg1-repetition RA resource set required for an LTM MAC CE repetition does not exist |
| 2406073__c1/W1 | A2 | 2 | UNFIXED |  | 3/3 | Number and presence of PCMAX octets is undefined for a cell with two Type 1 PHs that is not SDM/SFN in the STx2P Multiple Entry PHR |
| 2406092__c1/W2 | A2 | 2 | UNFIXED | R2-2603231 | 2/3 | Time instant at which DRX_SFN_COUNTER is initialised removed, leaving it undefined relative to the SFN wrap increment |
| 2406132__c1/W1 | A2 | 2 | UNFIXED | R2-2603160 | 3/3 | 'MAC PDU is received on a NTN' guard used in a branch that is also triggered by PDCCH-scheduled multicast and by failed decoding |
| 2407641__c1/W1 | A2 | 2 | UNFIXED | R2-2506232 | 2/3 | msg1-RepetitionTimeOffsetROGroup is initialized on fallback but is never defined or used in MAC |
| 2407877__c1/W1 | B1 | 2 | UNFIXED | R2-2508718 | 3/3 | eRedCap-to-RedCap fallback for CFRA can never be reached (or the eRedCap branch itself is dead) |
| 2410724__c1/W1 | A2 | 2 | UNFIXED | R2-2503718 | 3/3 | Initial vs retransmission designation undefined when the MCSt initial loop yields several opportunities per period and the HARQ-retransmission branch is also entered (multiple MAC PDUs) |
| 2410724__c1/W2 | A2 | 2 | UNFIXED | R2-2503718 | 2/3 | Rule that only the first-in-time MCSt opportunity is initial does not cover the multiple-TBs MCSt case |
| 2411181__c1/W2 | A2 | 2 | UNFIXED | R2-2500603 | 2/3 | Ci bit of Sidelink Configured Grant Confirmation MAC CE ambiguous when sl-ConfigIndexCG i and sl-PRS-ConfigIndexCG i coexist |
| 2501475__c1/W1 | A2 | 2 | UNFIXED |  | 3/3 | Unclear scope of 'at least one QoS profile ... cannot be mapped' leaves the all-mapped multi-value case uncovered |
| 2501601__c1/W1 | A2 | 2 | UNFIXED | R2-2313973 | 3/3 | GC/BC SL DRX parameter selection has no applicable branch when all QoS profiles map to multiple different per-QoS values |
| 2504501__c1/W1 | A1 | 2 | UNFIXED | R2-2508718 | 3/3 | Joint prioritization of the two 8Tx grants exists only in a NOTE and conflicts with the normative per-grant priority rule in LCH-based prioritization |
| 2506229__c1/W1 | A2 | 2 | UNFIXED | R2-2508718 | 2/3 | Broken if/if/else-if chain lets the stored CLTM TA and the measured TA both be applied |
| 2506229__c3/W2 | A2 | 2 | UNFIXED | R2-2508718 | 3/3 | L3-based CLTM execution: no action when the RACH-less branch is entered but its inner TA condition fails |
| 2506571__c1/W1 | A2 | 2 | UNFIXED | R2-2508718 | 3/3 | SIB1 request is not excluded from feature-based RA resource set selection and Msg1-repetition handling |
| 2506571__c2/W1 | A2 | 2 | UNFIXED | R2-2509165 | 3/3 | ConfigIndexi is not linked to any RRC-configured on-demand SSB configuration |
| 2506571__c2/W2 | A2 | 2 | UNFIXED |  | 3/3 | Ci semantics undefined for configured SCells that have no on-demand SSB configuration |
| 2506606__c1/W1 | A2 | 2 | UNFIXED | R2-2508718 | 3/3 | Initial RO_TYPE undefined for CBRA when only one of sbfd-RSRP-ThresholdRO-Type / sbfd-RSRP-ThresholdRO-TypeUsage is configured |
| 2506606__c2/W1 | A2 | 2 | UNFIXED | R2-2508718 | 3/3 | Repetition-only branch is scoped to the selected RO type, but the default Msg1 repetition number still comes from the whole BWP |
| 2506606__c4/W1 | B1 | 2 | UNFIXED | R2-2508718 | 3/3 | Re-initialising preambleTransMax at an RO type switch can make the Random Access problem check unreachable |
| 2506613__c1/W1 | A2 | 2 | UNFIXED | R2-2601179 | 3/3 | lpwus-PDCCH-MonitoringTimer start rule refers to 'this DRX group' without any DRX-group binding |
| 2506613__c1/W3 | A2 | 2 | UNFIXED | R2-2603231 | 2/3 | Fallback condition for starting drx-onDurationTimer when LP-WUS cannot be monitored is open-ended ('e.g.') |
| 2506619__c1/W1 | A2 | 2 | UNFIXED | R2-2603160 | 3/3 | Multiple Entry DSR content undefined for pending-DSR LCGs not configured with dsr-ReportingThresList when LCG configurations are mixed |
| 2506619__c2/W2 | A2 | 2 | UNFIXED | R2-2603160 | 3/3 | Multiple Entry DSR content undefined for LCGs without dsr-ReportingThresList |
| 2508177__c1/W2 | A2 | 2 | UNFIXED | R2-2603160 | 3/3 | RO=1 sets 2nd-RO without requiring SBFD RACH to be configured for the LTM target |
| 2509327__c1/W1 | A1 | 2 | UNFIXED | R2-2603160 | 3/3 | f_id for rach-ConfigAdapt ROs starting at msg1-FDM conflicts with the 0 ≤ f_id < 8 range of the RA-RNTI formula |
| 2509456__c1/W4 | A2 | 2 | UNFIXED | R2-2603468 | 3/3 | Scope of 'any PUSCH transmission' for multipanelSchemeSDM is unclear |
| 2603468__c1/W1 | A2 | 2 | UNFIXED |  | 3/3 | After the PTAG TAT-expiry fallback, the spec does not say whether the RACH-less CLTM switch ends or what happens to its retained configured grant |
| 24501-233872-A2-01 | A2 | 3 | UNFIXED | C1-260502 | 3/3 | SNPN-keyed backoff combinations retain current-PLMN retry prohibition in four newly inserted SNPN branches. A UE can read scope as current S |
| 24501-233971-B2-01 | B2 | 3 | UNFIXED | C1-241852 | 3/3 | Deregistering non-3GPP access deletes the still-effective 3GPP partial rejection in unchanged TA; v20 retains unqualified deletion. |
| 24501-233975-A2-01 | A2 | 3 | UNFIXED | C1-239658 | 3/3 | Required unavailability info in initial DEREGISTRATION REQUEST has no no-context protected-container path; v20 retains gap with renamed IE. |
| 24501-233981-A2-01 | A2 | 3 | PARTIAL | C1-237750 | 3/3 | Registration activation enters NO-CELL-AVAILABLE but may leave AS active; mandatory cell selection then exits state before declared period e |
| 24501-234372-B1-02 | B1 | 3 | UNFIXED | C1-235617 | 2/3 | Peips initial undefined value |
| 24501-236231-B1-01 | B1 | 3 | UNFIXED | C1-251831 | 3/3 | Ns Aos Unknown Ue |
| 24501-236532-A2-01 | A2 | 3 | UNFIXED | C1-244999 | 3/3 | T3540 table entry for cause #36 lacks corresponding start and expiry handling branches |
| 24501-238096-A2-01 | A2 | 3 | UNFIXED | C1-244306 | 2/3 | No transmit value defined for bit 4 in the PEI Remote UE ID encoding |
| 24501-238123-A2-01 | A2 | 3 | UNFIXED | C1-244288 | 3/3 | Missing immediate abort path for lower-layer transmission failure in UE-to-UE relay |
| 24501-239317-A2-01 | A2 | 3 | UNFIXED | C1-255683 | 3/3 | MCS-only change is blocked by the outer precondition of the MPS update |
| 24501-239328-A2-01 | A2 | 3 | UNFIXED | C1-255683 | 3/3 | Precedence between the forbidden list exception for registration reject in connected mode and cause-value-specific storage rules is unclear |
| 24501-239671-A2-01 | A2 | 3 | UNFIXED | C1-244978 | 3/3 | Order of stopping and restarting the timer of the other access is unclear after establishing a single-access MA PDU session |
| 24501-242624-A2-01 | A2 | 3 | UNFIXED | C1-245802 | 3/3 | No handling rule for pending downlink data of a session retained after the LADN policy time window expires |
| 24501-242643-A2-01 | A2 | 3 | UNFIXED | C1-245811 | 2/3 | SNPN emergency recovery branch requires re-enabling an undefined PLMN |
| 24501-242706-A1-01 | A1 | 3 | UNFIXED | C1-245019 | 3/3 | CONFIGURATION UPDATE COMMAND received on the other access is required to be both processed and ignored |
| 24501-243713-A1-01 | A2 | 3 | UNFIXED | C1-251128 | 3/3 | Disaster roaming wait timer has two different restart durations after the UE is switched on again |
| 24501-243928-B2-01 | B2 | 3 | UNFIXED | C1-245802 | 3/3 | 3GPP partially allowed NSSAI update incorrectly clears rejection state for non-3GPP access |
| 24501-244619-B1-01 | B1 | 3 | UNFIXED | C1-255683 | 2/3 | Precondition of an ongoing onboarding initial registration cannot be met on the same access in non-registration procedures |
| 24501-245046-A2-01 | A2 | 3 | UNFIXED | C1-260502 | 2/3 | Unclear which location validity area is cleared when GIN validity changes |
| 24501-250714-B2-01 | B2 | 3 | PARTIAL | C1-255654 | 3/3 | RAT-specific cause #15 is handled as a restriction on the entire TAI |
| 24501-251146-A1-01 | A1 | 3 | UNFIXED | C1-256354 | 3/3 | PLMN reselection after expiry of the disaster roaming wait timer requires both starting and not restarting the timer |
| 24501-251146-A1-02 | A1 | 3 | UNFIXED | C1-256354 | 3/3 | Return wait timer after disaster requires both starting and not restarting when a second disaster ends |
| 24501-252221-A1-01 | A1 | 3 | UNFIXED | C1-255636 | 3/3 | MaxRetryTimer and generic T3502 start rule require starting the timer twice for the same event |
| 24501-252539-B2-01 | A1 | 3 | UNFIXED |  | 3/3 | Precedence direction in the NOTE on media-specific QoS rules is reversed |
| 24501-260529-A2-01 | A2 | 3 | UNFIXED | C1-262565 | 2/3 | Missing REGISTRATION COMPLETE branch when the SOR counter check fails |
| 24501-262561-B2-02 | B2 | 3 | UNFIXED |  | 3/3 | Successful registration over one access technology clears exclusion entries of another access technology |
| 1803796__c1/W1 | A2 | 3 | UNFIXED | R2-2203824 | 2/3 | Activation state of MAC-CE-activated semi-persistent resources across SCell deactivation/reactivation is undefined |
| 1803854__c4/W1 | A2 | 3 | UNFIXED | R2-2401875 | 3/3 | sCellDeactivationTimer restart on configured grant/assignment activity does not say which Serving Cell the activity must be on |
| 1803854__c5/W1 | A2 | 3 | UNFIXED | R2-2102484 | 3/3 | Restart condition for the BWP inactivity timer on configured grant/assignment refers to a non-existent 'this PDCCH' |
| 1811829__c1/W1 | A2 | 3 | UNFIXED | R2-1816908 | 3/3 | Not starting bwp-InactivityTimer on a PDCCH switch to the default/initial DL BWP is undermined by the unchanged scheduling-PDCCH restart branch; the spec does not say whether that branch is evaluated before or after the switch |
| 1813020__c1/W1 | A2 | 3 | UNFIXED | R2-1908421 | 2/3 | Branch condition 'met during the backoff time' refers to a future interval and has no defined evaluation time |
| 1813020__c1/W2 | A2 | 3 | UNFIXED | R2-1818152 | 3/3 | Undefined term 'criteria (as defined in 5.1.2) to select contention-free Random Access Resources' |
| 1818761__c1/W1 | A2 | 3 | UNFIXED | R2-1907723 | 2/3 | P field definition of the Multiple Entry PHR ties power-management backoff to NR-only P-MPRc references, although the field is also sent for E-UTRA Serving Cells |
| 1916172__c1/W2 | A1 | 3 | UNFIXED | R2-2004423 | 3/3 | An informative NOTE allows CSI on PUCCH outside Active Time while the normative text prohibits it |
| 2001467__c1/W1 | B1 | 3 | UNFIXED | R2-2313973 | 3/3 | New 'delay until PDCCH order' branch for SCell without pusch-Config can never be reached because the preceding CFRA branch always applies |
| 2001924__c3/W1 | A2 | 3 | UNFIXED | R2-2006323 | 2/3 | Which Serving Cell may carry the SCell LBT failure MAC CE is ambiguous: 'has not been triggered' versus 'triggered and not cancelled' |
| 2002316__c2/W1 | A1 | 3 | UNFIXED | R2-2008630 | 2/3 | State of a deactivated SL configured grant Type 2 is undefined until the confirmation MAC CE is sent on UL |
| 2002316__c3/W1 | B1 | 3 | UNFIXED | R2-2006180 | 3/3 | SL-BSR 'else' branch requires the very configuration that the branch excludes, so it can never trigger |
| 2002316__c3/W2 | B2 | 3 | UNFIXED | R2-2006434 | 2/3 | Mandatory SR cancellation on sufficient SL grants combined with optional SL-BSR cancellation causes SR to be cancelled and re-triggered |
| 2002316__c4/W1 | A2 | 3 | UNFIXED | R2-2411086 | 3/3 | The Truncated SL-BSR format limits Buffer Size fields by 'padding bits', but the procedure also uses it for Regular/Periodic SL-BSR, which is limited by the UL grant |
| 2002388__c1/W1 | A2 | 3 | UNFIXED | R2-2006323 | 2/3 | DCP wake-up decision undefined when the active DL BWP changes between the DCP occasion(s) and the Long DRX cycle start |
| 2002413__c1/W1 | A2 | 3 | UNFIXED | R2-2011005 | 3/3 | It is unclear whether 'PRACH occasions' in the BWP-switch condition of 5.15 includes the MSGA-only PRACH occasions of a 2-step-only UL BWP |
| 2002413__c2/W1 | A2 | 3 | UNFIXED | R2-2008650 | 2/3 | After a 2-step to 4-step switch, the text does not say which RA type's 'Random Access Preambles group B is configured' refers to |
| 2002413__c5/W1 | B2 | 3 | UNFIXED | R2-2005853 | 3/3 | MSGB HARQ-ACK is required for a contention-free fallbackRAR, which carries no HARQ feedback resource or timing |
| 2005652__c1/W1 | A2 | 3 | UNFIXED | R2-2008529 | 3/3 | Autonomous transmission is not restricted for a HARQ process shared by CGs on different BWPs, and 'in the BWP' has no defined antecedent |
| 2005797__c1/W1 | A2 | 3 | UNFIXED | R2-2008535 | 3/3 | Unclear when an SCell's triggered BFR is cancelled if a Truncated BFR MAC CE carries only its Ci bit |
| 2005797__c3/W1 | A2 | 3 | UNFIXED | R2-2010762 | 3/3 | BFR MAC CE bitmap size undefined when only SpCell beam failure is reported (no SCell has a detected failure) |
| 2005970__c1/W1 | A2 | 3 | UNFIXED | R2-2010840 | 3/3 | Undefined criterion for an SR / SL-BSR being 'only associated to the PC5-RRC connection' in Sidelink-specific MAC reset |
| 2005970__c5/W2 | A2 | 3 | UNFIXED | R2-2008650 | 3/3 | Per-destination cancellation of SL-CSI SR conflicts with a single SR configuration and sr-ProhibitTimer shared by all PC5-RRC connections |
| 2006446__c1/W1 | A2 | 3 | UNFIXED | R2-2206862 | 3/3 | DCP-case SRS/CSI suppression still conditioned on an undefined MAC-entity-wide Active Time |
| 2008180__c1/W2 | A2 | 3 | UNFIXED | R2-2102513 | 3/3 | Ambiguous CSI rule for dormant BWP: 'not report CSI on the BWP, report CSI except aperiodic CSI for the BWP' |
| 2008496__c1/W1 | A2 | 3 | UNFIXED | R2-2302296 | 3/3 | Undefined per-MAC-entity condition 'CA duplication is deactivated for this DRB in this MAC entity' for lifting allowedServingCells |
| 2008570__c1/W2 | A2 | 3 | UNFIXED | R2-2011045 | 3/3 | MPE-triggered PHR cannot carry the MPE value for an FR2 cell without a real UL transmission |
| 2008630__c1/W1 | A2 | 3 | UNFIXED | R2-2204216 | 2/3 | "Pool of resources allowed for the logical channel" no longer defined after removal of LCP-mapping reference in mode-2 pool selection |
| 2008630__c2/W1 | A2 | 3 | UNFIXED | R2-2010840 | 3/3 | Guard 'HARQ feedback enabled/disabled for the MAC PDU' points to clause 5.22.1.4.2, which does not define it |
| 2008650__c1/W1 | A2 | 3 | UNFIXED | R2-2011045 | 3/3 | CG new transmission that is not performed for a non-LBT reason no longer makes the HARQ process pending |
| 2008651__c1/W1 | A2 | 3 | UNFIXED | R2-2206862 | 3/3 | PHY-feasibility condition added to SR prioritization (5.4.4) but not to the grant prioritization (5.4.1); outcome depends on an unspecified evaluation order |
| 2008685__c1/W1 | A2 | 3 | UNFIXED | R2-2203645 | 3/3 | Per-Serving-Cell Desired Guard Symbol query has an unscoped trigger condition and no antecedent for 'this Serving Cell' |
| 2008685__c1/W2 | B2 | 3 | UNFIXED | R2-2204216 | 2/3 | All triggered Pre-emptive BSRs cancelled, including those triggered after MAC PDU assembly |
| 2010805__c1/W1 | A2 | 3 | UNFIXED | R2-2411089 | 2/3 | MAC never defines the event 'evaluation of the candidate beams has been completed', which now gates BFR reporting |
| 2010840__c1/W1 | A2 | 3 | UNFIXED | R2-2204216 | 3/3 | Early termination of bundle repetitions has no corresponding step in the HARQ entity procedure |
| 2010948__c1/W1 | A2 | 3 | UNFIXED | R2-2109001 | 3/3 | Resource reservation interval NOTE: 0 ms is not excluded and the case with no configured value above the remaining PDB is not covered |
| 2010955__c1/W1 | A2 | 3 | UNFIXED | R2-2106626 | 3/3 | Empty-buffer ignore condition refers to a 'HARQ Process ID' of a selected sidelink grant, which is never defined |
| 2011045__c1/W1 | A2 | 3 | UNFIXED | R2-2208918 | 2/3 | Stopping drx-RetransmissionTimerUL is tied to the 'first transmission (within a bundle)', which is undefined when that transmission fails LBT |
| 2011075__c1/W1 | A2 | 3 | UNFIXED | R2-2314039 | 3/3 | "completely performed" PUSCH transmission is undefined for the autonomous-transmission condition |
| 2106620__c1/W1 | A2 | 3 | UNFIXED | R2-2202360 | 3/3 | 'and/or' between data remaining PDB and SL-CSI latency requirement does not say which constraint applies when both are pending |
| 2108993__c1/W1 | A2 | 3 | PARTIAL | R2-2410126 | 3/3 | Unclear which resource set applies when both random selection and sensing are configured |
| 2203553__c1/W1 | A1 | 3 | UNFIXED | R2-2401875 | 3/3 | Repetitions of a MAC RAR grant bundle are 'HARQ retransmissions' but the HARQ entity classifies every MAC RAR grant as a new transmission |
| 2203618-v1__c1/W1 | A2 | 3 | UNFIXED | R2-2206866 | 3/3 | UE-gNB RTT is not tied to any Serving Cell / TAG |
| 2203673__c2/W1 | A2 | 3 | PARTIAL | R2-2309137 | 3/3 | SL DRX Active time restriction on mode-2 resource selection is missing in all IUC Scheme 1 branches |
| 2203673__c2/W2 | A2 | 3 | UNFIXED | R2-2405998 | 3/3 | 'Destination UE selected for indicating to the physical layer the SL DRX active time above' is not defined |
| 2203673__c3/W1 | A2 | 3 | UNFIXED | R2-2213146 | 3/3 | "The destination that has data to be sent" is undefined when the initial-transmission DRX check runs |
| 2203673__c3/W2 | A2 | 3 | UNFIXED | R2-2213146 | 3/3 | Retransmission DRX check uses the wrong destination and an unclear "one or more retransmissions" condition |
| 2203673__c5/W2 | A2 | 3 | UNFIXED | R2-2404490 | 3/3 | Start point of the sl-LatencyBoundCSI-Report Active Time period is undefined |
| 2203825__c1/W2 | A2 | 3 | UNFIXED | R2-2206379 | 3/3 | Undefined scope of '(re-)configuration by upper layers' that resets MAC-CE-activated state |
| 2204026__c2/W1 | A2 | 3 | UNFIXED | R2-2208947 | 3/3 | TA validity RSRP criterion undefined when the RSRP change threshold is not configured |
| 2204263__c1/W1 | A2 | 3 | UNFIXED | R2-2411087 | 3/3 | No BSR trigger upon SCG activation for UL data buffered while the SCG was deactivated |
| 2206235__c1/W1 | A2 | 3 | UNFIXED | R2-2209265 | 3/3 | No rule for choosing among several discovery Destinations after the highest-priority criterion was deleted |
| 2206248__c1/W2 | A2 | 3 | UNFIXED | R2-2209006 | 3/3 | Upper-layer cancellation branch not exclusive with the transmission/SR branch |
| 2206319__c2/W1 | A2 | 3 | UNFIXED | R2-2208949 | 3/3 | IUC-on-explicit-request resource selection branch overlaps other scheme-1 branches with no precedence rule |
| 2206319__c2/W2 | A2 | 3 | UNFIXED | R2-2208949 | 3/3 | IUC-on-request branch in the HARQ-retransmission step selects only one opportunity and ignores retransmission constraints |
| 2206319__c3/W1 | A2 | 3 | UNFIXED | R2-2405924 | 3/3 | Reselection-check trigger refers to an unidentified 'the destination' and mixes it with 'any selected sidelink grant(s)' |
| 2206698__c1/W1 | A2 | 3 | UNFIXED | R2-2209006 | 3/3 | The simultaneous SR/PUSCH condition uses an 'A or B' disjunction and does not say which PUCCH group each parameter applies to |
| 2206791__c1/W1 | A2 | 3 | UNFIXED | R2-2410455 | 3/3 | The IAB-MT query triggers refer to 'this Serving Cell', but no Serving Cell has been introduced |
| 2206791__c1/W2 | A2 | 3 | UNFIXED | R2-2410455 | 3/3 | Unclear whether more than one IAB-MT query (one per Serving Cell) can be pending |
| 2206791__c2/W2 | A2 | 3 | UNFIXED | R2-2301080 | 3/3 | 4-bit IAB-MT Resource set IDi in Desired IAB-MT PSD range MAC CE has no defined beam identifier type |
| 2206838__c2/W1 | A2 | 3 | UNFIXED | R2-2411091 | 3/3 | One PCMAX,f,c octet shared by two PHs with mixed V values: which PCMAX is reported and when the octet is present is unclear |
| 2206838__c2/W2 | A2 | 3 | UNFIXED | R2-2411089 | 2/3 | Resourcei is defined as an index into a delta-signalled ToAddModList |
| 2206866__c2/W1 | B2 | 3 | UNFIXED | R2-2208918 | 3/3 | NTN RTT extension of HARQ RTT timers depends on optional HARQ fields being configured, not on the cell being NTN |
| 2208868__c1/W1 | A2 | 3 | UNFIXED | R2-2410939 | 3/3 | SL BWP deactivation cancels the triggered SL-IUC Information reporting but leaves sl-IUC-ReportTimer running |
| 2208868__c3/W1 | A2 | 3 | UNFIXED | R2-2313973 | 3/3 | PSFCH-reception capability added to LCH selection but not to Destination selection |
| 2208947__c1/W1 | A2 | 3 | UNFIXED | R2-2302231 | 3/3 | Ambiguous 'already been activated/deactivated' condition for cancelling a triggered Positioning MG Activation/Deactivation Request MAC CE |
| 2209006__c1/W1 | A2 | 3 | UNFIXED | R2-2401840 | 2/3 | SR-vs-grant priority condition names a non-existent RRC parameter 'simultaneousSR-PUSCH-diffPUCCHgroups' |
| 2209093__c1/W1 | A2 | 3 | UNFIXED | R2-2314039 | 3/3 | 'or' list of PRACH-occasion masks gives no rule for combining or prioritising them when several are configured |
| 2209265__c1/W1 | A2 | 3 | UNFIXED | R2-2314017 | 3/3 | NOTE 1 of 5.4.2.2 left with the narrowed term 'NR sidelink communication', so the UL/SL overlap case for prioritized NR sidelink discovery is not covered |
| 2211744__c1/W1 | A2 | 3 | UNFIXED | R2-2508177 | 3/3 | Allowance for CSI/L1-RSRP reports in the FR2 UL gap depends on an undefined 'CSI report activation command' and an unclear 10 ms reference point |
| 2212878__c1/W1 | A2 | 3 | UNFIXED | R2-2314039 | 3/3 | 5.1.1b still uses '(RedCap) indication' and 'feature indication (as specified in 5.1.1c)', but the CR removed those terms from 5.1.1c |
| 2213066__c1/W1 | A2 | 3 | UNFIXED | R2-2401927 | 2/3 | CG-SDT selection condition depends on a 5.8.2 occasion determination that only runs once CG-SDT has already been triggered |
| 2213319__c1/W1 | A2 | 3 | UNFIXED | R2-2405998 | 3/3 | Same trigger condition leads to two different PHY indications (preferred vs non-preferred set) |
| 2213319__c1/W2 | A2 | 3 | UNFIXED | R2-2302235 | 3/3 | Priority in Sidelink transmission information for IUC MAC CEs undefined when RRC priority not configured (outside PHY sensing) |
| 2302095__c1/W1 | A2 | 3 | UNFIXED | R2-2306588 | 3/3 | Informative NOTE adds a UE-capability condition to a mandatory drx-HARQ-RTT-TimerDL start, so the timer behaviour is unclear |
| 2302296__c1/W2 | B1 | 3 | UNFIXED | R2-2314039 | 3/3 | Per-BFD-RS-set reset on SCell deactivation can no longer be reached |
| 2304760__c1/W1 | A2 | 3 | UNFIXED | R2-2404490 | 3/3 | No precedence between sl-defaultTxConfigIndex and the new Rel-17 default CBRs when CBR is unavailable |
| 2304760__c1/W2 | A2 | 3 | UNFIXED | R2-2405998 | 3/3 | Ambiguous scope of 'in case the sl-TxPoolExceptional is not used' |
| 2309137__c1/W1 | A2 | 3 | UNFIXED | R2-2410126 | 3/3 | Number of RC fields tied to an undefined 'upper bound of the L field' in clause 6.2.1 |
| 2313577__c1/W1 | A2 | 3 | UNFIXED | R2-2313973 | 3/3 | Longest sl-DRX-GC-BC-OnDurationTimer selection uses the default sl-DRX-GC-BC-Cycle as a candidate instead of the default on-duration timer |
| 2313768__c2/W1 | A2 | 3 | UNFIXED | R2-2401875 | 3/3 | Cell DRX SR suppression does not say which cell's SR/PUCCH it applies to |
| 2313823__c2/W2 | A2 | 3 | UNFIXED | R2-2401973 | 3/3 | Scope of '(re-)configuration by upper layers' that resets PSI-based SDU discard is undefined, and no indication to PDCP is specified |
| 2313843__c1/W1 | A2 | 3 | UNFIXED | R2-2405924 | 3/3 | RSRP_THRESHOLD UE variable is never cleared, so its 'not set' state is undefined |
| 2313843__c1/W2 | A2 | 3 | UNFIXED | R2-2400335 | 3/3 | MAX_DURATION_TO_NEXT_CG_OCCASION has no reset, so the CG-SDT time-gap check is ambiguous |
| 2313849__c1/W1 | A2 | 3 | UNFIXED | R2-2603468 | 3/3 | timeAlignmentTimer expiry uses an if/else-if chain over different cell sets, so expiry of one TAG cannot be handled for both single-TAG SCells and two-TAG Serving Cells |
| 2313849__c2/W1 | A2 | 3 | UNFIXED | R2-2401875 | 3/3 | Undefined TAG/timer when the HARQ-feedback TCI states are associated with two different TAGs |
| 2314028__c1/W1 | A2 | 3 | UNFIXED | R2-2407628 | 3/3 | Undefined Msg1 repetition number when no RSRP threshold is configured on a repetition-only BWP |
| 2314028__c1/W2 | A2 | 3 | UNFIXED | R2-2508718 | 3/3 | Mixed repetition/non-repetition BWP: thresholds used without 'if configured' and no outcome when thresholds are absent |
| 2314028__c4/W1 | B2 | 3 | UNFIXED | R2-2411092 | 3/3 | PHR with assumed PUSCH MAC CEs have no DPC/DPCBC field, so a triggered ΔPPowerClass report cannot be delivered |
| 2314030__c2/W1 | A2 | 3 | UNFIXED | R2-2405998 | 3/3 | Random-selection LBT-failure exclusion is pool-level in some branches and RB-set-level in others |
| 2314030__c2/W2 | A2 | 3 | UNFIXED | R2-2407737 | 3/3 | Co-ex retransmission selection in SL-CSI/IUC branch selects 'one transmission opportunity' and ignores the selected number of HARQ retransmissions |
| 2314030__c3/W2 | A2 | 3 | UNFIXED | R2-2405998 | 3/3 | Shared-COT Destination selection lacks the multi-carrier LCH conditions that logical channel selection applies |
| 2314031__c1/W1 | A2 | 3 | FIXED | R2-2410176 | 3/3 | An SR whose PUCCH overlaps only an SL-PRS resource is always prioritized by the legacy 'neither UL-SCH nor SL-SCH' condition, which conflicts with SL-PRS prioritization |
| 2314031__c1/W3 | A2 | 3 | UNFIXED | R2-2401875 | 3/3 | The positioning SRS Tx-hopping BWP is 'considered as activated' but the generic activated-BWP actions are not excluded for it |
| 2314031__c2/W1 | A2 | 3 | UNFIXED | R2-2405998 | 3/3 | Dedicated SL-PRS pool: no rule for which entry of sl-CBR-SL-PRS-TxConfigList gives the allowed SL-PRS retransmission numbers |
| 2314031__c2/W2 | A1 | 3 | UNFIXED | R2-2405998 | 2/3 | SL-PRS-CS-RNTI activation/release grant classified both as dynamic grant and as configured grant Type 2 |
| 2314031__c3/W1 | A2 | 3 | UNFIXED | R2-2501427 | 3/3 | SL-over-UL prioritization on the shared pool never checks SL-PRS priority against sl-PrioritizationThres |
| 2314031__c4/W3 | A2 | 3 | UNFIXED | R2-2410176 | 3/3 | No cancellation of SL-PRS Resource Request SRs when RRC switches to resource allocation scheme 2 |
| 2314031__c4/W4 | A2 | 3 | UNFIXED | R2-2411088 | 2/3 | Mandatory SR cancellation on SL-grant accommodation does not match optional ('may') cancellation of the SL-PRS Resource Request |
| 2314031__c5/W1 | A2 | 3 | UNFIXED | R2-2410176 | 3/3 | Shared-pool SL-PRS reception depends on decoded MAC PDU subheader fields without requiring successful TB decoding |
| 2401630__c1/W1 | A2 | 3 | UNFIXED | R2-2504799 | 3/3 | TA validation compares camped-cell RSRP with a stored value taken from a different reference |
| 2401927__c1/W1 | A2 | 3 | UNFIXED | R2-2508718 | 2/3 | Spec does not say whether SDT is applicable to the RA procedure initiated for SDT beam failure recovery, so the RA resource set is unclear |
| 2402041__c1/W1 | A2 | 3 | UNFIXED | R2-2405998 | 3/3 | If discovery/A2X pools are configured and COT sharing information is received but the shared COT is not used, no Destination selection rule applies |
| 2402041__c2/W1 | A2 | 3 | UNFIXED | R2-2411090 | 2/3 | Receiving the new Enhanced Inter-UE Coordination Information MAC CE has no defined procedure |
| 2402041__c2/W2 | A2 | 3 | UNFIXED | R2-2504993 | 2/3 | Numeric priority '1' given to an UL-SCH MAC CE whose priority is otherwise set by the UL LCP order |
| 2402048__c1/W3 | A2 | 3 | UNFIXED | R2-2411092 | 3/3 | Single Entry PHR condition 'twoPHRMode for multiple TRP PUSCH repetition or multipanelSchemeSDM/SFN' does not say which cell must be configured |
| 2405888__c1/W1 | A2 | 3 | UNFIXED | R2-2407593 | 3/3 | SL-PRS request condition in Sidelink HARQ Entity is no longer tied to the sidelink grant |
| 2405892__c1/W1 | A2 | 3 | UNFIXED | R2-2407593 | 3/3 | No rule for choosing broadcast/groupcast/unicast for a MAC PDU carrying only a condition-triggered non-preferred-set IUC Information MAC CE |
| 2405898__c1/W1 | A2 | 3 | UNFIXED | R2-2407590 | 3/3 | μ = 1 retransmission rule: unclear which 'selected transmission resources' set the reference LTE SL subframe |
| 2405900__c1/W1 | A2 | 3 | UNFIXED | R2-2407593 | 3/3 | Destination selection no longer applies the carrier-allowance and CBR-threshold LCH conditions when discovery/A2X pools are configured, but LCH selection still does |
| 2405900__c2/W1 | A2 | 3 | UNFIXED | R2-2410176 | 3/3 | Normative 'any pool' for the IUC Information MAC CE contradicts NOTE 5 / NOTE 2A ('the pool where the IUC resource set is located') |
| 2405900__c2/W2 | A2 | 3 | UNFIXED |  | 3/3 | Mode 1: carrier-restricted SL-CSI MAC CE, but the SR fallback gives the gNB no carrier information |
| 2406073__c1/W2 | A2 | 3 | UNFIXED | R2-2411092 | 3/3 | Single Entry PHR: MAC CE selection uses undefined 'this Serving Cell' and conditions that do not match the two-PH obtain step |
| 2407641__c1/W2 | A2 | 3 | UNFIXED | R2-2508718 | 3/3 | CE-only BWP with multiple Msg1-repetition sets: 'the Msg1 repetition number that configured for this BWP' is ambiguous when no threshold is configured |
| 2407854__c1/W1 | A2 | 3 | UNFIXED | R2-2410176 | 3/3 | SR priority for SL-PRS resource request is defined from the content of a MAC CE that does not exist when the SR is triggered |
| 2407878__c1/W2 | A2 | 3 | UNFIXED | R2-2503718 | 3/3 | IUC Scheme 1 + Co-ex (μ=1) 'additional restriction' does not say how it combines with the IUC selection steps |
| 2410528__c1/W1 | A2 | 3 | UNFIXED | R2-2603138 | 3/3 | MPE for multi-panel cells of the other MAC entity is gated by the other entity's mpe-Reporting-FR2, but the CE field definitions do not say whose configuration applies |
| 2410528__c1/W2 | A2 | 3 | UNFIXED | R2-2603138 | 3/3 | New single-PCMAX branch for other-CG multi-panel cells drops the phr-ModeOtherCG 'real' condition |
| 2410924__c1/W1 | A2 | 3 | UNFIXED |  | 3/3 | LTM-recovery 2-step CBRA still selects preamble group from rach-ConfigDedicated MSGA TBS |
| 2410942__c1/W2 | A2 | 3 | UNFIXED |  | 3/3 | Reception handling covers only the non-enhanced IUC Information MAC CE |
| 2411088__c1/W1 | A2 | 3 | UNFIXED |  | 3/3 | Undefined qualifier 'active configured grant' in the UL-SCH availability condition for SR triggering |
| 2411115__c1/W1 | A2 | 3 | UNFIXED | R2-2503718 | 3/3 | Single-MAC-PDU Co-Ex random-selection branch omits the SL-CSI reporting latency requirement |
| 2411115__c1/W2 | A2 | 3 | UNFIXED | R2-2504806 | 3/3 | Co-Ex random-selection branch is not mutually exclusive with the Dedicated SL-PRS pool branch in the single-PDU case |
| 2411181__c1/W1 | A2 | 3 | UNFIXED | R2-2508952 | 3/3 | Undefined reference point 'since the last transmission of the MAC CE' for cancelling the SL-PRS Resource Request, misaligned with the SR-cancellation rule |
| 2501475__c1/W2 | A2 | 3 | UNFIXED |  | 3/3 | 'Single value' branch no longer tied to the destination, so it overlaps the 'multiple' branch |
| 2504501__c1/W2 | A1 | 3 | UNFIXED | R2-2508718 | 3/3 | NOTE 1a (generate both TBs) contradicts the normative uplink-skipping rule 'not generate a MAC PDU' |
| 2504501__c1/W3 | A2 | 3 | UNFIXED | R2-2508718 | 3/3 | No rule for mapping a grant to one of the two HARQ processes that share a HARQ process identifier |
| 2506229__c1/W2 | A2 | 3 | PARTIAL | R2-2603468 | 3/3 | TA application at CLTM trigger is not ordered with the later MAC reset and SSB selection |
| 2506229__c3/W1 | A2 | 3 | UNFIXED |  | 3/3 | Event LTM4 threshold 'Thresh' is used in the inequalities but never defined; an unused 'Off' (ltm4-Offset) is defined instead |
| 2506539__c1/W1 | A2 | 3 | UNFIXED | R2-2603160 | 3/3 | PHR pathloss-change trigger: unclear which pathloss offset applies to the past pathloss when the offset changed between PHRs |
| 2506539__c1/W2 | A2 | 3 | UNFIXED | R2-2603160 | 3/3 | PHR trigger: 'the TCI state associated with the pathloss reference' is undefined when several TCI states share one pathloss RS |
| 2506562__c1/W1 | A2 | 3 | UNFIXED | R2-2508177 | 2/3 | New 'CSI logging' behaviour is undefined and its configuration condition ('if configured') has no reference |
| 2506606__c2/W2 | A2 | 3 | UNFIXED | R2-2508718 | 3/3 | Mixed repetition/no-repetition branch: 2nd-RO checks for 'sets associated with Msg1 repetition number N' are not limited to the selected RO type |
| 2506606__c4/W2 | A2 | 3 | UNFIXED | R2-2508718 | 3/3 | Unclear whether the RO type may switch more than once in one RA procedure (preambleTransMaxRO-Type re-initialised) |
| 2506606__c4/W3 | A2 | 3 | UNFIXED | R2-2508718 | 2/3 | No rule for when the RO type switch and the Msg1 repetition escalation trigger on the same failure |
| 2506606__c5/W1 | A2 | 3 | UNFIXED | R2-2603160 | 3/3 | SP CLI MAC CE has no field to say whether the set ID refers to an SRS-RSRP set or a CLI-RSSI set |
| 2506613__c1/W2 | A2 | 3 | UNFIXED | R2-2603231 | 3/3 | lpwus-PDCCH-MonitoringTimer used as per-DRX-group parameter but missing from the per-group / common parameter lists |
| 2506619__c2/W1 | A2 | 3 | UNFIXED | R2-2509165 | 3/3 | Multiple Entry DSR: receiver cannot tell which reporting threshold an extension entry belongs to |
| 2506619__c2/W3 | A2 | 3 | UNFIXED | R2-2509336 | 2/3 | List of pending bit rate queries is never cleared |
| 2506619__c2/W4 | A2 | 3 | UNFIXED | R2-2508176 | 2/3 | Updated preferred bit rate while a query is pending is not handled |
| 2506619__c2/W5 | A2 | 3 | UNFIXED | R2-2601243 | 3/3 | Bit Rate table has no encoding for rates above 40000 kbit/s |
| 2508035__c1/W1 | A2 | 3 | UNFIXED |  | 3/3 | Unclear when the PDCP entity 'does not have any priority adjustable PDCP SDUs left', so the switch back from additionalPriority is undefined |
| 2508718__c1/W1 | A2 | 3 | UNFIXED | R2-2603160 | 3/3 | The same CR names the RRC container of the LTM SR configuration in two different ways |
| 2509336__c2/W1 | A2 | 3 | UNFIXED | R2-2603160 | 2/3 | The serving-cell RS for eventLTM2 ('the RS configured in the indicated TCI State') is not uniquely identified and its type can differ from the candidate RS type |
| 2509336__c4/W1 | A2 | 3 | UNFIXED | R2-2601343 | 3/3 | No way to indicate which SP CSI-IM resource set for a candidate cell is deactivated |
| 2509456__c1/W1 | A2 | 3 | UNFIXED |  | 3/3 | Mode-B UEIRI suppression ignores CG Type 1 suspended on dormant BWP |
| 2509456__c1/W3 | A2 | 3 | UNFIXED | R2-2603468 | 3/3 | CG Type 1 clearing condition unclear when other CSI-ReportConfigs lost their PUCCH too |
| 2604218__c1/W1 | A2 | 3 | UNFIXED |  | 3/3 | 5.2 two-TAG CLTM TA rule refers to a 'selected SSB or selected CSI-RS' that is no longer selected when the CLTM procedure is triggered |

## UNCERTAIN (35): check by hand

1809200__c4/W1, 1809243__c1/W2, 2010948__c1/W2, 1818809__c1/W1, 2002405__c1/W1, 2008630__c3/W1, 2105042__c1/W2, 2203825__c1/W1, 2204220__c2/W1, 2206791__c2/W1, 2206791__c2/W3, 2410226__c1/W1, 2509456__c1/W2, 24501-256489-A2-01, 24501-255685-A2-01, 24501-255260-A1-01, 24501-246501-A1-01, 24501-244619-B2-01, 24501-240924-A2-01, 24501-238701-B1-01, 24501-237921-A2-01, 24501-237799-A2-01, 24501-237779-A2-01, 24501-236239-A1-01, 33501-201363-SC-008, 33501-214446-SC-127, 33501-220495-SC-003, 33501-221267-SC-008, 33501-233444-SC-016, 33501-233444-SC-033, 33501-233444-SC-055, 33501-234355-SC-055, 33501-240907-SC-006, 33501-242628-SC-001, 33501-243433-SC-004

## Checker finds introduced by a CR (P1 / P2 / P3, deterministic)

| spec | checker | fix_status | n |
|---|---|---|---|
| 38.321 | P1 | UNFIXED | 5 |
| 38.321 | P2 | FIXED | 2 |
| 38.321 | P2 | UNFIXED | 1 |
| 38.321 | P3 | UNFIXED | 2 |

## Checker finds: check by hand

LLM verdicts are for the suspects of the same CR (none = the find is not in the suspect list).

| checker | CR | fix | finding | LLM verdicts, same CR |
|---|---|---|---|---|
| P1 | 38.321 2002413 | UNFIXED | "Timing Advance Command": 6 bits in 6.1.3.4, 12 bits in 6.1.3.4a | REAL 6, FALSE_POSITIVE 2 |
| P1 | 38.321 2005797 | UNFIXED | "Resource IDi": 7 bits in 6.1.3.17, 8 bits in 6.1.3.26, 8 bits in 6.1.3.29 | REAL 5 |
| P3 | 38.321 2204220 | UNFIXED | 5.4.4 cancels on {Long BSR, Short BSR} but 5.4.5 on {Extended Long BSR, Extended Short BSR, Long BSR, Short BSR} (missing in 5.4.4: Extended Long BSR, Extended Short BSR) | REAL 2, UNCERTAIN 1 |
| P3 | 38.321 2204250 | UNFIXED | 5.4.4 cancels on {Long BSR, Short BSR} but 5.4.5 on {Extended Long BSR, Extended Short BSR, Long BSR, Short BSR} (missing in 5.4.4: Extended Long BSR, Extended Short BSR) | REAL 2 |
| P1 | 38.321 2206791 | UNFIXED | "IAB-MT Resource set IDi": 4 bits in 6.1.3.64, 8 bits in 6.1.3.62, 8 bits in 6.1.3.63 | REAL 3, UNCERTAIN 2 |
| P2 | 38.321 2206862 | FIXED | 5.4.5: "1> else:" only excludes "1> if BSR is triggered for a logical channel for which logic...", not the near-identical "1> if the BSR is triggered for a logical channel for which l..." (similarity 0.93), which can also fire | REAL 1 |
| P1 | 38.321 2208966 | UNFIXED | "Cell info IDij": 14 bits in 6.1.3.62, 15 bits in 6.1.3.61 | REAL 2 |
| P1 | 38.321 2314030 | UNFIXED | 6.2.4: text says 21-36, table says 23-38 | REAL 9 |
| P2 | 38.321 2506229 | FIXED | 5.36.3: "3> else if the UE is configured with UE-based Timing Advance measurement as specified in T..." only excludes "3> if cg-LTM-Configuration is configured for the CLTM target...", not the near-identical "3> if cg-LTM-Configuration is configured for the CLTM target..." (similarity 0.97), which can also fire | REAL 4, FALSE_POSITIVE 1 |
| P2 | 38.321 2506229 | UNFIXED | 5.2: "2> else if the UE has successfully measured the Timing Advance as in clause 5.18.35:" only excludes "2> if the CLTM candidate cell is configured with two TAGs an...", not the near-identical "2> if the CLTM candidate cell is not configured with two TAG..." (similarity 0.70), which can also fire | REAL 4, FALSE_POSITIVE 1 |
