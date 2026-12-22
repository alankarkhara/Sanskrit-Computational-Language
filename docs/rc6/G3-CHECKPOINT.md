# SCL RC6-G3 — generated morphology and lexical kāraka dependency lattice
Private research checkpoint, 2026-12-21 (Vancouver). Release gate remains HOLD.

## Reproduce
1. Starting from the pinned RC5 checkout, follow the nested C1–C5 and G1/G2
   instructions in G2-base/README.md. Never apply an overlay twice.
2. Copy this checkpoint's overlay: `cp -a "$PACKAGE/overlay/." .`.
3. Install the same pinned G2 backend and data. From the integrated checkout:
   ```
   PYTHONTZPATH='' python -m unittest discover -s rc5 -p 'test_*.py'
   PYTHONTZPATH='' python -m unittest discover -s rc6 -p 'test_*.py'
   PYTHONPATH=. python "$PACKAGE/evidence/replay.py"
   printf '%s' '{"source":"rāmaḥ sītāyai pustakam dadāti"}' | python -m rc6.g3_cli
   ```
   To specify IAST (default), Devanagari, or SLP1 pass "encoding".
   For a connected IAST input, supply an explicit C4 finite vocabulary.
   Runtime derivations use the actual optional vidyut==0.4.0 engine.
   The empty PYTHONTZPATH setting is required by the inherited pinned
   time-zone fixtures. An initial run using host zone data failed three
   inherited RC5 time-zone tests; its log is retained, not suppressed.

## Implementation
G3 builds a finite, configurable inverse index by deriving every admitted
nominal and verbal feature cell, not by memorizing test sentences. Profiles
include 20 nominal feature entries and 10 lexical frames, 7 nominal cases,
three numbers, classical 10 lakāras, three persons, active and selected
passive, and predicative ktavatu. 2,130 requests, 2,985 returned derivational
variants. Each word-lattice reading includes the original G2 derivation
request and all matching derivation trace IDs (replayable).
Every lexical reading is enumerated, not ranked by token order or a model.
Candidate assignments enforce case licensing by the C2 kernel, person and
number agreement, role uniqueness, frame argument requirements and bounded
lexical sort restrictions. The search also enumerates adjective agreement
and alternative genitive attachment. Explicit first/second-person ellipsis,
passive unspecified actor, pronouns, optative/imperative modality,
interrogative kim, and send-mode uncertainty are exposed as unresolved.
Read, go, eat, drink, cause-to-understand, write, give, send, exist and know
are provisional application senses. Exist and know are modeled as states.
C4 segmentation optionally feeds G3 and multiple segmentations are never
ranked by successful parsing. Devanagari and SLP1 transliteration supported.

G3 is a separate review schema: structural_single does not mean grounded,
true, authorized, executable, or unambiguous Sanskrit in general.
The locally declared frames and sorts can be extended by constructing
Grammar(nouns=...,verbs=...), changing the profile digest. Those declarations
are hypotheses and require expert review, not learned or inferred from
sūtras. They deliberately exclude many legitimate Sanskrit readings.
C1–G2 files and native C5 parser are unchanged. Do not silently substitute
G3 for C5 or compare their statuses as identical endpoints.

## Results
- 40 prior Sanskrit diagnostic inputs, 31 returned structural candidates:
  24 single with no listed blocker, 5 single with unresolved context or
  force, 2 with multiple candidates; 9 no candidates. All four malformed
  negative controls rejected. These cases were used to design the profiles;
  they are not held-out corpus accuracy and not the workplace-40 benchmark.
- 7 C5 grounded represented cases are retained as G3 structural readings.
  G3 does not reproduce or verify grounded identities. It does not prove a
  7-to-24 improvement on the same task.
- 257 distinct external canonical sūtra IDs observed while building G3,
  4 additional compared with G2 sweeps (3.1.26, 4.1.6, 6.4.14, 7.1.70).
  Cumulative external 917; union with native bounded direct IDs 928.
  Native direct 34 and native source-linked 129 unchanged; no new full-sūtra
  certification. 3,983 textual sūtras previously indexed.
- 18 new G3 tests (including all six permutations of a simple clause,
  type/number constraints, new lexicon entries, ambiguous frames, explicit
  trace replay, and negative cases).

## Limits and next gate
The finite lexical scope, one predicative head, separate words or bounded C4
sandhi, restricted case/adjunct/frame model and agreement do not constitute
complete Sanskrit grammar. Third-person ellipsis, vocatives, unrestricted
derivation lookup, arbitrary compounds and sandhi, coordination/group
distribution, temporal/conditional subordination, discourse anaphora,
nominal sentence syntax, unrestricted lexical semantics, identity grounding,
and sentence/paragraph/workflow semantics remain incomplete. No global
proof of grammar completeness, absence of ambiguity, field accuracy, or
full Pāṇinian coverage is claimed. Dependency review and third-party license
audit in G2 remain pending. No publication or GitHub modification.

Next: G4 grounded semantic graph adapter with identity/antecedent evidence,
then natural multi-clause composition, including explicit scope and operator
boundaries, before a fresh held-out workplace and Sanskrit corpus test.

Verified regression run under the required pinned fixture environment:
419 RC5 tests and 150 RC6 tests passed, 569 total (18 new).
