# CERT43 — SCL-D1 bounded document conversion
Creator: Alankar Sukhdev Singh Khara. Builds on CERT42; independent normative
certification remains outstanding. Eight original Alankar rule IDs augment the
14 CERT42 rules, not Pāṇinian IDs or third-party operations.

## Interface and semantics
`rc6.alankar43.analyze(source, language=..., session=..., snapshot=..., entities=...)`
extends CERT42 privately; its public pathway and RC5 APIs remain unchanged.
English explicit scope grammar composes C1/C3 typed clauses. Sanskrit inputs
retain the existing G3/G4 native path and its unresolved speech-act gate.
Five singular-present verbs are supported for the quantifier/passive adapter.
Two mixed quantifiers are not assigned a default scope. Universal negative
quantification with exactly one binder is supported. Implicit negation scope
requires restatement. Parentheses control scope, but disjunction within them
still admits inclusive/exclusive readings. All leaf and connector offsets are
code-point offsets; original source and all unresolved questions are retained.

`compile_prose` produces a wire only if bounded review is complete with exactly
one selected semantic candidate, no questions and no truncation. A host-owned
receipt lookup is required to select among multiple candidates. SCL-D1 is a new
versioned **review-only** document syntax, not RC5 syntax and not an executable
workflow. It contains source, language, session/snapshot, evidence binding,
complete typed meaning with discourse links, and applied rule identifiers.
C1 clause expressions for quantified frames are rendered and parsed using the
existing C1 syntax. `verify_document` parses canonical JSON with duplicate and
non-finite rejection, then replays compilation with independently supplied
trusted context and receipts. Exact wire equality is required; a hash alone
does not prove authenticity. The caller must authenticate source, context and
receipts externally. No execution authority is granted.

## Remaining grammar
Grammar completeness differs from rule-ID initial evidence. 3983/3983 initial
Pāṇinian evidence from CERT40 is unchanged; full normative certification is
not demonstrated. English is not established as a surface-grammar subset of
Sanskrit. Cross-language semantic representation is the engineering goal.
Open areas include unrestricted vocabulary and valency, relative/complement
clauses, arbitrary embedding, quantifier/negation interactions, ellipsis,
coreference, deixis, idioms, modality scope, comparative constructions, time,
discourse and pragmatic intent. Corpus failures (62 forced Kāśikā; 679 testable
Vedic mismatches and 111 matcher gaps) and native bridge gaps remain. No
unrestricted-prose completeness percentage is justified. The SCL-D1
transport is not an execution protocol; workflow integration and authorization
require further tests. Original workplace and 1000-point independent
comparison are still pending.

Run `python -B -m unittest rc6.test_cert43` from the Python project.
Run the separate diagnostic with the same project on PYTHONPATH.
