# SCL RC6 CERT28 — 80% combined bounded evidence
Creator: Alankar Sukhdev Singh Khara. Sanskrit Plus private research checkpoint; no release announcement.

## Evidence accounting
Selected edition: 3,983 IDs. CERT27 union 2,991; CERT28 adds 196 distinct previously unwitnessed IDs (197 paired diagnostic fixtures, including two for 7.4.65); union 3,187 (80.015064%), 796 remaining. No fresh native Rust coverage claimed: CERT25 baseline 2,669 positive and one negative native IDs (2,670 total, 1,313 native gaps). Chapter 7 now 438/438 combined, not 438/438 independent certification. Scope and positive/negative traces in new-typed-scope.csv and witnesses.json; ledger is deduplicated on IDs.

## Implementations
* panini_meta28: bounded pratyahara, accent, phonology, designations, substitution memory and retention.
* panini_nominal28: compound gender, anaphoric alternatives, lineage, special morphology, relation scopes through the existing relational engine, genitive exclusions.
* panini_clause28: nonfinite affix licenses, linked predicates, role designations, alternative/unknown branches.
* panini_predicate28, panini_lexical28: temporal and krt morphology licenses, lexical exceptions and limited accent and imperative inheritance.
* panini_vedic28: four outstanding Chapter 7 IDs, restricted intermediate or attested-form operations, not a general-purpose Vedic engine.
* g3_clause and native_clause_deriver: opt-in temporal and simple infinitive realization with explicit premises on both G2 and native adapter; ordinary-past/future alternatives and contextual compound requests remain unresolved. No automatic semantic premise detection; no authorization or execution from morphology.
* test_cert28: independently stated developer-authored expected outcomes and changed-premise controls, no independent adjudication. Some evidence covers exclusions rather than positive surface generation. Bounded lexical examples do not certify the entire normative rule. Pending possibilities and nonexhaustiveness are intentional.

## Sources, licensing and limits
The selected rule corpus and code attribution remain inherited from CERT27/CERT25; no external commentary corpus was copied. Individual scope entries link Sanskrit Documents (including Kāśikā and other traditional commentary) and the Granthālayaḥ chapter commentary; wording is paraphrased or represented as formal conditions, not a reproduction of modern translations. Consult edition variants and anuvrtti/precedence independently. The lexical spellings and explicit condition encodings are developer interpretations and remain subject to philological review. Lexical classes, prior operations and semantic premises are supplied by caller, not automatically inferred. The licensed branch set is nonexhaustive, especially for bahulam, Vedic and optional rules. No claim that a single example is sufficient for normative certification, or that complete Pāṇinian evidence removes all language ambiguity. No change to corpus licenses; comprehensive release licensing audit remains open.

## Verification
Fresh Python RC5 419 passed; RC6 204 passed, 13 skipped (native binary not configured), inherited 1,366 passed. Separately the archived CERT23 native runner passed 13 adapter/bridge tests. Latest CERT25 Rust source retained but no fresh build available in this environment. Native bridge totals, forced Kāśikā failures and three unresolved Vedic corpus groups not remeasured. 40 workplace and 1,000-point independent validation remain outstanding.

## Reproduction
Restore cumulative archive using python restore.py. In restored Python project set PYTHONPATH=. and PYTHONTZPATH='' and run:
```
python -m unittest discover -s rc5 -p 'test*.py'
CERT28_WITNESSES=/absolute/path/to/evidence/witnesses.json python -m unittest discover -s rc6 -p 'test*.py'
python -m unittest discover -s tests -p 'test*.py'
```
With native runner configured through SCL_NATIVE_BINARY, run rc6.test_native_backend, rc6.test_cert26.Cert26NativeClause, rc6.test_cert28.Clause28.test_native_morphology_bridge. Build ledger using build_ledger.py with prior CERT27 CSV and selected sutrapatha.tsv path. Rust build is required for latest native evidence.

## Next gate
Chapter 1 seven gaps, Chapter 2 three, Chapter 3 71, Chapter 4 295, Chapter 6 231, Chapter 8 189. 398 more IDs to 90%; 796 to 100% initial evidence. Strict normative specifications, exception and interaction/precedence coverage, independent review, complete native morphology and full automated clause/sentence/discourse/workflow integration still required. Release gate HOLD.
