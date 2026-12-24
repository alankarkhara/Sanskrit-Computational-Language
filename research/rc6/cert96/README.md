# CERT96 — explicit workflow scope and pinned calendar context

SCL-CW2 extends SCL-CW1 via an opt-in descriptor; the original API and
wire profile remain available. A separately supplied UTC observation clock,
IANA timezone and pinned tzdata 2026.6 are required. Local "today" and
"tomorrow" with an explicit HH:MM are resolved without guessing the date,
timezone, or meaning of "lunch." Ambiguous/nonexistent local times yield
clarification. Before/at distinctions are retained. Absolute timestamps are
not silently reinterpreted as local times.

The narrow grammar preserves explicit negative requests, local conjunctive
approval guards, an explicitly whole-workflow approval gate, scoped reference
to a prior numbered step, and sequential/separate links across paragraphs.
Potential same-action prohibition conflicts and conflicting ordered absolute
times are held for clarification. No unsupported speech act, unbound
antecedent, or uncompiled context is promoted. Every represented step is
inert review data; no approval, authority or execution is inferred.

## Frozen controls

Fixture SHA-256 before implementation:
29ed533cac9143a6eb856a444f68db7c402153a1a28842e394bc657574190b20

34 developer-designed controls, not independent field data. The comparator
checks predeclared force/dependency expectations; further unit tests check
identity, explicit guard scope, UTC resolutions, DST ambiguity, conflicts,
source reconstruction, context tampering, and exact callback fallback.

- RC5 full-source review: 0/34; CW1 standalone bounded compilation: 0/34
  (CW1 supplied its own corresponding inventory descriptor; not identical
  clock context).
- CW2 verified bounded review: 16/34.
- Clarification with unchanged fallback: 6/34.
- Unsupported with unchanged fallback: 12/34.
- All 18 fallback callback inputs identical to RC5 on the CW2 packet.
- All 80 paired outcomes on the original 40 fictional workplace requests
  remain byte-identical to CERT94. No independent human or model outcomes.

These tests do not establish a general English parsing accuracy or independent
ambiguity-reduction effect. They do not add Pāṇinian source claims, expand
certification scores, or change the 172 registered Alankar entries.
