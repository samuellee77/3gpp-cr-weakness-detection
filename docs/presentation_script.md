# Presentation script: 3GPP CR Weakness Detection

About 15 minutes. Sam presents slides 1–9, Eddy slides 10–17. The same text is in each slide’s speaker notes.

## 1. Weakness Detection in 3GPP Change Requests [Sam · about 30 s]

Hi everyone, I’m Sam, and this is Eddy. Our project is weakness detection in 3GPP change requests.

3GPP writes the standards behind 5G, and every change to those standards goes in as a change request, a CR. We built a pipeline that finds the problems a CR leaves behind in three specs, MAC, NAS and security, and checks whether anyone ever fixed them.

## 2. A change request can break the specification it edits [Sam · about 60 s]

Here’s why this matters. A CR edits a few clauses, but the rest of the spec, and the other specs that cite it, stay as they were. When the edit and the untouched text disagree, two vendors can implement the same sentence differently, or a step can’t be carried out at all.

The example on the right is from TS 38.321. CR1171 added two new buffer status report types, Extended Long and Extended Short. It updated the rule that cancels a BSR, but not the twin rule that cancels the scheduling request the BSR triggered. So after an Extended BSR is sent, the scheduling request stays pending, and the UE keeps asking for uplink grants it can’t use. It’s still in the latest version, 19.3.

So our task, for every candidate CR, is the four questions at the bottom: did it introduce a weakness, what kind, how severe, and was it fixed later?

## 3. Three specifications, 470 suspected weaknesses [Sam · about 40 s]

We worked on three specs: 38.321, the MAC layer, with 318 suspected weaknesses; 24.501, the NAS protocol, with 123; and 33.501, security, with 29. The suspects come from the course data.

On top of that list, our own rule-based checkers ran on every CR and added 10 more finds. Every version of each spec is parsed into clauses, and we fetched the specs the CRs cite, like 38.331 and 29.561, from the 3GPP archive at the matching version.

## 4. Why this is hard, and what we did about it [Sam · about 70 s]

Three things made this harder than it looks.

First, the text that conflicts with an edit is usually not next to it. It’s in another clause, or another spec. So retrieval has to follow identifiers, citations and the clause tree, and read the cited specs at the version that existed when the CR was made.

Second, one spec version bundles dozens of CRs, so a diff can’t tell you which CR did what. We tie each finding to the CR’s own tracked changes.

Third, deciding whether text is ambiguous takes expert reading. An LLM can do it, but it’s noisy: 17% of verdicts changed between two runs. So we run it three times, take the majority, and use the agreement as a confidence signal.

Two more: mechanical slips, like a wrong field length, hide inside huge feature CRs, so we added rule checkers that run on every CR. And later versions keep editing the text around a weakness, so “was it fixed?” needs its own tracker and a manual check.

## 5. Five stages from a CR to a checked verdict [Sam · about 60 s]

Put together, that’s a five-stage pipeline. Follow the arrows from the left.

Retrieval collects the passages each edit depends on, merging four ranked channels, including clauses of the specs the CR cites.

Underneath, the checkers run on every CR, not just the suspects: P1 compares field lengths and value ranges, P2 checks if/else branch conditions, P3 compares cancel and timer lists. Their flags go into the LLM step, and their finds go straight to fix tracking.

Then Claude Haiku judges each suspect with the retrieved text and the checker flags, three times, with a majority vote.

The fix tracker follows each clause into later versions.

And finally we validate by hand, following the TA’s four steps: understand the claim, check the evidence, try to disprove it, record the conclusion.

We tested retrieval on the known weaknesses: for five of them it puts the conflicting passage in the top 20. One 38.331 case is still a miss.

## 6. One decision tree for every finding [Sam · about 45 s]

Every finding goes through the same decision tree. Read the top row left to right: the first “yes” wins.

Do two statements contradict? That’s A1, like CR1695, where the LCID text says 21 to 36 and the table says 23 to 38. If not: is a case missing, or are there two readings? A2. Is there a step that can’t run? B1. Does a step run but break another rule? B2, like CR1171. No to all four means a false positive.

Then two more questions for every real weakness: did this CR actually introduce it, and was it fixed later?

The impact tier is separate: 1 means a security guarantee fails, 2 a service fails, 3 is efficiency.

## 7. What went wrong, and how we handled it [Sam · about 70 s]

Some things went wrong along the way.

The specs we needed to judge cross-references weren’t in the provided data, so we wrote a fetcher for the 3GPP archive.

The provided parser silently dropped text. In 38.331 it lost all of clause 6, the message and field definitions; after our fix that spec went from 1.4 to 3.8 million characters. In 33.501 it dropped every annex, so we re-parsed the latest version ourselves.

Our first branch-condition rule flagged 36 places, and only 3 were real. The narrower rule, an else after two complementary ifs, finds exactly those 3.

Our automatic fix tracker was too optimistic. On the 57 cases where it disagreed with the reference data, the reference was right 48 times, so we checked all of them by hand.

And our team went from three people to two mid-project, so we re-split the work by spec.

## 8. Most weaknesses are real, and most were never fixed [Sam · about 45 s]

Here are the headline results. After our manual checks we have 395 unique real weaknesses. “Unique” means we count a weakness once, even when two detectors, or the same CR in two releases, produced it.

Six of them are tier 1: a security guarantee can fail.

377, or 95%, are still in the latest version of the spec.

And when we checked the LLM’s “real” verdicts by hand, 47 of 50 held.

## 9. Real weaknesses by impact tier [Sam · about 40 s]

