# Sanskrit Computational Language v1.0.0-rc.4
## Paragraph semantics, temporal constraints, and scope

**Unpublished research candidate.** For the supported paragraph language and trusted state, SCL produces one reviewable plan, asks a targeted question, or rejects an inconsistent/unsupported request. This is not a claim about all ambiguity in unrestricted paragraphs.

| Class | Behavior |
|---|---|
| Time and attachment | Absolute offsets, named IANA zones, local calendar days, elapsed seconds, and event/step anchors. Repeated local times ask which occurrence; nonexistent times require revision. Half-open windows exclude their endpoint. |
| Scope and exceptions | Explicit sets of affected steps, alternatives, inheritance, conflict questions, and explicit local exceptions. Scope never confers permission. |
| Reference and roles | Exact object IDs, type-based selection, an earlier step's single object, explicit participant roles, and targeted questions for unresolved actors, recipients, and objects. |
| Quantification | One or all objects of a type in a frozen registry. No silent substitution. Groups are not atomic; each object gets its own check. |
| Conditions and negation | Guards test named trusted Boolean facts against true or false. False skips; unknown requires trusted evidence. Opposite guards can express alternative branches. |
| Order, dependency, failure | Orders effects independently of requiring a predecessor's success. A failed or skipped predecessor blocks a success-dependent action. Simultaneous same-object effects with a writer require a stated order. |
| Permissions and effects | Reuses the RC3 typed observe/share/transfer catalog. Policy and actor signatures bind the request, answers, reviewed plan and trusted snapshot digest. Effects require the exact grant and custody. The event trace can be replayed against separate trusted inputs. |
| Prose handoff | The review_proposals API retains original prose. A person selects a proposed structured translation; the choice binds the source and alternatives to the resulting paragraph. A bounded English workflow front end with named-city clocks and selected paraphrases can propose native SCL readings; unrestricted prose and automatic fidelity are not claimed. |

Typed native SCL predicates in language/rc4_rules.scl govern the new paragraph layer. The host supplies civil-time conversion, state validation, cryptography, and synthetic execution. Role binding, inheritance, scope, and exception are Pāṇinian-inspired design ideas. Time, authorization, concurrency, and replay are SCL extensions, not Pāṇini's original sūtras.

## Try it

[Start here](RC4_START_HERE.md) for setup and a choice of review paths.

    python -m pip install -r requirements-rc4.txt
    python paragraph_rc4_cli.py rc4_examples/scope_and_time.scl rc4_examples/snapshot.json
    python paragraph_rc4_cli.py rc4_examples/scope_and_time.scl rc4_examples/snapshot.json --answers rc4_examples/answers.json
    python verify_rc4.py

The example ships two equal-content letters. The first question asks whether a window governs delivery only or also the later read. The second asks which letter. Selecting the broader window then reveals a conflict: the read falls outside the window. The candidate refuses rather than moving the read. Readiness is neither approval nor execution.

## Review-only English and Sanskrit evidence

The [RC4 code and schema map](docs/RC4_CODE_MAP.md) indexes English reference chains, rule scope, time and scenario scope, attribution, argument structure, explanations and paired units. These modules produce reviewable readings only. They neither drive the controlled workflow translator nor confer authority.

A separate [Sanskrit voice and speaker guide](RC4_VOICE_AND_SPEAKER_GUIDE.md) covers bounded active/passive role mapping and present first-person forms. Its role tuple shares semantic fields with the English reviewer; the two are not an end-to-end translation system.

The final exposed English development sample met 32/32 frozen interpretation targets with no partials and zero action candidates. The benchmark used during development and technical regression checks are reported separately in [validation and packaging](docs/RC4_VALIDATION.md).

## Extended RC4 candidate

The [extended paragraph guide](RC4_EXTENDED_GUIDE.md) documents finite window placement and recurrence, exact quantity-and-unit guards, planned and successful object groups, signed pre-effect retry, and explicit compensation. These are covered by focused and cross-feature tests.

The [native sandhi and Sanskrit paragraph bridge guide](RC4_PANINIAN_BRIDGE.md) documents four native sandhi calls, typed kāraka bindings, nested scope witnesses, and outcome guards.

The [declarable morphology and tense/mood guide](RC4_TENSE_MOOD_GUIDE.md) documents reusable nominal and active thematic second- and third-person finite verb patterns, one bounded obligation construction, and a fail-closed action boundary.

The [workflow vocabulary guide](RC4_WORKFLOW_VOCABULARY.md) documents a source-linked vocabulary, the difference between typed and analysis-only terms, and the approval authority boundary.

The [mathematics and computation guide](RC4_MATH_COMPUTE_GUIDE.md) documents the two native package imports, source-linked vocabulary, 35 executable operations, and exact reexecution receipts.

The [selection, guards, and precision guide](RC4_SELECTION_GUARDS_PRECISION.md) documents exact target counts, explicit eligibility policy, three-valued compound guards, exact rounding/truncation, and the frozen-fixture regression.

The [English prose front-end guide](RC4_ENGLISH_PROSE_GUIDE.md) documents source-span witnesses, explicit alternatives for reference/effect/scope, and selected-reading review through the native SCL parser.

The [punctuation and focus guide](RC4_DISCOURSE_GUIDE.md) documents the Unicode source profile, bounded Hindi and Arabic templates, explicit scope restrictions, and how quotation and unanswered questions are kept out of action review.

The [English prose guide](RC4_ENGLISH_PROSE_GUIDE.md) now includes source-linked composition across explicit paragraphs, compound Boolean conditions and coordinated references. The [acoustic prominence guide](RC4_PROSODY_GUIDE.md) describes a separate offline English WAV pilot with externally supplied word timings and conservative abstention.

The [review-only clause guide](RC4_CLAUSE_INTERPRETATION_GUIDE.md) documents source-linked English discourse hypotheses and new bounded Pāṇinian checks for prior action and finite person. This is not an unrestricted English or Sanskrit parser.

## Limits and next tests

- This is an isolated simulator, not a scheduler or production agent. A relative step time uses its **planned instant**. An observed completion timestamp must come from a trusted snapshot. External clock and live reauthorization are outside this package.
- Out of scope: inference of fuzzy times without stated bounds, open-ended recurrence, unstated rounding, unsupported unit dimensions, inferred causal priority, arbitrary logical scope, cross-paragraph exceptions, atomic rollback, and concurrency across agents.
- The previous 40-instruction pilot is not an RC4 benchmark. There is no blinded English/Sanskrit accuracy claim. Independent bilingual prompts and a non-Pāṇinian comparator are next.
- RC3 baseline DOI: https://doi.org/10.5281/zenodo.24857216 . RC4 has no public DOI. Two legacy metadata files used by the RC3 verifier are preserved under rc3_legacy/.

## Final source audit

The [release assessment](docs/RC4_RELEASE_ASSESSMENT.md) records the
preservation and ambiguity checks. The generated
[rule and vocabulary catalog](docs/RC4_RULE_AND_VOCABULARY_CATALOG.md)
distinguishes sūtra references from native SCL rules and notes operational limits.
