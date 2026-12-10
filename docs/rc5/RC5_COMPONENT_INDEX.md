# RC5 component-to-source and test index

This index accompanies the README and [architecture specification](RC5_ARCHITECTURE.md). Paths in the source/test columns are repository-relative; grouped module names are shorthand within the preceding directory. This is a documentation taxonomy, not a claim that every component runs on every input.

| # | Subsystem | Key implementation | Input → output | Test / boundary |
|---|---|---|---|---|
| 1 | Universal communication gateway | `rc5/e446_hybrid.py`, `rc5/e445_gateway.py`, `rc5/integrated.py`, `rc5/english_native.py` | Source + context → full review, local hypotheses or ordinary route | `rc5/test_e446_hybrid.py`; no universal formal coverage |
| 2 | Pāṇinian grammar | `grammar/foundations.py`, `verbal_059.py`, `nominal_productive_rc4.py`, `clause_roles_rc4.py`, `rc5/e420_productive.py` | Declared token and frame features → bounded derivations/role candidates | `tests/test_verbal_058.py`, `test_nominal_productive_rc4.py`, `rc5/test_e420_productive.py`; not all sūtras complete |
| 3 | SCL sentence semantics | `language/rc4_rules.scl`, `rc5/e415_connectives.py`, `e440_review.py`, `e436_semantics.py` | Role bindings, predicates and time → event constraints | `rc5/test_e415_connectives.py`, `test_e439_e443.py`; explicit context |
| 4 | SCL paragraph/discourse | `rc5/e411_paragraph.py`, `e412_events.py`, `e414_quantified.py`, `e416_discourse.py`, `e418_implicit.py`, `e419_subordinate.py` | Finite events → graph, inherited candidates and scope | Profile-specific tests; bounded graph and declarations |
| 5 | Semantic constraints | `rc5/e410_graph.py`, `e417_unified.py`, `e420_productive.py`, `e440_review.py` | Candidate products + evidence → admitted set and dispositions | `test_e417_unified.py`; no unknown-intent proof |
| 6 | Decision trees/clarification | `rc5/e436_semantics.py`, `e441_dialogue.py`, `e445_clarification.py`, `integrated.py` | Candidate set + current signed history → question/selection/hold | `test_e439_e443.py`, `test_e445_gateway.py`; exact ≤16, balanced ≤256 |
| 7 | Formal mathematical foundations | `proof_kernel/{numeric,rewrites,confluence,symbolic,integration}.py`, `formal/F0.lean`, `FORMAL_SEMANTICS.md` | Restricted expressions and rewrite systems → local derivations/certificates | Inherited `tests/`; Lean candidate not machine checked here |
| 8 | Mathematical runtime | `core080/math_compute_rc4.py`, `math_ops_rc4.py`, `precision_ops_rc4.py`, `compute_ops_rc4.py`, `rc5/e421_compute.py`–`e426_control.py` | Typed task/graph → exact result/replay | `tests/test_math_compute_rc4.py`, RC5 profile tests; bounded resources |
| 9 | Authority | `rc5/e427_authority.py`, `e432_delegation.py`, `e434_integrated.py` | Independently signed permit and state → allowed/denied/consumed local authority | `test_e427_authority.py`, `test_e432_delegation.py`; no production trust service |
| 10 | Local transactional agents | `rc5/e428_operations.py`, `e429_workflow.py`, `e434_integrated.py`, `e445_gateway.py` | Typed authorized graph and object registry → simulated effects, receipts/checkpoint | `test_e434_integrated.py`, `test_e445_gateway.py`; local SQLite only |
| 11 | Communication/verification | `rc5/e46_certificate.py`, `integrated.py`, `e446_hybrid.py`, `core080/grounded089.py` | Signed source/review/execution record → independently replayed verification | `test_integrated.py`, `test_e446_hybrid.py`; external trust inputs |
| 12 | Experiment/assurance | `rc5/prose_model.py`, `e446_trial.py`, `e446_lab.py`, `e433_certification_intake.py`, `tests/`, `verify_rc5.py` | Paired cases and fixtures → raw records, regression logs, audit | Fixture and real inference separate; independent comparison pending |

## Subsystem specifications

### 01. Universal communication gateway

Unrestricted valid Unicode prose, native input, applicability detection, whole-source review, hybrid local hypotheses and lossless ordinary fallback.

See [RC5_COMMUNICATION.md](RC5_COMMUNICATION.md).

### 02. Pāṇinian grammatical architecture

Māheśvara Sūtras and pratyāhāras; bounded sandhi, nominal and verbal morphology, kāraka, case, agreement, compounds and subordinate constructions.

See [RC5_RULE_ACCOUNTING.md](RC5_RULE_ACCOUNTING.md).

### 03. SCL sentence architecture

Typed participant and object-version identities, predicates, conditions, quantification, reference, temporal precision and scope.

See [RC5_LANGUAGE_SPECIFICATION.md](RC5_LANGUAGE_SPECIFICATION.md).

### 04. SCL paragraph architecture

Discourse inheritance, implicit actors, cross-sentence references, event graphs, success dependencies and scope.

See [RC5_LANGUAGE_SPECIFICATION.md](RC5_LANGUAGE_SPECIFICATION.md).

### 05. Semantic constraint system

Finite candidate generation, compatibility constraints, evidence-aware dispositions and ambiguity preservation.

See [RC5_LANGUAGE_SPECIFICATION.md](RC5_LANGUAGE_SPECIFICATION.md).

### 06. Decision trees and clarification

Exact minimax up to 16 candidates; balanced partitions through 256 where distinguishable; signed answers, source amendments and freshness checks.

See [RC5_CLARIFICATION.md](RC5_CLARIFICATION.md).

### 07. Formal mathematical foundations

Operational semantics, typed effects, first-order rewriting, critical pairs, restricted proof kernel and confluence.

See [RC5_MATHEMATICS.md](RC5_MATHEMATICS.md).

### 08. Mathematical computation runtime

Exact integers and rationals, vectors, matrices, linear systems, Boolean operations, dependency graphs, branching, parallelism, caching and replay.

See [RC5_MATHEMATICS.md](RC5_MATHEMATICS.md).

### 09. Execution and authority system

Independent permissions, signed permits, single-use controls, delegation, expiry, revocation and state-bound verification.

See [RC5_SECURITY.md](RC5_SECURITY.md).

### 10. Transactional agent architecture

Registered object versions, simulated send/receive/read/approve/modify/transform, atomic transactions and historical replay.

See [RC5_API.md](RC5_API.md).

### 11. Communication and verification

Canonical transport, signatures, semantic replay, execution certificates and independently supplied trust context.

See [RC5_COMMUNICATION.md](RC5_COMMUNICATION.md).

### 12. Experimental and assurance architecture

Regression suites, adversarial fixtures, benchmark runners, paired no-SCL comparison, coverage and token instrumentation.

See [RC5_VALIDATION.md](RC5_VALIDATION.md).

## Supporting inventories and reproducibility

- [Pāṇinian register](PANINIAN_RULE_REGISTER.csv) and [SCL register](SCL_RULE_REGISTER.csv): source-linked classifications.
- [Rule counts](RULE_COUNTS.json) and [mathematical vocabulary](MATH_VOCABULARY.json): machine-readable inventories.
- [Comparative protocol](RC5_COMPARATIVE_PROTOCOL.md): baseline has no SCL assistance.
- [Release verification status](RELEASE_VERIFICATION_STATUS.json), [validation](RC5_VALIDATION.md), [provenance](RC5_PROVENANCE.md) and [historical index](HISTORICAL_INDEX.md).
