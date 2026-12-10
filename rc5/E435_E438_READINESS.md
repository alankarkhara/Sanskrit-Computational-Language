# RC5 implementation freeze candidate — NOT certified

Primary objective: reduce consequential semantic ambiguity, not message size. JSON size parity is acceptable. Research scope: bounded local simulator, no external effects, production authentication or distributed exactly-once guarantees. Earlier RC1–RC4 and RC5 experimental assets remain unchanged.

## Six-layer language specification index

| Layer | Implemented bounded profile | Entry point / governing specification |
|---|---|---|
| Grammar | G5.2 and productive declarations: nominal, modifier, finite and nonfinite analyses | `e49_grammar.py`, `e420_productive.py`, `E420_PROTOCOL.md`; original `../MORPHOLOGY_SPEC.md` and `../RC4_PANINIAN_BRIDGE.md` |
| Discourse | P5.1–P5.10: controlled paragraphs, event graphs, quantified groups, connectives, pronouns, modifiers, implicit subjects, subordinate actions | `e411_paragraph.py` through `e420_productive.py` (numbered profiles); respective E411–E420 protocols |
| Constraints | Evidence, explicit scope, signed clarification, candidate optimization | `e210`/`e417_unified.py`, `e436_semantics.py`; `E210_E211_PROTOCOL.md`, `E417_PROTOCOL.md` |
| Computation | P5.11–P5.15: exact operations, prefix expressions, results, caching, scheduling, conditional merge | `e421_compute.py` through `e426_control.py`; respective protocols |
| Authority | P5.16–P5.20: single-use local permits, simulated effects, workflows, bounded delegation | `e427_authority.py`, `e428_operations.py`, `e429_workflow.py`, `e432_delegation.py`, `e434_integrated.py` |
| Verification | Signed records, deterministic replay, trusted context and local historical checkpoints | `e46_certificate.py`, `e434_integrated.py`, profile-specific issue/receive APIs |

`E437_RULE_INDEX.json` inventories the original registry rows with their original implementation labels and recognizer entries. It also indexes the SCL catalogues and protocols by content hash. This is a traceability index, not a newly audited count of fully implemented sutras. `E437_SPEC_SOURCES.md` consolidates the existing profile/rule documentation verbatim with file headings; older descriptions may be superseded by later additive profiles. Do not treat every historical proposal as implemented.

## Source syntax and boundaries

Use `ProductiveGraph().evaluate(x)` for P5.10 review: x contains source, registered entities, lexical declarations, predicates, deadline declarations, metadata, facts, receipts and current time. See `test_e420_productive.py` for concrete fixture schema. Example: `e1: śiṣyaḥ śubham patram racayati.` with explicitly registered lexicon; second line `e2: saḥ tat racayati.` uses bounded anaphora. P5.5 condition syntax: `yadi sarve kartā ready tarhi ...` and `yadā e1 sampanna tadā ... yāvat d`. Mathematical P5.12 source uses `:: (guṇana 7 5)`; P5.13 supports prior result `@e1`; P5.15 uses complementary Boolean branch guards and `saṅgama`. Each profile has its own input and verification contract; these are not a single unrestricted language parser. Local execution is separate from review, needs exact permits, and is confined to research fixtures. No implicit authorization from grammar.

## E4.35/36 implementation status

`e435_adapters.run` is a public packet boundary for four arms. It never receives private labels/answers. Native and shared JSON return full P5.10 reviews. For the restricted E4.31 two-event domain it exposes a common seven-field candidate projection. The independent solver is still bounded; other inputs are unavailable. Typed JSON needs an external model proposal; validation checks shape not correctness. No actual inference, budget enforcement, independent reviewer or generalized comparison is implemented by this adapter. Model-facing packets need independent leakage audit. The old comparator is not a general source parser. Full candidate comparison outside this domain and an actual matched clarification loop are outstanding.

`e436_semantics.deadline_review` adds explicit inclusive calendar-date or offset-bearing instant semantics. A calendar zone is required for date-only comparison; no midnight/end-of-day timestamp is invented. A missing clock holds. Explicit scope is mandatory. This additive utility is not automatically wired into earlier profiles. `clarify` implements exact unit-cost minimax on caller-supplied candidate dictionaries and distinguishing fields (up to 16), preserving all supplied alternatives; a unique candidate is not human-confirmed intent. This is not signed dialogue integration or a proof of complete candidate discovery. Five new smoke methods and five E4.34 methods passed; not certification.

## Certification boundary

Individual 79 disagreement records and independent human cases not available here. Do not claim adjudication or held-out validation. The 288-case historical comparison is a development tie against the independent solver. E4.8 GPU run remains unverified. Complete integration of date-only scope and clarification, broader independent source parsing, real model adapter and clarification loop, independent adjudication and final evaluation protocol remain blockers. Final freeze and certification must occur after these are resolved or explicitly scoped out. This archive is a hash-pinned candidate only, not a certified or implementation-complete release.

## Reproduction

Python 3.13.5 smoke environment: `PYTHONPATH=/path/to/pinned-tzdata python -B -m unittest rc5.test_e435_e436 rc5.test_e434_integrated -v`. Original requirements unchanged. Candidate environment inventory records actual dependency versions, not a claim of cross-platform reproducibility. After implementation freeze, execute full RC5 discovery and original `verify_rc4.py` under supported Python versions, then independent matched evaluation. Do not publish or modify prior tags or DOIs.
