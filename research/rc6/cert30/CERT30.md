# SCL RC6 CERT30 — 99.65% combined bounded evidence
Creator: Alankar Sukhdev Singh Khara. Research checkpoint, RC5 public release unchanged; RC6 release gate HOLD.

## Results
CERT29: 3,603/3,983. CERT30: 3,969/3,983 (99.64850615114236%), +366 distinct IDs, 14 remain. 392 paired diagnostic records. Native evidence unchanged: 2,669 positive + 1 negative, total 2,670; 1,313 native gaps. This is NOT strict normative certification, complete Sanskrit analysis, or automatic full derivation.

## Changes
- panini_morph30: typed Chapter 6 compound/stem, reduplication, sound and accent operations; intermediate outputs, explicit caller contexts, lexical and precedence guards.
- panini_affix30: bounded krt/taddhita/feminine affix licenses, transformations, scope and exclusion decisions, with optional alternatives.
- panini_residual30: bounded role, designation, case, ordering-view, sandhi, accent and recitation operations.
- Grammar.license_typed_extended_grammar offers explicit access; no claim of automatic extraction or validated semantic sense, no execution authority.
- Evidence register includes the specific premises, outputs, source links and implementation/test locations. The evidence is mostly developer specification-derived, not independently adjudicated. Scope and retention/exclusion evidence are not final-surface derivation. Missing context suppresses a trace and does not establish grammatical impossibility. Some lexical output examples and supplied class/scope flags are bounded and require independent checking. Full source licensing audit remains pending.

## Remaining
1.2.53–57: metalinguistic conventional usage and semantics, not ordinary derivation.
2.4.10 and 8.2.83: historical textual social-register conditions, not inferred or operationalized for real people.
3.1.94: optional heterogeneous exception and general-affix interaction.
4.1.174: tadrāja designation scope.
6.4.22 and 8.2.1–3: cross-rule sequencing/visibility and exceptions.
8.3.99: lexical proper-name retroflexion.
Complete these with source-backed behavior, then independently adjudicate every rule and expand native engine/composition. Native and typed evidence categories must remain distinct. No changes to raw clause parsing or paragraph/workflow grammar are claimed.

## Verification
Fresh RC5: 419 passed. RC6: 220 passed, 14 skipped (234 collected); final CERT30 targeted suite 9 methods passed, 392 paired records; inherited supplemental 1,366 passed. Archived CERT23 native binary: 14 adapter tests passed. No fresh Rust rebuild, fresh native bridge corpus measurement, Kāśikā or Vedic full-match rerun, workplace 40 or 1,000-point comparisons.

## Reproduction
Extract cumulative ZIP, run restore.py (no downloads). Follow printed Python path; set PYTHONPATH=. and PYTHONTZPATH=''. Run unittest discover -s rc5 -p 'test*.py'; unittest discover -s rc6 -p 'test*.py'; unittest discover -s tests -p 'test*.py'. Prefix each with python -m. Set CERT30_WITNESSES to an absolute path for the full CERT30 test suite to emit witness JSON. Run evidence/build_ledger.py with predecessor ledger and selected sutrapatha.tsv as arguments. GitHub compressed witnesses must be decompressed for ledger rebuilding.

Source references: inherited selected sutrapatha edition; traditional commentary links per rule in new-typed-scope.csv; Granthālaya chapter commentary. No modern commentary corpus redistributed.
