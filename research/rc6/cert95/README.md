# CERT95 — context-bound direct English request review

This is an additive, non-authorizing profile. CERT94's unrestricted transport
and all 22 RC5 public API objects remain intact. No new coverage is claimed
for Pāṇinian source suites or the existing 172-entry Alankar registry.

## Supported contract

The host constructs a descriptor using `context_descriptor(documents, people,
session=..., snapshot=...)`. Its exact digest binds the typed inventories,
session and snapshot; a packet may not introduce records or arbitrary background
facts as verified host context. The caller must independently supply the
requester-scoped inventory. The descriptor does not authenticate a caller,
establish authority, or prove the host's facts true.

Direct named requests have explicit actor, verb, object, optional version or
weekday qualifier, compatible recipient (email/to, share/with), explicit
absolute timestamp, and optional local approval condition. Sequential
sentences may use explicit "Then" and inherit the immediate object; "Separately"
specifies no dependency and cannot silently inherit the object. Steps retain
exact source and role spans and connector boundaries. Share never defaults
to a particular access level; "send", ambiguous conjunction, relative
deadlines, unbound pronouns, unexpected punctuation, conflicting or additional
uncompiled context, and unsupported speech acts abstain. A date/day qualifier
is scoped to the host inventory; no current/latest version is presumed.

A unique review is serialized as SCL-CW1, which is a **review-only** bounded
semantic representation, not a classical Sanskrit rendering or executable
instruction. Verify by replay against the exact original packet and host
context. Questions retain the actual alternatives; no model answer selects
one. In unified intake, inherited full SCL takes precedence and competing interpretations
block promotion; only a replay-verified contextual wire suppresses ordinary
fallback. All other cases retain the inherited callback arguments without
modification. The new profile does not silently convert arbitrary free-text
context into structured facts.

## Predeclared evaluation

The 30-case fixture was saved before the implementation, SHA-256:
b7f7ab5da73e5c9c1da2100212a7ccb42963673d657caf5328021ab54866fb6e

Developer-authored fictional direct requests and controls, deliberately
stratified into supported, ambiguous and unsupported cases. The expected
classification and role tuple are consumed only by the test comparator, never
by the gateway. These are not independent human prompts or a representative
population; the same developer designed the profile and fixture.

| Outcome | RC5 | CERT95 |
|---|---:|---:|
| Whole-source review | 0/30 | 12/30 |
| Targeted context clarification (still falling back) | not measured | 6/30 |
| Ordinary fallback | 30/30 | 18/30 |
| Wrongly promoted among 18 ambiguous/unsupported controls | 0 | 0 |
| Exact callback inputs for CERT95 fallback | — | 18/18 |

All 12 positive controls match predeclared action/actor/object/recipient and
dependency tuples; source spans reconstruct every full source. Additional
tests cover approvals, absolute time, ambiguity propagation, edited wires,
mismatched inventory, competing profiles, and fallback. No execution,
authorization, live model inference, or independent human judgment occurred.

Original forty fictional workplace scenarios remain unchanged across both
original settings. The earlier 80-pair report is byte-identical; the new
profile cannot accept their free-text context as verified facts. This is
not a claim of increased conversion on the original benchmark.

## Release readiness

The existing CERT49 strict release policy is untouched. 183 Vedic strict
nonmatches, the raw grammar gaps, and other external review gates remain.
No change to the public release. Independent, held-out user evaluation with
the same trusted context in both arms is still required to estimate
semantic ambiguity reduction or general-purpose conversion.