By spec: 38.321 has the most, 262, all tier 2 or 3. These are mostly ambiguities that lead to service failures or wasted resources. 24.501 has 109, two of them tier 1. 33.501 is the smallest, 24, but it has four tier-1 weaknesses.

Across everything, the dominant category is A2, an ambiguity or a missing case: 303 of 395.

Eddy will now take you through fix tracking and how far the results can be trusted.

## 10. Almost none were fixed by a later CR [Eddy · about 50 s]

Thanks, Sam. The last question is whether a later CR fixed the weakness. Almost never: across the three specs only 5 are fully fixed and 12 partly fixed. The one grey row in 33.501 is unclear: it cites a clause of TS 23.501 that changed later, which may only partly settle it.

A negative result here: our automatic fix step was too optimistic. A nearby sentence changing, a “repair” that already existed before the CR, or the same CR copied into the next release all looked like fixes to it. On 54 rows it claimed a fix the reference data didn’t list, and the reference was right in 46 of them. Those rows now use our manual status.

(If asked: 23 were a nearby sentence changing, 7 a repair that already existed, 3 a copied CR, 3 a table re-rendered.)

## 11. How far can the LLM verdicts be trusted? [Eddy · about 70 s]

How far can the LLM verdicts be trusted? We drew seeded random samples and checked each row with the TA’s four steps.

When all three runs agree, the “real” verdict held 90% of the time in 38.321 and 100% in 24.501. When only two of three agree, 38.321 drops to 67%. In 33.501 we checked every real verdict, and all 18 held. So agreement between runs is a cheap, useful confidence signal.

For the “uncertain” rows: 20 of 34 turned out real, 11 were false positives, and 3 need specs we don’t have.

Of the 8 checked 38.321 suspects that turned out false, 5 were settled by a rule in 38.331 that the model didn’t weigh, for example a configuration constraint or a field’s unit.

And when Sam re-checked six of my rows independently, we agreed on all six.

## 12. The checkers catch what the LLM was never asked about [Eddy · about 55 s]

The LLM found 391 of the 395 weaknesses, but the checkers matter more than that number suggests.

Four real weaknesses were found only by a checker, including both course examples, CR1171 and CR1695. Why did the LLM miss them? Those are huge feature CRs, and their suspects were about the new procedures, so the model never looked at the BSR rule or the LCID table. A narrow rule that runs on every CR doesn’t depend on the suspect list.

The checkers aren’t perfect either: 6 of their 10 finds are real. Two P1 finds compared the same field name in two different MAC CEs, and one P3 find was tied to the wrong CR.

## 13. Media information encrypted with no defined nonce [Eddy · about 70 s]

Now the most severe findings. The first is in 33.501, from CR S3-251127.

For XR media, the application server sends media-related information, MRI, to the UPF. In the UDP-option mode, the MRI is encrypted with the same keys as the QUIC tunnel, but the spec defines no nonce. It just says further details are implementation specific.

We fetched TS 29.561 to try to disprove it: the option has only a kind, a length and the MRI. No nonce field.

The natural implementation reuses the nonce of the QUIC packet it travels with. Same key, same nonce, two plaintexts: with AES-GCM that leaks the XOR of the plaintexts and the authentication key, so an on-path attacker between the proxy and the UPF can read and forge MRI.

The forwarded mode right next to it does this properly, with its own key and nonce. This one is still in the latest version.

## 14. A time-validity slice can bypass a failed slice authorization [Eddy · about 60 s]

The second is in 24.501, CR C1-256489.

Some network slices are only valid in time windows. When a window reopens, this CR has the AMF put the slice back into the UE’s allowed NSSAI, with only one condition: the UE is subscribed to it. Nothing excludes a slice whose network slice-specific authentication failed or was revoked.

And when the UE receives the slice as allowed, it deletes it from its list of slices rejected for that authentication failure. So a revoked slice comes back when its window reopens, without re-authentication.

It runs as written but breaks the authorization rule, so it’s a B2. It’s still in 19.8, the latest full text we have.

## 15. Four more tier-1 weaknesses [Eddy · about 30 s]

Four more tier-1 weaknesses are listed here. The SEPP one stands out: the CR removed a check that policy-required fields actually arrived encrypted, so a misconfigured or compromised sender can send them in clear.

We were also careful the other way: we lowered the tier of ten security suspects after checking preconditions, for example where the IPsec key still authenticates the N3IWF even though a certificate check is underspecified.

(If asked: C1-234077 is tier 1 with medium confidence; S3-243433 is in an annex, and our own parse of 20.3.0 shows it is still there.)

## 16. Limitations and future work [Eddy · about 55 s]

What we can’t claim yet. Some text was missing: the provided 33.501 snapshots have no annexes, most 33.501 versions exist only as .doc, and 24.501 version 20 is partial. 38.321 and 24.501 were checked on samples, not every row. And our checkers are narrow: P2 missed an if-if-else bug in 38.321 clause 5.2 because its two conditions aren’t complements.

With more time, we would check every real row, close the three open cases with 38.212 and 38.473, fix the two checker rules, rerun the LLM with the full 38.331 and annex text, and report the tier-1 findings to the spec editors.

## 17. What we learned [Eddy · about 45 s]

Four lessons to close.

One: change requests do leave real weaknesses behind, and they stay. 95% are still there.

Two: an LLM with good retrieval finds most of them, and you can trust it when its runs agree. Split verdicts need a human.

Three: simple rules run on every CR catch what a suspect list never asks about.

Four: to disprove a finding you need the other specs. Most 38.321 suspects that turned out false were settled by 38.331, and our worst security case needed 29.561.

Thank you. We’re happy to take questions.
