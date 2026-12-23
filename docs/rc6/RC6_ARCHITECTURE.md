# SCL RC6 — consolidated architecture
Creator: Alankar Sukhdev Singh Khara. Development specification.

## 1. Purpose and rule systems

SCL is a Sanskrit-inspired computational language for translating expressed
intent into typed, context-bound, verifiable representations. SCL never
interprets missing information as certainty. It can retain several admitted
meanings, ask a question or withhold conversion. Grammar review is not
authority to act.

Two distinct rule systems:
- **Pāṇinian grammar:** source-backed Sanskrit grammar, morphology, sandhi,
  derivation, grammatical designations and case/role licensing.
- **Alankar Rules:** SCL-authored semantic, computational and grammatical
  extension policies outside the classical rules, organized by five primary
  scopes: clause, sentence, paragraph, workflow and special. Classical-linked
  adapters and assurance policies are explicitly marked, not recounted as
  newly implemented sūtras or independent linguistic laws.

See [taxonomy](RC6_RULES.md) for 156 classified register entries, including all
128 RC5 entries and 28 RC6 extensions. CERT45 is a taxonomy/organization
checkpoint; no new grammatical coverage is claimed.

## 2. Concise runtime

| Component | Responsibility | Maintained interface / implementation |
|---|---|---|
| 1. Source and context intake | Preserve Unicode source, typed catalog, evidence and bindings. Do not assume catalog or world completeness. | rc6.runtime, RC5 compatibility gateway |
| 2. Pāṇinian grammar | Derive bounded Sanskrit forms and structural candidates from explicit lexical/morphological premises; retain actual trace IDs. | native_backend, native_clause_deriver, panini modules, native Rust runner |
| 3. Clause analyzer | Ground admitted predicate/role, morphology, speech act and alternatives; apply clause Alankar policies. | g3_clause, g4_ground, clause modules, RC5 productive grammar |
| 4. Sentence analyzer | Compose clauses with scope, quantifiers, conditions, negation and temporal relations; preserve alternatives. | alankar42, alankar43, RC5 connectives |
| 5. Paragraph analyzer | Link context, antecedents, discourse relations and local hypotheses; no inference from unmarked adjacency or missing context. | alankar44, analyzer31, RC5 discourse |
| 6. Workflow analyzer | Preserve explicit steps, dependencies, guards, restrictions, actor/object versions and unresolved intent. | workflow, plan32, RC5 workflow and transaction API |
| 7. Special-rule services | Clarification, mathematics, source binding, transport, replay, compatibility and assurance. | review, RC5 runtime services, alankar43/44, taxonomy |

Data flows from source to candidates to context-bound review, then to a
compiled review representation if ambiguity is resolved. Clarification
loops back to the relevant layer and must be authenticated or explicitly
restated. Separate authorization, execution and verification occur only
through an appropriate pre-existing plan/permit interface, never because a
grammar candidate or document is unique.

## 3. Public interfaces and compatibility

Use **rc6.runtime** for new code. All 22 original RC5 exports are imported
unchanged; RC5 remains separately callable. New entry points are additive:

- analyze_document, compile_document, verify_document: coordinated
  RC5 and RC6 bounded review; retain both profile results.
- compile_legacy_document, verify_legacy_document: SCL-L1 review
  transport retaining complete supported original RC5 meaning and signed
  dialogue constraints. SCL-D1 remains the separate CERT43 review format.
- list_alankar_rules, resolve_alankar_rule, taxonomy_summary:
  read-only taxonomy and source evidence queries; no rule execution.

SCL-L1 and SCL-D1 are review transports, not workflow authority. Conflicting
profiles, hybrid source, unresolved questions or unsupported context hold.
No cross-profile semantic equivalence or universal grammar theorem is
asserted. Existing RC5 mathematical and transactional execution APIs keep
their original independent permission controls. The CERT32 fixture executor
is read-only in-memory simulation, not an external operation.

## 4. Native engine and evidence

The native Rust runner accepts UTF-8 JSON/JSONL containing a closed typed
expression or explicit raw sandhi input. Unknown roots, unsupported forms,
resource bounds and invalid requests remain explicit failures. Record
binary hash, source revision, schema, alternatives and actual history.
Trace coverage is not normative certification. 3,983/3,983 selected rule
identifiers have initial native evidence at CERT40; scope, exceptions,
interaction, precedence and independent adjudication remain separate.

Detailed implementation contracts and limitations remain in module
docstrings and original historical research records. See [file map](RC6_FILE_MAP.md)
and [verification](RC6_VERIFICATION.md).

### Source-conditioned native variant review (CERT71)
The additive `rc6.runtime.analyze_source_variants` interface composes bounded
native derivation reports with explicit caller-asserted meaning and source
trace checks. The legacy report is preserved; typed, held and cited-example
subsets remain distinct. Missing meaning requires clarification, not selection.
`verify_source_variants` replays against an independently supplied request and
context. These routines are not normative certification or execution authority.
See [CERT71 evidence and scope](../../research/rc6/cert71/README.md).

CERT72 adds `analyze_sandhi_profiles` and `verify_sandhi_profiles` under the
same source-conditioned rule. Kāśikā cited-example inventories and Kaumudī
compositional inferences are explicitly separated and compared against native
intermediate states and optional decisions. See [CERT72 scope](../../research/rc6/cert72/README.md).
