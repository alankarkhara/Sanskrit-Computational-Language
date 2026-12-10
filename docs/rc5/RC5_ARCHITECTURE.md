# RC5 integrated architecture

## Twelve-subsystem taxonomy

The following is a release-documentation taxonomy, not a count of independent programs. Source modules are preserved and may be shared across several subsystems. The actual public facade is `rc5/runtime.py`. The profile diagrams below describe the current integration, not a claim that every path invokes every classical or mathematical module.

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

## Dataflow and trust boundaries

```mermaid
flowchart TD
  A[Original English prose + declared context] --> B{Whole-source review admitted?}
  B -->|yes| C[Full SCL: grammar and graph review]
  B -->|no| D{Supported local islands?}
  D -->|yes| E[Hybrid: local hypotheses + full original prose]
  D -->|no| F[Ordinary: original prose, no annotations]
  E --> G[Ordinary model advisory only]
  F --> G
  C --> H[Protected candidate set and clarification]
  H --> I[Signed review / receiving-agent replay]
  G --> J[Separate unverified output]
  I --> K{Complete supported execution + independent permit?}
  K -->|yes| L[Exact math OR local transaction]
  K -->|no| M[Review only / hold / deny]
  L --> N[Execution certificate and independent replay]
```

A native packet can enter the productive graph review directly rather than the English router. Mathematical/native and transactional APIs are separately callable through the facade. Whole-source grammar admission is not proof of uniqueness or permission. Hybrid local hypotheses never authorize execution; later qualifications or quotations may change their document-wide interpretation. The ordinary model advisory does not overwrite protected fields. No arbitrary workflow mixing native math and transactional effects is supported. There is no implicit promotion from semantic confirmation to authority.

## State and communication invariants

1. Preserve exact source and identity/version pairs. Preserve every admitted candidate or report incomplete/unsupported; do not invent a unique answer.
2. Scope local hypotheses explicitly; retain residual and covered prose. Model-generated interpretations are separate and unverified.
3. Unknown evidence remains unknown. Time-zone rules are version-pinned. Distinguish temporal order from authenticated completion.
4. Independent authority, current session/head, controller and sender keys, context and expected source digest must be supplied by the trusted caller; untrusted messages cannot establish them.
5. Review replay and execution replay have distinct contracts. Local ledger state and checkpoint are essential to single-use and historical replay. No distributed exactly-once or external truth claim.

For earlier E4.44 dataflow detail see `rc5/integration_docs/ARCHITECTURE.md`; its statement that English execution integration was future work is historical, superseded in part by E4.45/E4.46.

For the consolidated component-to-source and test index, see [RC5_COMPONENT_INDEX.md](RC5_COMPONENT_INDEX.md). The [repository README](../../README.md) contains the final engineering assessment and complete subsystem summary.
