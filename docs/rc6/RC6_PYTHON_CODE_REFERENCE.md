# RC6 Python code reference

Generated from Python AST; signatures are inventory, not a stability promise. See RC6_ARCHITECTURE for semantic contracts and evidence levels. Tests are listed separately by module.

## `rc6/__init__.py`


## `rc6/__main__.py`

Offline JSON review entry point. Does not accept confirmation receipts.

Internal dependencies: `rc6.review`


## `rc6/accent_translate33.py`

Translate literal tester-method accent fixtures absent from the old inventory.

Only reviewed get_tester()/OnceLock patterns enabling svaras are accepted.
No assumption that an unaccented surface proves an accent rule.

Internal dependencies: `rc6.bridge_translate33`, `rc6.kashika_cert`

- `translate(source, previous)` (line 12)
- `main()` (line 41)

## `rc6/alankar42.py`

Alankar Rules v0.1: source-preserving bounded sentence/discourse review.

Separate from Pāṇinian grammar. This adapter composes existing clause analyses;
it neither parses unrestricted language nor certifies world truth or authority.
All alternatives within the declared constructions are retained or the entire
composition is blocked at its resource bound. Offsets are Python code points.

Internal dependencies: `rc6.analyzer31`, `rc6.clause`, `rc6.clause_c3`, `rc6.clause_c5`, `rc6.g4_ground`, `rc6.review`, `rc6.workflow`

- `_span(source, start, end)` (line 35)
- `_question(binding, kind, target, question, options=())` (line 38)
- `_trees(leaves, ops)` (line 42)
  - All binary associations of the exact sequence; no invented precedence.
- `_parse_sentence(source, start, end, language)` (line 56)
  - A full sentence span or failure; connector tokens never enter leaf spans.
- `_partition(source)` (line 109)
  - Require exact coverage by sentence spans and whitespace; no partial prefix.
- `_english42(source, entities, session, snapshot)` (line 123)
  - Surface-specific English auxiliary support, separate from Pāṇini.
- `_substitute(tree, choices)` (line 141)
- `_assertion(candidate)` (line 145)
- `_conflicts(meanings, links)` (line 153)
  - Flag exact positive/negative assertion pairs for human contextual review.
- `_analyze(source, *, language, session, snapshot, entities=(), grammar=None, catalog=None, encoding='IAST', participants=None, antecedents=None, vocabulary=None, relation_premises=None, reference_premises=None, _extension=None)` (line 172)
  - Analyze source against a closed bounded grammar; return review, never plan.
- `analyze(source, *, language, session, snapshot, entities=(), grammar=None, catalog=None, encoding='IAST', participants=None, antecedents=None, vocabulary=None, relation_premises=None, reference_premises=None)` (line 311)
  - CERT42 compatibility entry point; extension hooks are private.
- `resume(source, *, receipts=(), trusted_lookup, **kwargs)` (line 320)
  - Select only a complete candidate via host-authenticated, replay-bound receipt.
- `analyze_document(packet, documents=(), people=(), *, session, snapshot, grammar=None, catalog=None, encoding='IAST', participants=None, antecedents=None, vocabulary=None, relation_premises=None, reference_premises=None)` (line 340)
  - Opt-in four-layer integration; retain the CERT31/RC5 route without mutation.

## `rc6/alankar43.py`

CERT43: explicit scope grammar and replay-checked SCL-D1 document transport.

This closed grammar extension is not an unrestricted English parser. Compilation
requires full bounded review, no unresolved question, and one selected meaning.
A document is evidence-bound semantic data, never executable authority.

Internal dependencies: `rc6`, `rc6.clause`, `rc6.clause_c3`, `rc6.review`

- `_term(text, kind, variable)` (line 32)
- `english_leaf(source, entities, session, snapshot)` (line 37)
  - Bind quantifier frames using C1 and preserve both mixed scope readings.
- `parse_sentence(source, start, end, language)` (line 77)
  - Explicit grouping and unary negation with exact leaf/operator spans.
- `analyze(source, **context)` (line 150)
- `resume(source, *, receipts=(), trusted_lookup, **context)` (line 164)
  - Only a host-authenticated, context-bound selection can narrow candidates.
- `_canonical(obj)` (line 180)
- `compile_prose(source, *, receipts=(), trusted_lookup=None, **context)` (line 183)
  - Produce SCL-D1 only for complete bounded review, never on raw fallback.
- `verify_document(wire, *, receipts=(), trusted_lookup=None, **context)` (line 202)
  - Strict canonical parse AND full replay; syntax or digest alone is insufficient.

## `rc6/alankar44.py`

Additive RC5/CERT43 document coordinator with exact legacy replay.

Legacy semantics remain in their own schema. SCL-L1 is a review-only transport
for complete RC5 candidate data, not a conversion to C1 or execution permit.
SCL-D1 remains the independent CERT43 language. No unsupported semantic
crosswalk or automatic promotion of fallback is asserted.

Internal dependencies: `rc5`, `rc5.e436_semantics`, `rc6`, `rc6.alankar46`, `rc6.alankar47`, `rc6.analyzer31`, `rc6.clause`, `rc6.review`, `rc6.workflow`

- `_validate(packet, session, snapshot)` (line 26)
- `_canonical(value)` (line 31)
- `compile_legacy_document(packet, *, session, snapshot, history=None, anchor=None, controller_pub=None)` (line 34)
  - Exact RC5 whole-source candidate, including native/semantic details.
- `verify_legacy_document(wire, packet, *, session, snapshot, history=None, anchor=None, controller_pub=None)` (line 89)
  - Independent packet and trusted session/history required at receiver.
- `analyze_document(packet, documents=(), people=(), *, session, snapshot, entities=(), grammar=None, catalog=None, encoding='IAST', participants=None, antecedents=None, vocabulary=None, relation_premises=None, reference_premises=None, receipts=(), trusted_lookup=None, history=None, anchor=None, controller_pub=None)` (line 102)
  - Inspect all four layers, keep both profiles and their original evidence.
- `compile_document(packet, documents=(), people=(), **context)` (line 163)
- `verify_document(wire, packet, documents=(), people=(), **context)` (line 166)
  - Replay the unified routing decision, not just inner wire syntax.

## `rc6/alankar46.py`

CERT46 bounded embedded-clause review. Source-preserving, non-executable.

Only the declared English constructions are parsed here. Sanskrit inventory
entries are hypotheses for future independently adjudicated construction tests.
No candidate implies truth, authorization, or a complete unrestricted parse.

Internal dependencies: `rc6.alankar43`, `rc6.clause_c3`, `rc6.review`

- Class `Block` (line 29)
- `construction_inventory()` (line 32)
  - Return the versioned construction inventory, not a coverage percentage.
- `_canonical(x)` (line 36)
- `_combine(op, children, **fields)` (line 39)
- `_top(text)` (line 45)
  - Return depth-zero character positions; reject unmatched punctuation.
- `_entity_options(alias, kind, es)` (line 57)
- `_leaf(text, es, session, snapshot)` (line 65)
- `_relative(t, es, session, snapshot)` (line 78)
  - Nonrestrictive subject relatives with commas and typed shared head.
- `_parse(t, es, session, snapshot, depth=0)` (line 107)
- `_rules(tree)` (line 159)
- `analyze_constructions(source, *, language, session, snapshot, entities=())` (line 171)
  - Review a single explicitly bounded English sentence; no guessed context.
- `compile_constructions(source, **context)` (line 198)
  - Standalone bounded review transport; not the unified workflow compiler.
- `verify_constructions(wire, source, **context)` (line 207)
  - Recompute on independent source and catalog; reject any nonexact wire.

## `rc6/alankar47.py`

CERT47 bilingual construction review: explicit bounded syntax and binding.

Sanskrit input is unsandhied IAST citation form, not unrestricted connected
Sanskrit. Parentheses/commas are SCL-controlled delimiters. The inherited C3
clause validator supplies predicate, case, agreement and TAM evidence.
No world truth, authority, or complete cross-language equivalence is inferred.

Internal dependencies: `rc6`, `rc6.clause`, `rc6.clause_c3`, `rc6.clause_c4`, `rc6.morphology_c3`, `rc6.review`

- Class `Block` (line 50)
- `construction_inventory_v2()` (line 53)
- `_product(*parts)` (line 56)
- `_typed_entity(alias, kind, es)` (line 62)
- `_sa_leaf(text, es, session, snapshot, lookup=nominal_analyses, allowed=())` (line 69)
- `_virtual(es, kind)` (line 81)
- `_abstract(tree, key, kind)` (line 89)
  - Replace only the synthetic role slot, never source/world identities.
- `_sa_rel(left, right, es, session, snapshot)` (line 97)
- `_matrix_noun(surface, es)` (line 128)
- `_sa_parse(text, es, session, snapshot, depth=0)` (line 134)
- `_en_restrictive(t, es, session, snapshot)` (line 192)
- `_en_control(t, es, session, snapshot)` (line 218)
- `_en_discourse(source, es, session, snapshot, bindings)` (line 240)
- `_en_parse(t, es, session, snapshot, depth=0)` (line 284)
- `_walk_values(value)` (line 336)
- `analyze_constructions_v2(source, *, language, session, snapshot, entities=(), reference_bindings=None)` (line 343)
- `compile_constructions_v2(source, **ctx)` (line 383)
- `verify_constructions_v2(wire, source, **ctx)` (line 391)
- `_projection(t)` (line 398)
  - Explicit lossy common fragment: no full semantic equivalence claim.
- `compare_constructions(english, sanskrit, *, session, snapshot, entities=())` (line 419)
  - Compare singleton projections from independently analyzed sources.

## `rc6/alankar48.py`

Compose existing C4/C5 clause evidence within source-bound CERT47 scope.

This is an additive integration profile, not a new Sanskrit grammar engine.
Options are trusted caller premises scoped to exact leaf offsets. The older
profiles, identifiers and transport formats remain unchanged.

Internal dependencies: `rc6`, `rc6.alankar44`, `rc6.clause`, `rc6.clause_c3`, `rc6.clause_c5`, `rc6.review`

- Class `Block` (line 26)
- `_span(s, a, b)` (line 28)
- `analyze_composed(source, *, session, snapshot, entities=(), leaf_options=None)` (line 30)
  - Recognize existing explicit paired subordination, recursively lifting
- `compile_composed(source, **ctx)` (line 122)
- `verify_composed(wire, source, **ctx)` (line 130)
- `compile_document_v2(packet, documents=(), people=(), *, leaf_options=None, **ctx)` (line 135)
  - Opt-in document integration. Preserve existing routes exactly.
- `verify_document_v2(wire, packet, documents=(), people=(), **ctx)` (line 178)

## `rc6/analyzer31.py`

Opt-in four-layer review coordinator; never an unrestricted-language oracle.

Source and evidence survive review. Only host-authenticated receipts can select
a candidate, and no review is an execution permit.

Internal dependencies: `rc5.runtime`, `rc6.clause`, `rc6.clause_c5`, `rc6.g4_ground`, `rc6.review`, `rc6.workflow`

- `_spans(text)` (line 19)
  - Tentative boundaries with exactly reconstructable offsets, no completeness claim.
- `_q(binding, kind, field, text, options=(), step=None)` (line 28)
- `analyze(packet, documents=(), people=(), *, session, snapshot, grammar=None, catalog=None, encoding='IAST', participants=None, antecedents=None, vocabulary=None)` (line 32)
- `resume(packet, documents=(), people=(), *, session, snapshot, receipts=(), trusted_lookup, **kw)` (line 114)
  - Replay exact analysis and accept identity selections only from host lookup.

## `rc6/audit_analyzer31.py`

Developer-designed diagnostic inventory (not the original 40 or independent evaluation).

Internal dependencies: `rc6.analyzer31`, `rc6.review`, `rc6.workflow`

- `main()` (line 36)

## `rc6/bridge_translate32.py`

Conservative extension of the inherited literal fixture translator.
Adds exact scoped imports and explicit raw Pada::from_text pairs only.
No dropping required surface constraints or inferred semantic values.

Internal dependencies: `rc6.kashika_cert`, `rc6.kashika_cert3`

- `atom(x)` (line 11)
- `root(r)` (line 14)
- `stem(r)` (line 20)
- `expr(r, nested=False)` (line 23)
- `request(r)` (line 32)
- `krt(xs, filename)` (line 36)
- `exp(a)` (line 41)
- `extra(name, args, env, file)` (line 42)
- `translate(source, old)` (line 76)

## `rc6/bridge_translate33.py`

Typed source-fixture translation, CERT33.

No arbitrary Rust execution, expected-form substitution, or constraint dropping.
Only immutable literal bindings, recognized constructors and audited helper
signatures are accepted. Ignored upstream tests are a separate forced stratum.

Internal dependencies: `rc6.bridge_translate32`, `rc6.kashika_cert`, `rc6.kashika_cert3`

- Class `Translator` (line 16)
  - One function's immutable bindings and explicitly imported affix names.
  - `Translator.__init__(self, file, env, krt_names=(), krt_glob=False)` (line 18)
  - `Translator.resolve(self, xs, depth=0)` (line 22)
    - Dereference literal names only; reject cycles and depth overflow.
  - `Translator.e(self, xs)` (line 31)
  - `Translator.krt(self, xs)` (line 34)
  - `Translator.taddhita(self, xs)` (line 44)
  - `Translator.root(self, xs, prefixes=(), sanadi=(), depth=0)` (line 50)
    - Preserve nominal-root sanadi choice and literal root antargana.
  - `Translator.sup(self, x, case='Prathama', num='Eka', gender='Pum', depth=0)` (line 95)
  - `Translator.compound(self, n, a, depth=0)` (line 98)
    - Translate exact Samasa constructor types and member inflections.
  - `Translator.stem(self, xs, depth=0)` (line 117)
    - Encode nested morphology; never erase required text constraints.
  - `Translator.request(self, n, a)` (line 135)
    - Return (closed native request, expected set); no backend access.
- `key(r)` (line 190)
- `translate(source, previous, include_ignored=False)` (line 193)
  - Only source rows previously untranslated; ignored rows stay labelled.
- `main()` (line 234)

## `rc6/bridge_translate87.py`

CERT87: closed, source-bound fixture helper expansion.

Never evaluate Rust, substitute a target form, or erase a required surface.
Only literal constructor signatures and exact audited closure templates are
expanded. These are research fixture translations, not automatic prose analysis.

Internal dependencies: `rc6.bridge_translate32`, `rc6.bridge_translate33`, `rc6.kashika_cert`

- `_tokens(s)` (line 13)
- Class `Translator87` (line 30)
  - Additive source translator; unchanged CERT33 fallback.
  - `Translator87.root(self, xs, prefixes=(), sanadi=(), depth=0)` (line 32)
  - `Translator87.stem(self, xs, depth=0)` (line 59)
  - `Translator87.request(self, n, a)` (line 81)
- `census(source, *, candidate=Translator87, baseline=Translator)` (line 92)
  - Enumerate explicitly attributed, straight-line source fixtures.

## `rc6/bridge_translate88.py`

Explicit source-required nested bases. No target-form substitution.

Internal dependencies: `rc6.bridge_translate87`, `rc6.kashika_cert`

- Class `Translator88` (line 8)
  - `Translator88.pin(self, expr, tokens)` (line 9)
  - `Translator88.stem(self, xs, depth=0)` (line 16)
- `new_census(source)` (line 45)

## `rc6/c3_catalog.py`

Cumulative source-linked census; trace participation is not full implementation.

Internal dependencies: `rc6.morphology_c3`, `rc6.panini_catalog`

- `build()` (line 5)
- `summary(rows)` (line 19)

## `rc6/c3_cli.py`

Offline RC6-C3 morphological and clause review entrypoint.

Internal dependencies: `rc6.clause`, `rc6.clause_c3`, `rc6.morphology_c3`

- `main()` (line 7)

## `rc6/c4_catalog.py`

Cumulative edition register; separate reused profiles from new local operations.

Internal dependencies: `rc6.c3_catalog`

- `build()` (line 22)
- `summary(rows)` (line 30)

## `rc6/c4_cli.py`

JSON stdin review of a connected clause, compound, or segmentation.

Internal dependencies: `rc6.clause`, `rc6.clause_c4`, `rc6.sandhi_c4`

- `main()` (line 6)

## `rc6/c5_catalog.py`

Deduplicated C5 register and conservative scope classification.

Internal dependencies: `rc6.c4_catalog`, `rc6.panini_c5`

- `build()` (line 11)
- `summary(rows)` (line 30)

## `rc6/c5_cli.py`

Internal dependencies: `rc6.clause`, `rc6.clause_c5`, `rc6.panini_c5`

- `main()` (line 5)

## `rc6/cert26_profile.py`

Reproduce full finite-profile native/compatibility comparison; retain differences.

Internal dependencies: `rc6.g3_clause`

- `compare(binary)` (line 5)

## `rc6/certification.py`

Fail-closed Pāṇinian certification ledger. No self-issued scholarly approvals.

Internal dependencies: `rc6.c5_catalog`, `rc6.g1_registry`, `rc6.g2_backend`, `rc6.native_oracle`, `rc6.review`

- `verify_trace(c, d)` (line 14)
  - Check exact output, variant identity, step index, before/after and source.
- `ledger(certificates, bounded_evidence, deriver=None)` (line 26)

## `rc6/clause.py`

RC6-C1 finite controlled clause review. No execution or authorization.

Pāṇinian-inspired role names are SCL mappings, not claims of new sutra implementations.
The explicit input is a closed structured grammar; the English front end is a bounded adapter.

Internal dependencies: `rc6.review`

- Class `Entity` (line 38)
- `_result(source, status, *, reason=None, candidates=(), question=None)` (line 44)
- `_timestamp(value)` (line 48)
- `_validate_frame(frame)` (line 56)
- `analyze_frame(frame, entities, *, session, snapshot, source=None)` (line 87)
  - Exhaustive finite product for the declared grammar and supplied catalog.
- `resolve_frame(frame, entities, *, session, snapshot, receipt, trusted_receipt_lookup, source=None)` (line 152)
  - Only the host-owned, requester-authenticated receipt store may narrow.
- `parse_english(source)` (line 175)
- `analyze_english(source, entities, *, session, snapshot)` (line 190)
- `_no_duplicates(pairs)` (line 200)
- `parse_scl(source)` (line 207)
- `render_scl(frame)` (line 240)
- `analyze_scl(source, entities, *, session, snapshot)` (line 247)

## `rc6/clause_c3.py`

C3 controlled Sanskrit clause processing with grammatical TAM retained.
Never authorize or execute. No arbitrary prose, omitted roles, or group binding.

Internal dependencies: `rc6.clause`, `rc6.morphology_c3`, `rc6.panini_case`, `rc6.review`

- `_out(source, status, **kw)` (line 18)
- `_snapshot_entities(entities)` (line 22)
- `_lift(source, frame, tam, es, *, session, snapshot, grammar)` (line 30)
  - C1 remains the binder; C3 IDs cover the full grammatical qualification.
- `_frame(pred, roles, polarity, act='assert')` (line 44)
- `_tam(v)` (line 47)
- `_location(words, verb_index, negative, source, es, session, snapshot)` (line 49)
- `analyze_sanskrit(source, entities, *, session, snapshot, participants=None)` (line 68)
- `_analyze_sanskrit(source, entities, *, session, snapshot, participants=None, nominal_lookup=nominal_analyses)` (line 71)
- `resolve_sanskrit(source, entities, *, session, snapshot, participants=None, receipt, trusted_receipt_lookup)` (line 161)
- `analyze_english(source, entities, *, session, snapshot)` (line 190)

## `rc6/clause_c4.py`

C4 connected-clause review; grammar ambiguity never ranked by parse success.

Internal dependencies: `rc6.clause`, `rc6.clause_c3`, `rc6.morphology_c3`, `rc6.review`, `rc6.sandhi_c4`

- `_out(source, status, **kw)` (line 19)
- `compound_report(word)` (line 21)
- `_finish(source, es, session, snapshot, readings, grammar, **extra)` (line 24)
- `_nonfinite(source, words, es, session, snapshot, participants, seg)` (line 33)
- `analyze(source, entities, *, session, snapshot, vocabulary=None, participants=None, compound_bindings=None)` (line 72)
- `resolve(source, entities, *, session, snapshot, receipt, trusted_receipt_lookup, **kwargs)` (line 129)

## `rc6/clause_c5.py`

C5 bounded recursive clause composition and explicit group/reference scope.
Reports are semantic reviews, never execution plans or verified world facts.

Internal dependencies: `rc6.clause`, `rc6.clause_c3`, `rc6.clause_c4`, `rc6.morphology_c3`, `rc6.panini_c5`, `rc6.panini_case`, `rc6.panini_definitions`, `rc6.review`

- `_out(source, status, **kw)` (line 18)
- `_finish(source, es, session, snapshot, meanings, evidence)` (line 20)
- `_entity(e)` (line 28)
- `_matches(alias, kind, es)` (line 29)
- `_nom(word, case)` (line 30)
- `_group_read(source, words, es, session, snapshot, distribution)` (line 31)
- `_genitive(source, words, es, session, snapshot, genitive_relation)` (line 65)
- `_participle(source, words, es, session, snapshot)` (line 86)
- `analyze_sanskrit(source, entities, *, session, snapshot, distribution=None, genitive_relation=None, **c4_options)` (line 108)
- `_english_leaf(s, es, session, snapshot)` (line 129)
- `analyze_tree(tree, entities, *, session, snapshot)` (line 133)
- `parse_english(source)` (line 179)
  - Exact two-clause constructions; nested or ambiguous surface syntax
- `analyze_english(source, entities, *, session, snapshot)` (line 192)
- `resolve_tree(tree, entities, *, session, snapshot, receipt, trusted_receipt_lookup)` (line 197)

## `rc6/clause_cli.py`

Offline JSON entrypoint, without receipts or execution.

Internal dependencies: `rc6.clause`

- `main()` (line 6)

## `rc6/code_docs33.py`

Generate a deterministic API inventory from RC6 Python source, without imports.

- `generate(root)` (line 5)
  - Emit file-level docs, internal imports and module/class/function signatures.
- `main()` (line 34)

## `rc6/contextual_workflow.py`

Source-bound, read-only direct-request review with explicit host context.

Internal dependencies: `rc6.review`, `rc6.workflow`

- `_inventory(documents, people)` (line 28)
- `context_descriptor(documents, people, *, session, snapshot)` (line 48)
  - Host attests its exact scoped inventory; no context text is inferred.
- `compile_contextual_workflow(packet, documents=(), people=(), *, session, snapshot)` (line 59)
  - Compile the entire supported direct request, or return no wire.
- `verify_contextual_workflow(wire, packet, documents=(), people=(), *, session, snapshot)` (line 143)
  - Re-run the grammar and exact context binding; never accept edited wire.

## `rc6/contextual_workflow_v2.py`

Opt-in bounded contextual workflow review, including negative and temporal scope.

Internal dependencies: `rc6.contextual_workflow`, `rc6.review`

- `_clock(clock, zone)` (line 27)
- `context_descriptor_v2(documents, people, *, session, snapshot, clock, zone)` (line 41)
  - Bind independent host inventory, observation clock and IANA timezone.
- `_relative_time(anchor, tz, hour_minute, day)` (line 49)
- `compile_contextual_workflow_v2(packet, documents=(), people=(), *, session, snapshot, clock=None, zone=None)` (line 62)
  - Whole-source review. No implicit conjunction, clock, identity or permission.
- `verify_contextual_workflow_v2(wire, packet, documents=(), people=(), *, session, snapshot, clock=None, zone=None)` (line 168)
  - Replay using separately supplied host clock and inventory.

## `rc6/fixture_review.py`

CERT58 proposal audit; never substitutes candidate results in RG03.

Source-backed developer proposals and independently approved normative fixtures
are distinct. This module does not issue approval or authorize release.

- `audit(register, source_root, transcript)` (line 16)
- `main()` (line 60)

## `rc6/g1_registry.py`

Pinned textual/lexical inventory, independent from claims of coded rules.

Internal dependencies: `rc6.c5_catalog`

- `source_manifest(directory=DATA)` (line 23)
- `read_tsv(name, directory=DATA)` (line 33)
- `canonical_id(legacy_id)` (line 38)
- `build()` (line 39)
- `root_inventory()` (line 59)
- `summary(rows, roots)` (line 69)

## `rc6/g2_backend.py`

Opt-in pinned Vidyut derivation adapter. Not a clause parser.

Internal dependencies: `rc6.g1_registry`, `rc6.review`

- Class `BackendUnavailable` (line 9)
- Class `Deriver` (line 10)
  - `Deriver.__init__(self)` (line 11)
  - `Deriver.iast(self, s)` (line 22)
  - `Deriver.slp(self, s, encoding)` (line 23)
  - `Deriver.enum(t, key)` (line 30)
  - `Deriver.root(self, r)` (line 35)
  - `Deriver.stem(self, r)` (line 46)
  - `Deriver.input(self, r)` (line 50)
  - `Deriver.derive(self, request)` (line 67)
  - `Deriver.inverse_finite(self, surface, requests, encoding='IAST')` (line 82)
    - Inverse only over caller-declared finite request universe, full traces.

## `rc6/g2_cli.py`

Optional G2 CLI: pinned backend generation, bounded inverse and registry lookup.

Internal dependencies: `rc6.g1_registry`, `rc6.g2_backend`

- `main()` (line 5)

## `rc6/g3_clause.py`

G3: finite generated morphological lattice + lexical dependency search.

Structural readings only; no world grounding, execution, or global Sanskrit
completeness claim. Caller can extend the reviewed lexical profile explicitly.

Internal dependencies: `rc6`, `rc6.g2_backend`, `rc6.native_clause_deriver`, `rc6.panini_case`, `rc6.panini_clause28`, `rc6.panini_compounds27`, `rc6.panini_modality27`, `rc6.panini_pada27`, `rc6.panini_predicate28`, `rc6.panini_primitives`, `rc6.panini_relations`, `rc6.panini_taddhita29`, `rc6.review`, `rc6.sandhi_c4`

- Class `SearchLimit` (line 62)
- Class `Grammar` (line 64)
  - `Grammar.__init__(self, nouns=NOUNS, verbs=VERBS, deriver=None)` (line 65)
  - `Grammar.with_native(cls, binary, **profile)` (line 90)
    - Opt-in exact native morphology; existing G2 path stays unchanged.
  - `Grammar.analyze_typed_relation(self, domain, facts)` (line 94)
    - Explicit semantic premises only; use the selected grammar backend.
  - `Grammar.derive_typed_relation(self, role_facts, case_context, *, stem, stem_kind, gender, number, encoding='IAST')` (line 100)
    - Compose explicit role/case premises with this grammar's morphology.
  - `Grammar._realize_native_context(self, domain, context, finite, *, root_id, number, person, prayoga, sanadi, encoding)` (line 119)
    - Compose the native license and native morphology without a Python fallback.
  - `Grammar.derive_typed_modality(self, context, *, root_id, number, person, prayoga='Kartari', sanadi=(), encoding='IAST')` (line 152)
    - Keep all explicitly licensed alternatives; no context inferred from prose.
  - `Grammar.derive_typed_temporal(self, context, *, root_id, number, person, prayoga='Kartari', sanadi=(), encoding='IAST')` (line 179)
    - Realize explicitly licensed finite forms; ordinary tense branches remain open.
  - `Grammar.analyze_typed_license(self, domain, facts)` (line 218)
    - Explicit native licensing when selected, otherwise CERT28–30 compatibility.
  - `Grammar.analyze_typed_phonology(self, domain, facts)` (line 227)
    - Use the selected backend on explicit phonological premises, no fallback.
  - `Grammar.analyze_typed_context(self, domain, facts)` (line 242)
    - Explicit typed grammar; previous compatibility methods remain unchanged.
  - `Grammar.derive_typed_nonfinite(self, context, *, root_id, sanadi=(), encoding='IAST')` (line 249)
    - Only simple infinitives are sent to morphology. Contextually compounded
  - `Grammar.derive_typed_nominal(self, context, *, stem, stem_kind='basic', encoding='SLP1')` (line 263)
    - Typed nominal licenses, then optional unconditioned morphology.
  - `Grammar.license_typed_extended_grammar(kind, **facts)` (line 284)
    - Bounded explicit grammar operations. No automatic semantic inference.
  - `Grammar.license_typed_recitation(operation, **facts)` (line 293)
  - `Grammar.license_typed_suffix_roles(**facts)` (line 302)
  - `Grammar.license_typed_compound(frame, facts)` (line 306)
  - `Grammar.license_typed_pada(root, **facts)` (line 310)
  - `Grammar._add(self, index, req, analysis)` (line 313)
  - `Grammar._out(self, source, status, reason=None, **kw)` (line 325)
  - `Grammar.analyze(self, source, *, encoding='IAST', participants=None, antecedents=None)` (line 328)
  - `Grammar.analyze_connected(self, source, vocabulary, **context)` (line 382)
    - C4 bounded sandhi inverse -> G3, preserving every path report.
  - `Grammar._binding(i, n, participants, antecedents)` (line 396)
  - `Grammar._assign(self, v, vi, ns, participants, antecedents, neg, question, tick)` (line 403)

## `rc6/g3_cli.py`

Explicit G3 review path, never an authorization or execution interface.

Internal dependencies: `rc6.g2_backend`, `rc6.g3_clause`

- `main()` (line 5)

## `rc6/g4_cli.py`

Explicit G4 contextual review CLI. No execution interface.

Internal dependencies: `rc6.g2_backend`, `rc6.g4_ground`

- `main()` (line 5)

## `rc6/g4_ground.py`

Ground G3 structural candidates in an explicitly scoped identity catalog.
Identity grounding, not factual truth, workflow execution, or authorization.

Internal dependencies: `rc6.g3_clause`, `rc6.review`

- `_n(s)` (line 15)
- `catalog_index(catalog)` (line 16)
- `analyze(source, catalog, *, session, snapshot, encoding='IAST', participants=None, antecedents=None, vocabulary=None, grammar=None)` (line 29)

## `rc6/gap_index33.py`

Index unfinished native obligations without treating source text as evidence.

- `index(source, gaps, fixtures, taxonomy)` (line 6)
  - Join exact source locations and fixture IDs to remaining ledger rows.
- `main()` (line 29)

## `rc6/historical_review.py`

Exact-source review of caller-supplied Vedic inflection hypotheses.

No inverse stem discovery, accent repair, source reannotation, normative
certification, or workflow authorization. Native/Python parity is not an
independent scholarly judgment.

Internal dependencies: `rc6.alankar48`, `rc6.native_backend`, `rc6.review`, `rc6.vedic_inflection82`, `rc6.vedic_inflection83`

- `_token_slp(text, encoding)` (line 28)
- `_boundary(c)` (line 43)
- `_expected(frame)` (line 46)
- `_same(a, b)` (line 58)
- `_native(binary, frame, expected)` (line 65)
- `analyze_historical_token(source, start, end, hypotheses, *, binary, encoding='IAST')` (line 82)
  - Review exact token span using explicit frames; never select a reading.
- `verify_historical_token(report, source, start, end, hypotheses, *, binary, encoding='IAST')` (line 122)
  - Fresh replay against independently supplied source and frames.
- `analyze_historical_document(packet, annotations, *, binary, documents=(), people=(), **context)` (line 127)
  - Keep base document evidence intact, but never forward its wire or authority.
- `verify_historical_document(report, packet, annotations, *, binary, documents=(), people=(), **context)` (line 164)

## `rc6/kashika_cert.py`

Conservative literal bridge for pinned upstream Kashika Rust test fixtures.
No Rust execution, no conversion of constrained semantic requests to unconstrained.
Exact raw SCL output sets are intentionally stricter than upstream filtered sets.

Internal dependencies: `rc6.g2_backend`

- `tokens(s)` (line 8)
- `split(xs, sep=',')` (line 10)
- `stripref(xs)` (line 21)
- `call(xs)` (line 24)
- `literal(xs)` (line 28)
- `array(xs)` (line 31)
- `enum(xs)` (line 35)
- Class `Bridge` (line 46)
  - `Bridge.__init__(self, d)` (line 47)
  - `Bridge.root(self, xs, env, depth=0)` (line 50)
  - `Bridge.stem(self, xs, env, depth=0)` (line 61)
  - `Bridge.request(self, name, args, env)` (line 69)
- `scan(path)` (line 88)
- `run(source, d)` (line 103)
- `main()` (line 142)

## `rc6/kashika_cert3.py`

CERT3 exact-source fixture adapter. Separate from production G2.
Raw and explicitly supported upstream-filter comparisons are both preserved.
No assumed equivalence of an unconditioned and an artha-constrained request.

Internal dependencies: `rc6.g2_backend`, `rc6.kashika_cert`, `rc6.review`

- Class `LiteralDeriver` (line 10)
  - Only explicit literal inputs; no lexical inference or automatic repair.
  - `LiteralDeriver.root(self, r)` (line 12)
  - `LiteralDeriver.stem(self, r)` (line 19)
  - `LiteralDeriver.input(self, r)` (line 25)
- Class `LiteralBridge` (line 33)
  - `LiteralBridge.root(self, xs, env, depth=0)` (line 34)
  - `LiteralBridge.stem(self, xs, env, depth=0)` (line 45)
  - `LiteralBridge.request(self, name, args, env)` (line 57)
- `partial_filter(mode, variants)` (line 61)
- `classify(expected, actual, backend)` (line 71)
- `run(source, d)` (line 76)
- `main()` (line 127)

## `rc6/morphology_c3.py`

RC6-C3 finite productive morphology: closed paradigms and lexical declarations.

Table-based surface realization is distinguished from the narrow rule-level
śap derivation. No full Sanskrit morphology, accent, or sandhi is claimed.

Internal dependencies: `rc6.review`

- `derive_present(root, *, lakara, voice, person, number)` (line 33)
  - Trace only three vetted class-one roots in exactly one tiP cell.
- `_lexicon(declarations)` (line 60)
- `_nominal(lemma, par, case, number)` (line 73)
- `generate_nominal(lemma, case, number, declarations=None)` (line 84)
- `_nom_index(lex)` (line 89)
- `nominal_analyses(surface, declarations=None)` (line 97)
- `_verb_decls(declarations)` (line 101)
- `verb_inventory(declarations=None)` (line 115)
- `verb_analyses(surface, declarations=None)` (line 141)

## `rc6/native_audit32.py`

Replay translated source fixtures against archived native runner.
No test-name inference, result pruning or credit to nonexact outputs.

- `main()` (line 7)

## `rc6/native_audit33.py`

Reproducible incremental native fixture replay with separate ignored strata.

Every coverage credit requires raw exact expected-form sets and identical full
backend reports on two fresh executions. No inferred rule IDs from test names.

Internal dependencies: `rc6.bridge_translate33`, `rc6.native_audit32`

- `run(binary, rows)` (line 11)
  - Run each distinct closed request twice; reject backend schema changes.
- `replay(binary, new, ledger)` (line 32)
  - Keep accepted, mismatching, unsupported and forced results explicit.
- `main()` (line 65)

## `rc6/native_backend.py`

Opt-in exact revision native SCL derivation subprocess, never authorizes actions.

Internal dependencies: `rc6.g1_registry`, `rc6.review`

- Class `NativeBackend` (line 7)
  - `NativeBackend.__init__(self, binary)` (line 8)
  - `NativeBackend.validate(self, r, request)` (line 10)
  - `NativeBackend.derive(self, request)` (line 17)

## `rc6/native_clause_deriver.py`

Opt-in native G3 morphology backend; G2 validation/transliteration retained.
No silent fallback and no weakening of unsupported native requests.

Internal dependencies: `rc6.g2_backend`, `rc6.native_backend`

- `atom(x)` (line 8)
- Class `NativeClauseDeriver` (line 13)
  - `NativeClauseDeriver.__init__(self, binary)` (line 14)
  - `NativeClauseDeriver.slp(self, s, encoding)` (line 19)
  - `NativeClauseDeriver.iast(self, s)` (line 20)
  - `NativeClauseDeriver.root(self, r)` (line 21)
  - `NativeClauseDeriver.analyze_typed_relation(self, domain, facts)` (line 28)
    - Native, explicit-premise operation; never returns an invented surface.
  - `NativeClauseDeriver.analyze_typed_license(self, domain, facts)` (line 38)
    - Native scoped licensing. No silent fallback or surface inference.
  - `NativeClauseDeriver.analyze_typed_phonology(self, domain, facts)` (line 49)
    - Native bounded phonology/recitation; never a free-prose inference.
  - `NativeClauseDeriver.analyze_typed_context(self, domain, facts)` (line 60)
    - Native designation, compound and modality analysis on explicit premises.
  - `NativeClauseDeriver.role_to_cases(self, facts, case_context)` (line 71)
  - `NativeClauseDeriver.derive(self, r)` (line 76)

## `rc6/native_oracle.py`

Finite independent expected-result tables for local native contracts.

Not an independent Sanskrit scholarly oracle; conditions are those of the
declared SCL subset. Positive, negative, overlap and unknown cases retained.

Internal dependencies: `rc6.panini_c5`, `rc6.panini_case`, `rc6.panini_definitions`, `rc6.sandhi_c4`

- `run()` (line 15)

## `rc6/panini_affix30.py`

Explicit contextual affix choices, lexical attestations, and bounded scopes.
All annotations are caller-supplied; no claim of exhaustive interpretations.

Internal dependencies: `rc6.panini_clause28`, `rc6.panini_primitives`, `rc6.panini_recitation29`, `rc6.panini_taddhita29`, `rc6.review`

- `table(ch, pada, s)` (line 10)
- `derive(**f)` (line 142)

## `rc6/panini_c5.py`

Two conservative case operations on explicitly established grammatical premises.

Internal dependencies: `rc6.review`

- `license_special(rule, premises)` (line 5)

## `rc6/panini_case.py`

RC6-C2: finite Pāṇinian case licensing on externally established premises.
No inference of kāraka from a suffix, nor global Aṣṭādhyāyī rule ordering.

Internal dependencies: `rc6.review`

- `_base(status, reason=None)` (line 27)
- `case_model(premises)` (line 31)
  - Build a named scope-resolution model for a closed case fragment.
- `license_cases(premises)` (line 73)
- `verify_case_report(premises, report)` (line 89)
- `generate_nominals(lemma, number, premises, lexicon=None)` (line 92)
  - Compose case licensing with existing finite paradigms; do not overclaim

## `rc6/panini_catalog.py`

Edition-index audit. Rule identifiers alone are not implementation coverage.

Internal dependencies: `rc6.panini_case`, `rc6.panini_definitions`

- `build(edition, old_rows)` (line 20)
- `load()` (line 39)
- `summary(rows)` (line 44)

## `rc6/panini_clause28.py`

CERT28: contextual nonfinite morphology and linked-predicate grammar.

Declared linguistic facts only, not an automatic semantic recognizer. The
licenses are intermediate, not execution authority or full morphology.
SLP1 lexical labels, integer cases, explicit booleans; no rule-id selector.

Internal dependencies: `rc6.panini_primitives`, `rc6.review`

- `_matches(f, conditions)` (line 12)
- `_licenses(op, f, table)` (line 18)
- `_r(n, values, **facts)` (line 29)
- `_n(n, **facts)` (line 30)
- `_obj(n, **facts)` (line 31)
- `_instr(n, **facts)` (line 32)
- `_agent(n, **facts)` (line 33)
- `contextual_affixes(**facts)` (line 87)
- `linked_predicate(**f)` (line 90)
- `suffix_roles(*, affix, root=None, transitive=None, motion=None, beginning=None, root_sense=None, word=None, other_role_rule=None)` (line 110)

## `rc6/panini_cli.py`

Offline C2 structured case, morphological generation, or Sanskrit bridge.

Internal dependencies: `rc6.clause`, `rc6.panini_case`, `rc6.sanskrit_clause`

- `main()` (line 7)

## `rc6/panini_closure31.py`

CERT31: bounded metalinguistic, historical-corpus and derivation-order operations.
Never infers social status, authority, real-world meaning or unattested forms.

Internal dependencies: `rc6.panini_primitives`, `rc6.panini_recitation29`

- `derive(**f)` (line 16)

## `rc6/panini_compounds27.py`

Typed compound licensing and agreement, CERT27. SLP1.
Only bounded, explicitly established lexical/semantic premises. No unrestricted
compound parser, surface derivation or claim of comprehensive normative scope.

Internal dependencies: `rc6.panini_primitives`

- `add(n, frame, kind=TP, optional=True, **conditions)` (line 15)
- `match(conds, f)` (line 60)
- `compound(frame, facts)` (line 68)
- `order(kind, words, *, upasarjana=None, exception=None, ghi=None, locative=None, adjective=None, nistha=None)` (line 105)
- `compound_gender(kind, second, second_gender, *, sense=None, exception=None, register=None)` (line 133)
- `collective(words, *, category, exact_count=False, approximate=False, opposed=False, substance=True)` (line 142)

## `rc6/panini_definitions.py`

Bounded saṃjñā and vacana kernels: explicit grammatical premises only.

- `pada(affix_class)` (line 7)
- `vacana(count, *, ordinary_counting)` (line 11)

## `rc6/panini_inventory.py`

Reference-only coverage census. No new grammar is claimed by importing IDs.

- `ids_from_reference(data)` (line 14)
- `inventory(registry, edition_ids=None)` (line 21)

## `rc6/panini_lexical28.py`

Additional lexical, accent and atidesha operations; constrained non-exhaustive licenses.

Internal dependencies: `rc6.panini_clause28`, `rc6.panini_primitives`

- `derive(**facts)` (line 4)
- `imperative_endings(*, lakara, ending, pada)` (line 22)

## `rc6/panini_meta28.py`

Typed rule-scope, phonological and nominal exceptions.

Internal dependencies: `rc6.panini_primitives`

- `pratyahara(start, marker, *, occurrence=1)` (line 5)
- `phonology(op, **a)` (line 15)
- `designation(op, **a)` (line 39)
- `nominal_retention(**a)` (line 64)

## `rc6/panini_modality27.py`

Bounded tense/mood/affix licensing on declared speech-act premises.
Outputs are grammatical licenses, not factual commitments or action authority.
SLP1 lakara names; "ordinary" means ordinary contextual rules still required.

Internal dependencies: `rc6.panini_primitives`

- `derive(*, sense, particle, time, same_agent, proximity, continuous, limit, unit, explicit_hope, speed, capacity, supposition_verb, later_muhurta, optative_basis, action_failed)` (line 6)

## `rc6/panini_morph30.py`

Bounded Chapter 6 morphology. SLP1; annotations must be supplied,
not inferred. Intermediate forms are not full Sanskrit surface derivations.

Internal dependencies: `rc6.panini_clause28`, `rc6.panini_primitives`, `rc6.panini_recitation29`

- `table(pada, s)` (line 8)
- `_morph(action, f)` (line 133)
- `morph(**f)` (line 178)
- `sound_change(**f)` (line 258)
- `accent(**f)` (line 350)
- `reduplicate(**f)` (line 393)
  - First duplication before abhyasa changes; actual portion and exclusion.

## `rc6/panini_nominal28.py`

Bounded nominal morphology and contextual case exclusions, SLP1.

Internal dependencies: `rc6.panini_primitives`, `rc6.panini_relations`

- `compound_gender(*, members, kind, vedic=False, first_gender=None, ardharca_list=False)` (line 5)
- `anaphoric(*, stem, affix, anaphora, distinct_referent=None)` (line 16)
- `lineage(*, stem, affix, relation, number, gender, same_suffixed_word, base_class=None, school=None, region=None, compound=None, base_affix=None)` (line 24)
- `case_scope(domain, **f)` (line 43)
  - Actual scoped use of earlier relation rule engine plus genitive exceptions.
- `special_morphology(*, root, affix, register, stem=None, ending=None, compound=None, case=None)` (line 61)
- `accent_group(*, first, first_category, next_word, next_vocative, connected)` (line 75)
- `lexical_compound(*, members, meaning, connected)` (line 81)

## `rc6/panini_pada27.py`

Bounded pada licensing over explicit kartari lexical/semantic premises.
Exclusions block only the indicated licensing rule, never assert the opposite pada.

Internal dependencies: `rc6.panini_primitives`

- `pada(root, *, prefix='', sense='', reciprocal=False, reciprocal_word=False, motion=False, injury=False, transitive=None, causative=False, base_pada=None, construction='', benefit=None, conscious=None, prayoga='Kartari')` (line 6)
- `vedic_morphology(stem, *, affix, corpus='', sense='', prefix='', negated=False, verse_final=False)` (line 47)
- `collective_number(category, *, dvandva, repeated=False, never_neuter=False, adjacent_study=False, mixed_gender=False, village=False)` (line 64)

## `rc6/panini_phonology29.py`

CERT29 bounded tripadi operations, SLP1 strings with explicit annotations.

Internal dependencies: `rc6.panini_primitives`, `rc6.panini_recitation29`

- `derive(**f)` (line 89)

## `rc6/panini_predicate28.py`

Tense and nominalization licenses, typed evidence; no factual commitment.

Internal dependencies: `rc6.panini_clause28`, `rc6.panini_primitives`

- `temporal(*, time, particle, not_today, perceived, context, expects_clause=None, recent=False, interrogative=False, later_muhurta=False)` (line 5)
- `participle(**f)` (line 33)
- `_x(n, affixes, **f)` (line 37)
- `nominalize(**f)` (line 53)
- `lexical_nominal(*, root, prefix, sense)` (line 64)

## `rc6/panini_primitives.py`

Bounded executable saṃjñā and metagrammatical operations, SLP1.
All outputs follow from explicit inputs; no surface morphology is invented.

Internal dependencies: `rc6.review`

- `result(op, args, value, rules)` (line 11)
- `derive(op, **a)` (line 16)

## `rc6/panini_recitation29.py`

CERT29 bounded recitation and clausal accent operations.

Accent descriptors are structural (not audio or Vedic recitation authority).
Inputs are explicit SLP1 word and grammatical circumstances; indefinite
contexts preserve unresolved possibilities. No inferential change to facts.

Internal dependencies: `rc6.panini_clause28`, `rc6.panini_primitives`, `rc6.review`

- `table(pada, text)` (line 11)
- `_report(op, facts, branches, pending=(), blocked=())` (line 118)
- `_run(op, facts, rows, realize, extra=None)` (line 123)
- `_valid_word(f)` (line 135)
- `duplicate(**f)` (line 138)
- `accent(**f)` (line 159)
- `pluta(**f)` (line 179)

## `rc6/panini_relations.py`

CERT26 typed semantic derivation.

Rules operate on declared lexical/event premises, not on supplied rule IDs or
guessed senses. These are bounded SCL clause-grammar derivations, NOT native
Rust prakriya traces. Unknown premises cannot be treated as negative ones.

Internal dependencies: `rc6.review`

- Class `Rule` (line 12)
  - `Rule.source(self)` (line 19)
- `rule(rid, domain, results, overrides=(), **conditions)` (line 23)
- `k(n, role, overrides=(), **c)` (line 25)
- `p(n, **c)` (line 26)
- `v(n, cases, overrides=(), **c)` (line 27)
- `_match(r, f)` (line 155)
- `derive(domain, facts)` (line 163)
- `_result(domain, facts, status, values, rules, missing)` (line 197)
- `role_to_cases(facts, case_context)` (line 205)
  - Composition: derive roles, then cases for every role, never collapse

## `rc6/panini_residual30.py`

Typed phonological and grammatical operations, with bounded scope.

Internal dependencies: `rc6.panini_primitives`, `rc6.panini_recitation29`

- `derive(**f)` (line 5)

## `rc6/panini_source_cert.py`

Source-linked rule taxonomy and explicit dependency graph (CERT1).

The referenced dataset is a curated annotation, not independently certified
truth. Never replace G1 sutra text or treat heading interval as rule order.

Internal dependencies: `rc6.g1_registry`, `rc6.review`

- `order(r)` (line 19)
- `read_pinned(directory, name)` (line 20)
- `norm_slp(s)` (line 24)
- `slp(s)` (line 25)
- `audit(directory, prior_ledger)` (line 27)

## `rc6/panini_structure27.py`

Typed nominal concord, accent description and metagrammatical operators.
Bounded semantics on declared premises; no arbitrary Sanskrit interpretation.

Internal dependencies: `rc6.panini_primitives`

- `number(stem, *, count, generic=False, nakshatra=False, vedic=False, pair=None)` (line 5)
- `retention(members, *, same_case, only_gender_diff=False, descent_only=False)` (line 18)
- `concord(stem, gender, number, *, elision, adjective=False, denotes_class=False)` (line 32)
- `accent(*, contour, morae, vedic=False, preceding=None, following=None, continuous=False)` (line 38)
- `metagrammar(op, **a)` (line 49)
- `recitation(*, setting, utterance, original_accent, distant=False, excluded=False, vedic=False)` (line 92)

## `rc6/panini_taddhita29.py`

CERT29 nominal derivation: guarded, nonexhaustive rule licenses.

SLP1, explicit lexical and semantic annotations. The domain is a linguistic
construction, never a supplied rule identifier. A license is not a surface
form or a claim that every applicable exception has been enumerated.

Internal dependencies: `rc6.panini_clause28`, `rc6.review`

- `compile_rows(pada, text)` (line 10)
- `derive(**facts)` (line 308)

## `rc6/panini_vedic28.py`

Bounded Vedic exceptions, deliberately not generalized from nipātana.

Internal dependencies: `rc6.panini_primitives`

- `derive(*, root, stem, affix, corpus, preceding=None, person=None, number=None, pada=None)` (line 4)

## `rc6/plan32.py`

Bounded clarification-to-plan compiler and atomic read-only fixture executor.

Recompute authoritative analysis, never trust externally supplied report/plan.
Receipts choose occurrences; separate host permit binds complete plan + facts.
No network, real email, document mutation or external tool invocation.

Internal dependencies: `rc6.analyzer31`, `rc6.review`

- `compile_plan(packet, documents=(), people=(), *, session, snapshot, receipts=(), trusted_lookup)` (line 14)
- `execute_read_fixture(packet, documents=(), people=(), *, session, snapshot, receipts=(), trusted_lookup, permit, permit_lookup, approval_lookup, clock, contents, run_id, ledger)` (line 70)
  - Atomic read-only execution over host-owned in-memory fixture snapshot.

## `rc6/release_gates.py`

Release acceptance audit, separate from runtime and execution authority.

Consumes a trusted-collector CI transcript, metadata, frozen baseline and
optional hash-checked review packets. Requires externally established reviewer independence and pinned public keys;
does not authorize publication. Missing/stale/malformed evidence fails closed.

Internal dependencies: `rc6.g1_registry`

- `sha(path)` (line 28)
- `read(path)` (line 29)
- `require(value, message)` (line 30)
- `clean_ci(raw)` (line 32)
  - Normalize a GitHub Actions log; keep complete test identities and summaries.
- `parse_ci(transcript)` (line 42)
- `success_step(job, prefix)` (line 78)
- `verify_run(candidate, run, jobs)` (line 81)
- `python_ok(observed, baseline)` (line 90)
- `native_ok(observed, baseline)` (line 93)
- `forced_ok(observed, exits, baseline)` (line 97)
- `check_metrics(metrics, criteria)` (line 102)
- `check_review(packet, gate, candidate, policy_digest, folder)` (line 117)
  - Hash-check named review evidence. Passing metrics never proves authorship
- `canonical(value)` (line 130)
- `load_trust(path, anchor)` (line 132)
  - Anchor supplied independently by the owner, never taken from a packet.
- `verify_review_signatures(packet, gate, reviewers)` (line 144)
- `evaluate(candidate, transcript, run, jobs, review_dir=None, policy_path=POLICY, baseline_path=BASELINE, reviewers=None)` (line 158)
- `audit_initial_ledger(path)` (line 204)
  - Reconcile historical per-ID evidence with the pinned selected edition.
- `main(argv=None)` (line 229)

## `rc6/review.py`

Bounded document-reference clarification. No action or authority API.

- Class `Document` (line 21)
  - Only records accessible to this requester and reviewer are passed in.
- `norm(value)` (line 32)
- `label_safe(value)` (line 36)
- `fingerprint(value)` (line 40)
- `review(source: str, catalog: Iterable[Document], *, session: str, snapshot: str)` (line 45)
  - Propose a reference, not a workflow. Catalog and snapshot come from the host.
- `resolve(source, catalog, *, session, snapshot, receipt, trusted_receipt_lookup)` (line 94)
  - Resolve only through a host-owned requester-confirmation store.

## `rc6/runtime.py`

RC6 additive facade: all RC5 entry points retain identical objects/contracts.

The new document coordinator combines bounded review routes, never substitutes
an incomplete local analysis for a whole-source review, and never executes.

Internal dependencies: `rc5`, `rc5.runtime`, `rc6.alankar44`, `rc6.alankar46`, `rc6.alankar47`, `rc6.alankar48`, `rc6.contextual_workflow`, `rc6.contextual_workflow_v2`, `rc6.historical_review`, `rc6.sandhi_profiles`, `rc6.source_variants`, `rc6.taxonomy`, `rc6.unified_prose`


## `rc6/sandhi_c4.py`

Bounded inverse of a local, citation-or-saṃhitā boundary transducer.
All returned paths have exact forward replay; no lexical completeness claim.

Internal dependencies: `rc6.morphology_c3`, `rc6.review`

- `_boundary(left, right)` (line 19)
  - Each tuple: emitted prefix, pending right suffix, rule IDs, mode.
- `_witness(previous, right, prefix, tail, rules, mode)` (line 40)
- `analyze(source, vocabulary)` (line 42)

## `rc6/sandhi_profiles.py`

CERT72: source-separated external dental + ś sandhi, bounded replay.

A Kāśikā cited-example inventory is not a universal exclusion rule. The
Kaumudī composition is independently modeled at the sound boundary and
verified against every native history, including optional decisions.

Internal dependencies: `rc6.native_backend`, `rc6.source_variants`

- `_in_scope(words)` (line 25)
- `expected_paths(words, profile)` (line 32)
  - Independent finite boundary relation. Does not consult native output.
- `_match(report, expected, *, research)` (line 50)
  - Exact set and every required intermediate state/decision, no truncation.
- `_review(n, words, profile=None)` (line 69)
- `analyze_sandhi_profiles(words, *, binary, profile=None)` (line 106)
  - Return source-specific finite inventories; never infer a source choice.
- `verify_sandhi_profiles(report, *, binary, expected_words, profile=None)` (line 110)
  - Replay with independently supplied input and profile.

## `rc6/sanskrit_clause.py`

Opt-in bridge from inherited controlled Sanskrit reading to C1.
Every candidate is retained as syntax evidence; unbridged alternatives block
a resolved semantic result. No Sanskrit sentence is treated as authorization.

Internal dependencies: `rc6.clause`, `rc6.panini_case`

- `analyze_sanskrit(source, entities, *, session, snapshot)` (line 14)

## `rc6/source_variants.py`

Bounded source-aware native candidate review; raw derivations remain immutable.

This implements source-bound branching and clarification, not independent
classical certification or authority. Exact input scopes are intentionally small.

Internal dependencies: `rc6.native_backend`, `rc6.review`

- `_scope(q)` (line 32)
  - Match the complete request, never an embedded root substring.
- `_codes(v, source='Ashtadhyayi')` (line 45)
- `_native(n, q)` (line 48)
  - A failed or alien result blocks the entire composed review.
- `_branch(label, report, *, variants=None, status='conditional', source=None)` (line 63)
- `_typed(n, q, ctx, label, required, forbidden=(), *, precedes=())` (line 69)
- `_sam(raw)` (line 80)
- `_shyai(n, q)` (line 95)
- `_vid(n, q)` (line 104)
- `_sha(n, q)` (line 108)
- `_review(n, q, context=None, profile=None)` (line 133)
- `analyze_source_variants(request, *, binary, context=None, profile=None)` (line 169)
  - Review source-conditioned paths without mutating native or RC5 interfaces.
- `verify_source_variants(report, *, binary, expected_request, context=None, profile=None)` (line 173)
  - Replay against independently supplied request/context, not report assertions.

## `rc6/taxonomy.py`

Read-only Alankar taxonomy and original rule provenance.

Taxonomy scope is not grammar coverage, normative certification, or a dispatch
table. Historical aliases resolve to original evidence, never execute a rule.

- `_load()` (line 22)
  - Read the pinned originals; refuse missing/duplicate/mismatched records.
- `_entry(i, original, rows)` (line 69)
- `list_alankar_rules(family=None, *, include_secondary=False, kind=None)` (line 72)
  - Return original evidence and one primary family per row.
- `resolve_alankar_rule(identifier)` (line 85)
  - Return every matching record, including historical multi-target labels.
- `taxonomy_summary()` (line 95)
  - Report inventory counts, not a claim of independent grammatical laws.

## `rc6/test_analyzer31.py`

Internal dependencies: `rc6.analyzer31`, `rc6.g2_backend`, `rc6.g3_clause`, `rc6.review`, `rc6.workflow`

- `p(s)` (line 7)
- Class `Analyzer31` (line 8)
  - `Analyzer31.a(self, s, docs=DOCS)` (line 9)
  - `Analyzer31.test_source_preserved(self)` (line 10)
  - `Analyzer31.test_authenticated_selection(self)` (line 19)
  - `Analyzer31.test_unsupported_never_eligible(self)` (line 26)
  - `Analyzer31.test_guard_scope_and_conflict(self)` (line 29)
  - `Analyzer31.test_ready_not_permit(self)` (line 34)
  - `Analyzer31.test_external_context_not_erased(self)` (line 37)
  - `Analyzer31.test_grounded_clause_choices_preserved(self)` (line 42)
  - `Analyzer31.test_missing_not_selection(self)` (line 57)
  - `Analyzer31.test_ambiguity_kept(self)` (line 60)

## `rc6/test_c3.py`

Internal dependencies: `rc6.clause`, `rc6.clause_c3`, `rc6.morphology_c3`, `rc6.review`, `rc6.workflow`, `rc6.workplace`

- Class `C3Tests` (line 18)
  - `C3Tests.test_nominal_examples(self)` (line 19)
  - `C3Tests.test_nominal_full_roundtrip(self)` (line 25)
  - `C3Tests.test_nominal_syncretism_and_custom_declarations(self)` (line 32)
  - `C3Tests.test_thematic_and_passive_cells(self)` (line 37)
  - `C3Tests.test_verb_full_roundtrip(self)` (line 42)
  - `C3Tests.test_verb_declared_not_guessed(self)` (line 46)
  - `C3Tests.test_three_root_serial_derivation(self)` (line 51)
  - `C3Tests.test_tam_remains_in_identity(self)` (line 60)
  - `C3Tests.test_active_passive_voice_not_erased(self)` (line 67)
  - `C3Tests.test_first_and_second_person_grounding(self)` (line 73)
  - `C3Tests.test_imperative_does_not_authorize(self)` (line 79)
  - `C3Tests.test_optative_is_not_hard_obligation(self)` (line 83)
  - `C3Tests.test_relation_state_nonaction(self)` (line 88)
  - `C3Tests.test_no_omitted_or_plural_role(self)` (line 94)
  - `C3Tests.test_send_protected_confirmation_full_tam(self)` (line 97)
  - `C3Tests.test_english_tense_state_move(self)` (line 107)
  - `C3Tests.test_english_fallback_never_broadens(self)` (line 114)
  - `C3Tests.test_workplace_new_route_backwards_compatible(self)` (line 117)
  - `C3Tests.test_sanskrit_homography_and_scope_not_guessed(self)` (line 122)

## `rc6/test_c4.py`

Internal dependencies: `rc6.clause`, `rc6.clause_c3`, `rc6.clause_c4`, `rc6.sandhi_c4`, `rc6.test_c3`

- Class `C4Tests` (line 10)
  - `C4Tests.test_multi_boundary_spaced(self)` (line 11)
  - `C4Tests.test_multi_boundary_fused(self)` (line 18)
  - `C4Tests.test_ambiguous_whole_and_splits(self)` (line 22)
  - `C4Tests.test_inherited_vowel_and_consonant(self)` (line 26)
  - `C4Tests.test_replay_finite_pair_grid(self)` (line 32)
  - `C4Tests.test_no_arbitrary_concatenation_or_visarga_guess(self)` (line 40)
  - `C4Tests.test_limits_fail_closed(self)` (line 43)
  - `C4Tests.test_connected_clause_preserves_tam_polarity(self)` (line 50)
  - `C4Tests.test_no_selection_by_parse_success(self)` (line 56)
  - `C4Tests.test_compound_head_and_external_preserved(self)` (line 61)
  - `C4Tests.test_compound_grounding_required(self)` (line 67)
  - `C4Tests.test_external_compound_grounded(self)` (line 77)
  - `C4Tests.test_group_and_lexical_negative_not_direct_action(self)` (line 82)
  - `C4Tests.test_nonfinite_prior_and_purpose(self)` (line 85)
  - `C4Tests.test_lyap_and_writing(self)` (line 96)
  - `C4Tests.test_nonfinite_missing_evidence_and_unsupported_scope(self)` (line 102)
  - `C4Tests.test_nonfinite_cross_product_and_receipt(self)` (line 106)
  - `C4Tests.test_no_execution_for_any_branch(self)` (line 116)

## `rc6/test_c5.py`

Internal dependencies: `rc6.c5_catalog`, `rc6.clause`, `rc6.clause_c5`, `rc6.panini_c5`, `rc6.review`, `rc6.test_c4`, `rc6.workflow`, `rc6.workplace`

- `leaf(s, lang='en', **opts)` (line 11)
- `node(op, *args)` (line 15)
- Class `C5Tests` (line 16)
  - `C5Tests.test_special_case_truth_table(self)` (line 17)
  - `C5Tests.test_group_scope_and_agreement(self)` (line 26)
  - `C5Tests.test_group_distribution_not_equated(self)` (line 33)
  - `C5Tests.test_two_group_roles_and_pairing(self)` (line 41)
  - `C5Tests.test_group_identity_ambiguity(self)` (line 48)
  - `C5Tests.test_genitive_evidence(self)` (line 53)
  - `C5Tests.test_participle(self)` (line 62)
  - `C5Tests.test_locative_absolute(self)` (line 70)
  - `C5Tests.test_scope_different_ids(self)` (line 75)
  - `C5Tests.test_recursive_tree_and_temporal_direction(self)` (line 83)
  - `C5Tests.test_exhaustive_product_and_evidence_narrowing(self)` (line 90)
  - `C5Tests.test_composition_not_skip_unresolved_child(self)` (line 102)
  - `C5Tests.test_tree_limits_fail_closed(self)` (line 109)
  - `C5Tests.test_logic_rejects_request_as_proposition(self)` (line 118)
  - `C5Tests.test_two_clause_adapter(self)` (line 120)
  - `C5Tests.test_mixed_language_tree(self)` (line 126)
  - `C5Tests.test_protected_tree_confirmation(self)` (line 130)
  - `C5Tests.test_workplace_route(self)` (line 138)
  - `C5Tests.test_catalog_counts(self)` (line 145)
  - `C5Tests.test_no_execution(self)` (line 149)

## `rc6/test_cert1.py`

Internal dependencies: `rc6.g2_backend`, `rc6.panini_source_cert`, `rc6.vedic_probe`

- Class `Cert1Tests` (line 6)
  - `Cert1Tests.setUpClass(cls)` (line 8)
  - `Cert1Tests.test_vedic_explicit_separation(self)` (line 12)
  - `Cert1Tests.test_vedic_witness_replay(self)` (line 16)
  - `Cert1Tests.test_bad_input(self)` (line 21)
  - `Cert1Tests.test_extract_tamper(self)` (line 24)
  - `Cert1Tests.test_numeric_order_not_lexical(self)` (line 28)

## `rc6/test_cert26.py`

CERT26 developer-designed diagnostic witnesses; not independent gold labels.

Internal dependencies: `rc6.g3_clause`, `rc6.panini_primitives`, `rc6.panini_relations`

- `k(rel, **c)` (line 8)
- `p(particle, sense, **c)` (line 10)
- `v(rel, **c)` (line 12)
- `vr(role, **c)` (line 14)
- `cause(**c)` (line 19)
- `kr(**c)` (line 21)
- `particle_case(**c)` (line 23)
- Class `Cert26` (line 148)
  - `Cert26.test_relations(self)` (line 149)
  - `Cert26.test_primitives(self)` (line 164)
  - `Cert26.test_uncertainty(self)` (line 171)
  - `Cert26.tearDownClass(cls)` (line 185)
- Class `Cert26NativeClause` (line 190)
  - `Cert26NativeClause.test_native_clause(self)` (line 191)

## `rc6/test_cert27.py`

Diagnostic specifications, independently stated expected outputs.
Pairs exercise licensed scope versus disqualifying/unknown conditions.

Internal dependencies: `rc6.panini_compounds27`, `rc6.panini_structure27`

- Class `Cert27` (line 16)
  - `Cert27.test_compound(self)` (line 17)
  - `Cert27.test_order_number(self)` (line 66)
  - `Cert27.test_meta_accent(self)` (line 114)
  - `Cert27.tearDownClass(cls)` (line 149)

## `rc6/test_cert27_modality.py`

Internal dependencies: `rc6.g2_backend`, `rc6.g3_clause`, `rc6.panini_modality27`

- Class `Cert27Modality` (line 4)
  - `Cert27Modality.test_licenses(self)` (line 5)
- Class `Cert27Clause` (line 57)
  - `Cert27Clause.test_alternatives_and_unresolved(self)` (line 58)

## `rc6/test_cert27_pada.py`

Internal dependencies: `rc6.panini_pada27`, `rc6.panini_primitives`

- Class `Cert27Pada` (line 4)
  - `Cert27Pada.test_pada(self)` (line 5)

## `rc6/test_cert28.py`

Bounded developer diagnostic evidence; each fixture has a changed/unknown premise.

Internal dependencies: `rc6`, `rc6.g3_clause`

- Class `Cert28` (line 5)
  - `Cert28.check(self, fn, rid, f, expected, change, op=None)` (line 6)
  - `Cert28.test_context(self)` (line 16)
  - `Cert28.test_linked(self)` (line 69)
  - `Cert28.test_vedic(self)` (line 79)
  - `Cert28.test_meta(self)` (line 87)
  - `Cert28.test_nominal(self)` (line 125)
  - `Cert28.test_predicate(self)` (line 143)
- `tearDownModule()` (line 154)
- Class `Lexical28` (line 158)
  - `Lexical28.test_extra(self)` (line 161)
- Class `Clause28` (line 184)
  - `Clause28.test_morphology_bridge(self)` (line 185)
  - `Clause28.test_native_morphology_bridge(self)` (line 189)
  - `Clause28.bridge(self, constructor)` (line 192)

## `rc6/test_cert29.py`

Specification-derived diagnostics; not independent philological adjudication.

Internal dependencies: `rc6`, `rc6.g3_clause`

- `first(c)` (line 5)
- Class `Cert29` (line 6)
  - `Cert29.check(self, fn, rid, f, change, expected=None)` (line 7)
  - `Cert29.test_nominal_table(self)` (line 15)
  - `Cert29.test_dup(self)` (line 20)
  - `Cert29.test_accent(self)` (line 26)
  - `Cert29.test_pluta(self)` (line 31)
  - `Cert29.test_phonology(self)` (line 36)
  - `Cert29.test_concrete_and_precedence(self)` (line 45)
- Class `Clause29` (line 54)
  - `Clause29.bridge(self, constructor)` (line 55)
  - `Clause29.test_compat_nominal_bridge(self)` (line 69)
  - `Clause29.test_native_nominal_bridge(self)` (line 73)
- `tearDownModule()` (line 76)

## `rc6/test_cert30.py`

Developer specification diagnostics, not independent normative certification.

Internal dependencies: `rc6`, `rc6.g3_clause`

- `first(c)` (line 5)
- Class `Cert30` (line 6)
  - `Cert30.check(self, fn, rid, f, change, expected=None)` (line 7)
  - `Cert30.test_morph(self)` (line 15)
  - `Cert30.test_sound(self)` (line 22)
  - `Cert30.test_accent(self)` (line 30)
  - `Cert30.test_redup(self)` (line 34)
  - `Cert30.test_affixes(self)` (line 37)
  - `Cert30.test_grammar_bridge(self)` (line 49)
  - `Cert30.test_scopes(self)` (line 56)
  - `Cert30.test_residual_operations(self)` (line 69)
  - `Cert30.test_interaction(self)` (line 97)
- `tearDownModule()` (line 105)

## `rc6/test_cert31.py`

Internal dependencies: `rc6`, `rc6.g3_clause`

- Class `Cert31` (line 4)
  - `Cert31.check(self, rid, f, negative, expected)` (line 5)
  - `Cert31.test_usage(self)` (line 13)
  - `Cert31.test_historical(self)` (line 21)
  - `Cert31.test_affix(self)` (line 24)
  - `Cert31.test_visibility(self)` (line 29)
  - `Cert31.test_phonology(self)` (line 34)
  - `Cert31.test_bridge(self)` (line 40)
- `tearDownModule()` (line 45)

## `rc6/test_cert33.py`

CERT33 translation and evidence integrity regression tests.

Internal dependencies: `rc6.accent_translate33`, `rc6.bridge_translate33`, `rc6.code_docs33`, `rc6.gap_index33`, `rc6.kashika_cert`, `rc6.native_audit33`

- `t(s)` (line 10)
- Class `Cert33` (line 13)
  - `Cert33.test_nama_and_nested_compound(self)` (line 14)
  - `Cert33.test_qualified_semantics(self)` (line 23)
  - `Cert33.test_reject_surface_constraints_and_unknown_alias(self)` (line 27)
  - `Cert33.test_verified_fixed_gana_closure(self)` (line 34)
  - `Cert33.test_ignored_and_panics_separate(self)` (line 39)
  - `Cert33.test_accent_flag_and_reject_unknown_tester(self)` (line 54)
  - `Cert33.test_native_ledger_strata_and_mismatch(self)` (line 70)
  - `Cert33.test_gap_index_no_false_certification(self)` (line 82)
  - `Cert33.test_documentation_generator_is_deterministic(self)` (line 89)

## `rc6/test_cert36.py`

Native vakya request boundary and compatibility tests (no execution).

Internal dependencies: `rc6.native_backend`

- Class `Cert36NativeSentence` (line 6)
  - `Cert36NativeSentence.setUpClass(cls)` (line 8)
  - `Cert36NativeSentence.request(self, context, words, **kwargs)` (line 10)
  - `Cert36NativeSentence.test_optional_exclusion(self)` (line 15)
  - `Cert36NativeSentence.test_nonmatching_context(self)` (line 20)
  - `Cert36NativeSentence.test_vedic_gate(self)` (line 24)
  - `Cert36NativeSentence.test_recitation_variants(self)` (line 26)
  - `Cert36NativeSentence.test_default_sandhi_unchanged(self)` (line 30)
  - `Cert36NativeSentence.test_unscoped_words_rejected(self)` (line 33)
  - `Cert36NativeSentence.test_typed_repeated_action(self)` (line 36)

## `rc6/test_cert37.py`

CERT37 independent native execution versus prior developer fixtures.
No independent linguistic adjudication is claimed.

Internal dependencies: `rc6.g3_clause`, `rc6.native_backend`, `rc6.native_clause_deriver`, `rc6.panini_relations`, `rc6.test_cert26`

- Class `Cert37` (line 8)
  - `Cert37.test_native_python_profile_parity(self)` (line 9)
  - `Cert37.test_g3_routes_native_roles_and_cases(self)` (line 29)

## `rc6/test_cert38.py`

CERT38 native licensing and G3 routing; developer-profile diagnostics.

Internal dependencies: `rc6.g3_clause`, `rc6.native_clause_deriver`

- Class `Cert38` (line 4)
  - `Cert38.grammar(self)` (line 5)
  - `Cert38.test_native_nominal_and_nonfinite_realization(self)` (line 11)
  - `Cert38.test_native_affix_scope_uncertainty(self)` (line 21)

## `rc6/test_cert39.py`

Native integration tests on explicit phonological facts.

Internal dependencies: `rc6.g3_clause`, `rc6.native_clause_deriver`

- Class `Cert39` (line 4)
  - `Cert39.test_native_phonology_bridge(self)` (line 5)
  - `Cert39.test_pending_rule_and_malformed_request(self)` (line 16)

## `rc6/test_cert41.py`

CERT41 native contextual integration: alternatives, provenance and non-authority.

Internal dependencies: `rc6.g3_clause`, `rc6.native_backend`, `rc6.native_clause_deriver`, `rc6.test_cert27_modality`

- `grammar(deriver)` (line 12)
- Class `Backend` (line 18)
  - `Backend.__init__(self, status, values)` (line 19)
  - `Backend.analyze_typed_context(self, domain, facts)` (line 22)
  - `Backend.derive(self, req)` (line 26)
- Class `NativeComposition` (line 30)
  - `NativeComposition.test_branch_union_and_provenance(self)` (line 31)
  - `NativeComposition.test_provisional_never_dispatches_morphology(self)` (line 41)
  - `NativeComposition.test_missing_and_unsupported_never_fall_back(self)` (line 48)
  - `NativeComposition.test_legacy_optional_flags_only_when_inapplicable(self)` (line 55)
  - `NativeComposition.test_prohibition_unresolved(self)` (line 66)
  - `NativeComposition.test_temporal_licensed_finite(self)` (line 71)
- Class `NativeEndToEnd` (line 79)
  - `NativeEndToEnd.setUp(self)` (line 80)
  - `NativeEndToEnd.test_native_modality(self)` (line 83)
  - `NativeEndToEnd.test_native_temporal_and_unknown(self)` (line 89)
- Class `ContextualNipatanas` (line 104)
  - `ContextualNipatanas.test_semantically_scoped_lexical_stems(self)` (line 105)
- Class `Cert62ExplicitResearchContexts` (line 129)
  - `Cert62ExplicitResearchContexts.setUp(self)` (line 130)
  - `Cert62ExplicitResearchContexts.test_sandhi_profile_is_opt_in_and_fail_closed(self)` (line 134)
  - `Cert62ExplicitResearchContexts.test_worship_context_and_wrong_root(self)` (line 151)
- Class `Cert63ExplicitGrammar` (line 167)
  - `Cert63ExplicitGrammar.setUp(self)` (line 168)
  - `Cert63ExplicitGrammar.test_kshi_contexts_and_precedence(self)` (line 172)
  - `Cert63ExplicitGrammar.test_distributive_karaka_typed_derivation(self)` (line 194)
- Class `Cert64ExplicitGrammar` (line 206)
  - `Cert64ExplicitGrammar.setUp(self)` (line 207)
  - `Cert64ExplicitGrammar.test_causative_scope_and_trace(self)` (line 211)
  - `Cert64ExplicitGrammar.test_caksh_early_substitution(self)` (line 225)
  - `Cert64ExplicitGrammar.test_vid_gain_scope(self)` (line 240)
- Class `Cert65ExplicitMotion` (line 253)
  - `Cert65ExplicitMotion.test_motion_scope_and_wrong_root(self)` (line 254)
- Class `Cert66ExplicitGrammar` (line 274)
  - `Cert66ExplicitGrammar.test_effortless_agent_scope(self)` (line 275)
  - `Cert66ExplicitGrammar.test_reciprocal_jan_scope(self)` (line 289)
- Class `Cert67ConstellationTime` (line 304)
  - `Cert67ConstellationTime.test_explicit_constellation_time(self)` (line 305)

## `rc6/test_cert42.py`

Developer-designed Alankar Rules diagnostics, not independent accuracy evidence.

Internal dependencies: `rc6.alankar42`, `rc6.clause`, `rc6.g3_clause`, `rc6.review`, `rc6.workflow`

- Class `Alankar42` (line 17)
  - `Alankar42.a(self, s, **kw)` (line 18)
  - `Alankar42.test_scope_and_disjunction(self)` (line 19)
  - `Alankar42.test_conditions_and_direction(self)` (line 24)
  - `Alankar42.test_exact_offsets(self)` (line 31)
  - `Alankar42.test_unmarked_relation_and_explicit_premise(self)` (line 39)
  - `Alankar42.test_discourse_markers(self)` (line 48)
  - `Alankar42.test_unresolved_clause_not_dropped(self)` (line 54)
  - `Alankar42.test_unparsed_source_and_bounds(self)` (line 59)
  - `Alankar42.test_ambiguity_product_and_no_truncation(self)` (line 67)
  - `Alankar42.test_reference_scoped_and_provenance(self)` (line 74)
  - `Alankar42.test_english_do_support(self)` (line 88)
  - `Alankar42.test_conflict_is_question_not_fact(self)` (line 97)
  - `Alankar42.test_receipt_binding(self)` (line 101)
  - `Alankar42.test_document_compatibility_workflow(self)` (line 109)
- Class `NativeParagraph42` (line 121)
  - `NativeParagraph42.test_native_g3_g4_composition(self)` (line 122)

## `rc6/test_cert43.py`

CERT43 constructed regression cases; not independent translation accuracy.

Internal dependencies: `rc6.alankar42`, `rc6.alankar43`, `rc6.clause`, `rc6.test_cert42`

- Class `Alankar43` (line 10)
  - `Alankar43.a(self, s, **kw)` (line 11)
  - `Alankar43.c(self, s, **kw)` (line 12)
  - `Alankar43.tree(self, s)` (line 13)
  - `Alankar43.test_plain_quantifier(self)` (line 14)
  - `Alankar43.test_mixed_scope(self)` (line 22)
  - `Alankar43.test_negative_quantifier(self)` (line 26)
  - `Alankar43.test_passive(self)` (line 36)
  - `Alankar43.test_quantified_passive(self)` (line 43)
  - `Alankar43.test_negation_scope(self)` (line 45)
  - `Alankar43.test_grouping(self)` (line 52)
  - `Alankar43.test_nested_offsets(self)` (line 58)
  - `Alankar43.test_unsupported_no_wire(self)` (line 66)
  - `Alankar43.test_bound(self)` (line 69)
  - `Alankar43.test_context(self)` (line 73)
  - `Alankar43.test_receipt_replay(self)` (line 76)
  - `Alankar43.test_wire_tampering(self)` (line 85)
  - `Alankar43.test_workflow_boundary(self)` (line 94)
  - `Alankar43.test_compatibility(self)` (line 99)
  - `Alankar43.test_source_preserved(self)` (line 103)
  - `Alankar43.test_non_execution(self)` (line 106)

## `rc6/test_cert44.py`

Compatibility and lossless integration tests; developer-designed diagnostics.

Internal dependencies: `rc5`, `rc5.e436_semantics`, `rc5.test_e421_compute`, `rc5.test_e428_operations`, `rc5.test_integrated`, `rc6`, `rc6.alankar44`, `rc6.test_cert42`

- `plain(s)` (line 16)
- Class `Cert44` (line 17)
  - `Cert44.test_exports(self)` (line 18)
  - `Cert44.test_legacy_composition(self)` (line 22)
  - `Cert44.test_extended(self)` (line 36)
  - `Cert44.test_hybrid(self)` (line 43)
  - `Cert44.test_context(self)` (line 49)
  - `Cert44.test_workflow(self)` (line 52)
  - `Cert44.test_cross_profile(self)` (line 56)
  - `Cert44.test_native_operation(self)` (line 63)
  - `Cert44.test_missing_permission(self)` (line 69)
  - `Cert44.test_signed_dialogue(self)` (line 73)
  - `Cert44.test_tamper(self)` (line 88)
  - `Cert44.test_arbitrary_unicode_lossless(self)` (line 96)
  - `Cert44.test_registry(self)` (line 101)

## `rc6/test_cert45.py`

Taxonomy completeness, backward compatibility and documentation checks.

Internal dependencies: `rc5`, `rc6`, `rc6.code_docs33`

- `module(name)` (line 9)
- Class `Cert45` (line 14)
  - `Cert45.test_partition(self)` (line 15)
  - `Cert45.test_all_aliases(self)` (line 25)
  - `Cert45.test_original_fields(self)` (line 32)
  - `Cert45.test_family_filters(self)` (line 37)
  - `Cert45.test_classical_boundary(self)` (line 44)
  - `Cert45.test_validation(self)` (line 51)
  - `Cert45.test_reproducibility(self)` (line 56)
  - `Cert45.test_api_reference(self)` (line 59)
  - `Cert45.test_runtime_identity(self)` (line 62)
  - `Cert45.test_architecture_links(self)` (line 67)

## `rc6/test_cert46.py`

Developer-designed construction tests, not independent language adjudication.

Internal dependencies: `rc6`, `rc6.alankar46`, `rc6.clause`, `rc6.test_cert42`

- Class `Cert46` (line 10)
  - `Cert46.a(self, s, **kw)` (line 11)
  - `Cert46.c(self, s, **kw)` (line 12)
  - `Cert46.tree(self, s)` (line 13)
  - `Cert46.test_productive_complement(self)` (line 17)
  - `Cert46.test_nested_complement(self)` (line 26)
  - `Cert46.test_subject_relative(self)` (line 30)
  - `Cert46.test_object_relative(self)` (line 34)
  - `Cert46.test_relative_ambiguous_identity_not_crossed(self)` (line 39)
  - `Cert46.test_subordinate_direction(self)` (line 45)
  - `Cert46.test_grouped_nested_precedence(self)` (line 52)
  - `Cert46.test_mixed_nested(self)` (line 58)
  - `Cert46.test_disjunction(self)` (line 62)
  - `Cert46.test_quantifier_scope_preserved(self)` (line 66)
  - `Cert46.test_unsupported_exception_and_attachment(self)` (line 69)
  - `Cert46.test_missing_catalog_and_invalid_language(self)` (line 79)
  - `Cert46.test_bounds(self)` (line 83)
  - `Cert46.test_replay_and_non_execution(self)` (line 86)
  - `Cert46.test_runtime_and_unified_boundary(self)` (line 93)
  - `Cert46.test_inventory(self)` (line 99)
  - `Cert46.test_rule_extension(self)` (line 106)

## `rc6/test_cert47.py`

Developer-designed CERT47 diagnostics; no independent linguistic adjudication.

Internal dependencies: `rc6`, `rc6.alankar47`, `rc6.clause`, `rc6.test_c4`, `rc6.test_cert42`

- Class `Cert47` (line 20)
  - `Cert47.sa(self, s, **kw)` (line 21)
  - `Cert47.en(self, s, **kw)` (line 22)
  - `Cert47.one(self, r)` (line 23)
  - `Cert47.test_relative_subject_productive(self)` (line 25)
  - `Cert47.test_relative_object_syncretism(self)` (line 38)
  - `Cert47.test_relative_cross_case(self)` (line 44)
  - `Cert47.test_relative_active_passive(self)` (line 51)
  - `Cert47.test_relative_no_silent_quantification(self)` (line 56)
  - `Cert47.test_relative_word_order(self)` (line 62)
  - `Cert47.test_relative_negative_controls(self)` (line 65)
  - `Cert47.test_relative_gender_syncretism_requires_evidence(self)` (line 72)
  - `Cert47.test_relative_binder_collision(self)` (line 75)
  - `Cert47.test_iti_productive(self)` (line 77)
  - `Cert47.test_direct_quote(self)` (line 88)
  - `Cert47.test_nested_iti(self)` (line 94)
  - `Cert47.test_iti_exception(self)` (line 100)
  - `Cert47.test_subordinates(self)` (line 107)
  - `Cert47.test_subordinate_nesting_and_abstention(self)` (line 114)
  - `Cert47.test_sa_nonfinite_prior_purpose_and_scope(self)` (line 121)
  - `Cert47.test_sa_nonfinite_exception(self)` (line 131)
  - `Cert47.test_en_restrictive_person(self)` (line 136)
  - `Cert47.test_en_restrictive_document(self)` (line 143)
  - `Cert47.test_en_restrictive_exception(self)` (line 149)
  - `Cert47.test_nonfinite_control_productive(self)` (line 156)
  - `Cert47.test_control_exception(self)` (line 164)
  - `Cert47.test_control_nested(self)` (line 169)
  - `Cert47.test_ellipsis_inherits_exact_object(self)` (line 174)
  - `Cert47.test_ellipsis_negative_controls(self)` (line 181)
  - `Cert47.test_explicit_coreference(self)` (line 185)
  - `Cert47.test_coreference_explicit_evidence_required(self)` (line 196)
  - `Cert47.test_cross_projection(self)` (line 200)
  - `Cert47.test_cross_conditional_projection(self)` (line 206)
  - `Cert47.test_cross_projection_abstains(self)` (line 210)
  - `Cert47.test_source_and_wire_replay(self)` (line 216)
  - `Cert47.test_candidate_and_depth_limits(self)` (line 225)
  - `Cert47.test_runtime_integration(self)` (line 230)
  - `Cert47.test_inventory_and_taxonomy(self)` (line 236)

## `rc6/test_cert48.py`

Integration and interaction diagnostics, not independent Sanskrit judgments.

Internal dependencies: `rc5.test_integrated`, `rc6`, `rc6.alankar48`, `rc6.clause`, `rc6.clause_c4`, `rc6.clause_c5`, `rc6.test_c4`, `rc6.test_cert47`

- `paired(a, b=RIGHT, x='yadi', y='tarhi')` (line 19)
- `opts(s, leaf, **kw)` (line 20)
- `packet(s, language='sanskrit', context=None)` (line 22)
- Class `Cert48` (line 24)
  - `Cert48.c(self, s, **kw)` (line 25)
  - `Cert48.one(self, r)` (line 26)
  - `Cert48.test_connected_paired(self)` (line 29)
  - `Cert48.test_group_distribution(self)` (line 38)
  - `Cert48.test_group_no_inference(self)` (line 45)
  - `Cert48.test_group_agreement(self)` (line 49)
  - `Cert48.test_genitive_scope(self)` (line 52)
  - `Cert48.test_compound_in_subordinate(self)` (line 58)
  - `Cert48.test_participle_in_subordinate(self)` (line 63)
  - `Cert48.test_locative_absolute_unresolved(self)` (line 66)
  - `Cert48.test_nonfinite_interactions(self)` (line 69)
  - `Cert48.test_nested_cross_profile(self)` (line 74)
  - `Cert48.test_quote_embedded(self)` (line 83)
  - `Cert48.test_relative_force_propagates(self)` (line 87)
  - `Cert48.test_ambiguity_product(self)` (line 91)
  - `Cert48.test_sandhi_no_parse_success_selection(self)` (line 95)
  - `Cert48.test_no_omission_or_directive_operand(self)` (line 99)
  - `Cert48.test_bounds(self)` (line 102)
  - `Cert48.test_option_offsets(self)` (line 107)
  - `Cert48.test_precedence(self)` (line 111)
  - `Cert48.test_leaf_exact_inherited_meaning(self)` (line 114)
  - `Cert48.test_replay(self)` (line 118)
  - `Cert48.test_review_only(self)` (line 127)
  - `Cert48.test_document_route_composed(self)` (line 131)
  - `Cert48.test_document_route_E2(self)` (line 138)
  - `Cert48.test_document_prior_route_preserved(self)` (line 142)
  - `Cert48.test_document_context_and_competing_profile(self)` (line 147)
  - `Cert48.test_document_hybrid_legacy_preserved(self)` (line 153)
  - `Cert48.test_document_ambiguous_E3_not_promoted(self)` (line 158)
  - `Cert48.test_two_option_scopes_distinct(self)` (line 162)
  - `Cert48.test_profile_interaction_grid(self)` (line 169)
  - `Cert48.test_runtime_exports_and_no_new_rules(self)` (line 187)

## `rc6/test_cert71.py`

CERT71 source review invariants, independent of optional native executable.

Internal dependencies: `rc5`, `rc6`, `rc6.native_backend`, `rc6.review`, `rc6.source_variants`

- `v(surface, *rules)` (line 10)
- `report(q, vs)` (line 13)
- `branchset(r, label)` (line 16)
- Class `SourceReview` (line 19)
  - `SourceReview.setUp(self)` (line 20)
  - `SourceReview.derive(self, q)` (line 27)
  - `SourceReview.test_source_scope_exact(self)` (line 42)
  - `SourceReview.test_sam_partition(self)` (line 45)
  - `SourceReview.test_sam_explicit(self)` (line 52)
  - `SourceReview.test_sam_missing_dp(self)` (line 58)
  - `SourceReview.test_sam_missing_option(self)` (line 62)
  - `SourceReview.test_shyai_disease(self)` (line 66)
  - `SourceReview.test_shyai_prefixed_contact_not_promoted(self)` (line 72)
  - `SourceReview.test_shyai_precedence(self)` (line 75)
  - `SourceReview.test_vid_union_and_legacy(self)` (line 79)
  - `SourceReview.test_vid_commentary_provenance(self)` (line 85)
  - `SourceReview.test_sha_profiles(self)` (line 89)
  - `SourceReview.test_sha_missing_source_form(self)` (line 95)
  - `SourceReview.test_bad_native_envelope(self)` (line 98)
  - `SourceReview.test_tampered_candidate(self)` (line 102)
  - `SourceReview.test_no_escalation(self)` (line 106)
  - `SourceReview.test_invalid_context_and_wrong_profile(self)` (line 110)
  - `SourceReview.test_public_exports(self)` (line 114)

## `rc6/test_cert72.py`

Source-profile separation, exact path and negative controls.

Internal dependencies: `rc5`, `rc6`, `rc6.native_backend`, `rc6.review`, `rc6.sandhi_profiles`

- `report(q)` (line 10)
- `surfaces(vs)` (line 22)
- Class `Profiles` (line 23)
  - `Profiles.setUp(self)` (line 24)
  - `Profiles.test_independent_model_exact(self)` (line 26)
  - `Profiles.test_two_profiles_union(self)` (line 29)
  - `Profiles.test_explicit_selection_preserves_other(self)` (line 36)
  - `Profiles.test_no_overgeneralized_kasika(self)` (line 43)
  - `Profiles.test_productive_kaumudi(self)` (line 46)
  - `Profiles.test_scope_guards(self)` (line 49)
  - `Profiles.mutate(self, action)` (line 53)
  - `Profiles.test_missing_variant(self)` (line 62)
  - `Profiles.test_duplicate_variant(self)` (line 63)
  - `Profiles.test_state_disagreement(self)` (line 64)
  - `Profiles.test_precedence(self)` (line 65)
  - `Profiles.test_decision_disagreement(self)` (line 66)
  - `Profiles.test_source_disagreement(self)` (line 67)
  - `Profiles.test_research_report_missing_third(self)` (line 68)
  - `Profiles.test_no_authority(self)` (line 72)
  - `Profiles.test_legacy_api_identity(self)` (line 75)

## `rc6/test_cert84.py`

Additive release transcript contracts; not a waiver of historical test gates.

Internal dependencies: `rc6`, `rc6.test_release_gates`

- `add_suite(text, name, fail=False)` (line 7)
- `job_with(*names)` (line 12)
- Class `AdditiveGateTests` (line 17)
  - `AdditiveGateTests.test_legacy(self)` (line 18)
  - `AdditiveGateTests.test_known_additive(self)` (line 19)
  - `AdditiveGateTests.test_extra_failed(self)` (line 22)
  - `AdditiveGateTests.test_extra_pass(self)` (line 25)
  - `AdditiveGateTests.test_missing_suite(self)` (line 28)
  - `AdditiveGateTests.test_unreported_suite(self)` (line 30)
  - `AdditiveGateTests.test_duplicate(self)` (line 32)
  - `AdditiveGateTests.test_order(self)` (line 34)
  - `AdditiveGateTests.test_unknown_identity(self)` (line 36)
  - `AdditiveGateTests.test_historical_ignore_limit(self)` (line 39)
  - `AdditiveGateTests.test_forced_not_waived(self)` (line 42)
  - `AdditiveGateTests.test_all_declared_suites(self)` (line 44)

## `rc6/test_cert86.py`

Source binding, parity enforcement and non-authorization diagnostics.

Internal dependencies: `rc6`, `rc6.test_cert48`, `rc6.vedic_inflection82`

- `native(args, **kwargs)` (line 15)
- Class `HistoricalReview` (line 23)
  - `HistoricalReview.setUp(self)` (line 24)
  - `HistoricalReview.r(self, s='pacāti.', frames=None, **kw)` (line 27)
  - `HistoricalReview.test_IAST_SLp(self)` (line 29)
  - `HistoricalReview.test_nonfinite(self)` (line 33)
  - `HistoricalReview.test_ambiguity(self)` (line 37)
  - `HistoricalReview.test_nonmatching_retained(self)` (line 43)
  - `HistoricalReview.test_no_repair(self)` (line 47)
  - `HistoricalReview.test_partial_token(self)` (line 51)
  - `HistoricalReview.test_bad_frame_prevents_all_calls(self)` (line 53)
  - `HistoricalReview.test_duplicate(self)` (line 57)
  - `HistoricalReview.test_native_mismatch(self)` (line 59)
  - `HistoricalReview.test_replay_and_tamper(self)` (line 71)
  - `HistoricalReview.test_document(self)` (line 79)
  - `HistoricalReview.test_document_overlap(self)` (line 88)
  - `HistoricalReview.test_document_propagates_bad_token(self)` (line 93)
  - `HistoricalReview.test_preexisting_wire_never_forwarded(self)` (line 98)

## `rc6/test_cert87.py`

Positive, negative, interaction, and precedence tests for exact helper expansion.

Internal dependencies: `rc6.bridge_translate87`, `rc6.kashika_cert`

- `tx(file='kashika_3_1.rs', **bindings)` (line 6)
- `req(t, s)` (line 8)
- Class `Cert87` (line 10)
  - `Cert87.test_nominal_suffixes(self)` (line 11)
  - `Cert87.test_desiderative_closure(self)` (line 14)
  - `Cert87.test_causative_not_desiderative(self)` (line 20)
  - `Cert87.test_nested_sanadi_order(self)` (line 23)
  - `Cert87.test_nama_closure_none(self)` (line 26)
  - `Cert87.test_nama_closure_kamyac(self)` (line 29)
  - `Cert87.test_unreviewed_closure_rejected(self)` (line 32)
  - `Cert87.test_shadowed_helper_rejected(self)` (line 35)
  - `Cert87.test_required_surface_never_dropped(self)` (line 37)
  - `Cert87.test_explicit_artha_retained(self)` (line 42)
  - `Cert87.test_compound_label_ignored_only_by_helper(self)` (line 45)
  - `Cert87.test_hi_scoped(self)` (line 50)
  - `Cert87.test_perfect_forwarding(self)` (line 55)
  - `Cert87.test_vibhakti_upapada(self)` (line 60)

## `rc6/test_cert88.py`

Explicit constraint translation and safety diagnostics.

Internal dependencies: `rc6.bridge_translate87`, `rc6.bridge_translate88`, `rc6.kashika_cert`

- `tx(file='kashika_2_1.rs', **bindings)` (line 6)
- Class `Cert88` (line 8)
  - `Cert88.test_krdanta(self)` (line 9)
  - `Cert88.test_legacy_rejects(self)` (line 13)
  - `Cert88.test_kta(self)` (line 15)
  - `Cert88.test_upapada(self)` (line 18)
  - `Cert88.test_taddhita(self)` (line 21)
  - `Cert88.test_chain(self)` (line 24)
  - `Cert88.test_stri_artha(self)` (line 27)
  - `Cert88.test_exact_source_pin_not_target(self)` (line 30)
  - `Cert88.test_nonliteral_pin(self)` (line 35)
  - `Cert88.test_double_pin(self)` (line 38)
  - `Cert88.test_unsupported_base_pin(self)` (line 40)
  - `Cert88.test_shadowed_constructor(self)` (line 42)
  - `Cert88.test_label_distinct_from_constraint(self)` (line 44)
  - `Cert88.test_fixture_inventory_no_target_conversion(self)` (line 48)
  - `Cert88.test_filter_not_expected_dependent(self)` (line 56)

## `rc6/test_cert94.py`

Unified gateway controls; developer-designed, not independent accuracy tests.

Internal dependencies: `rc5`, `rc5.test_integrated`, `rc6`, `rc6.test_cert48`

- `packet(source, context=None)` (line 10)
- Class `Cert94` (line 13)
  - `Cert94.test_inherited_api_identity(self)` (line 14)
  - `Cert94.test_native_full_no_callback(self)` (line 17)
  - `Cert94.test_new_bounded_whole_source(self)` (line 24)
  - `Cert94.test_exact_fallback_transport(self)` (line 32)
  - `Cert94.test_conflicting_meaning_not_promoted(self)` (line 44)
  - `Cert94.test_failed_verification_fallback(self)` (line 50)
  - `Cert94.test_optional_analyzer_failure(self)` (line 55)
  - `Cert94.test_backend_failure(self)` (line 62)

## `rc6/test_cert95.py`

Frozen developer evaluation plus adversarial context and routing controls.

Internal dependencies: `rc5`, `rc6`, `rc6.alankar48`, `rc6.contextual_workflow`, `rc6.review`, `rc6.workflow`

- `fixture()` (line 18)
- `packet(source, ds, ps)` (line 24)
- `roles(step)` (line 28)
- `replay()` (line 32)
- Class `Cert95` (line 64)
  - `Cert95.setUp(self)` (line 65)
  - `Cert95.compile(self, p=None, ds=None, ps=None, **kw)` (line 68)
  - `Cert95.test_frozen_evaluation(self)` (line 72)
  - `Cert95.test_context_mutation_not_compiled(self)` (line 76)
  - `Cert95.test_wire_integrity(self)` (line 84)
  - `Cert95.test_role_and_scope(self)` (line 93)
  - `Cert95.test_ambiguity_propagation(self)` (line 102)
  - `Cert95.test_no_alias_can_swallow_structure(self)` (line 108)
  - `Cert95.test_verifier_failure_exact_fallback(self)` (line 112)
  - `Cert95.test_competing_profile_no_promotion(self)` (line 118)
  - `Cert95.test_inventory_validation(self)` (line 125)
  - `Cert95.test_unrestricted_untouched(self)` (line 128)
  - `Cert95.test_api_identity(self)` (line 134)

## `rc6/test_cert96.py`

Frozen controls plus scope, time and context adversarial regression.

Internal dependencies: `rc5`, `rc6`, `rc6.test_cert95`

- `setup()` (line 14)
- `packet(s, ds, ps, opts)` (line 19)
- `replay()` (line 22)
- Class `Cert96` (line 59)
  - `Cert96.setUp(self)` (line 60)
  - `Cert96.compile(self, s, **change)` (line 62)
  - `Cert96.test_frozen(self)` (line 65)
  - `Cert96.test_nested_guard_scopes(self)` (line 68)
  - `Cert96.test_relative_clock_and_dst(self)` (line 75)
  - `Cert96.test_conflict_and_order(self)` (line 83)
  - `Cert96.test_explicit_reference(self)` (line 89)
  - `Cert96.test_host_clock_required_and_context_tamper(self)` (line 93)
  - `Cert96.test_supported_old_context(self)` (line 103)
  - `Cert96.test_gateway_wire_verification_failure(self)` (line 106)
  - `Cert96.test_same_rc5_api(self)` (line 112)

## `rc6/test_certification.py`

Internal dependencies: `rc6.certification`, `rc6.g2_backend`, `rc6.native_oracle`

- Class `CertificationTest` (line 5)
  - `CertificationTest.setUpClass(cls)` (line 7)
  - `CertificationTest.test_exact_trace(self)` (line 14)
  - `CertificationTest.test_tamper(self)` (line 15)
  - `CertificationTest.test_native_oracle(self)` (line 19)
  - `CertificationTest.test_no_automatic_full_certification(self)` (line 21)
  - `CertificationTest.test_forged_oracle_rejected(self)` (line 25)
  - `CertificationTest.test_unknown_witness_rejected(self)` (line 28)

## `rc6/test_clause.py`

Internal dependencies: `rc6.clause`, `rc6.review`, `rc6.workflow`, `rc6.workplace`

- `frame(predicate, roles, **kwargs)` (line 15)
- Class `ClauseTests` (line 20)
  - `ClauseTests.test_action(self)` (line 21)
  - `ClauseTests.test_states_and_relations(self)` (line 25)
  - `ClauseTests.test_modal_negation(self)` (line 30)
  - `ClauseTests.test_all_roles(self)` (line 33)
  - `ClauseTests.test_send_is_ambiguous(self)` (line 40)
  - `ClauseTests.test_unresolved_reference_and_wrong_type(self)` (line 44)
  - `ClauseTests.test_untrusted_context(self)` (line 47)
  - `ClauseTests.test_quantifier_order_and_types(self)` (line 49)
  - `ClauseTests.test_time_and_guard(self)` (line 57)
  - `ClauseTests.test_fallback_negative_cases(self)` (line 63)
  - `ClauseTests.test_closed_fields(self)` (line 66)
  - `ClauseTests.test_order_invariance_and_receipt_binding(self)` (line 70)
  - `ClauseTests.test_exhaustive_cartesian_product(self)` (line 84)
  - `ClauseTests.test_resource_limit_never_truncates(self)` (line 95)
  - `ClauseTests.test_input_mutation_cannot_change_resolved_meaning(self)` (line 100)
  - `ClauseTests.test_scl_iast_role_tagged_roundtrip(self)` (line 105)
  - `ClauseTests.test_workplace_integration(self)` (line 113)

## `rc6/test_fixture_review.py`

Internal dependencies: `rc6.fixture_review`

- Class `FixtureReviewTests` (line 7)
  - `FixtureReviewTests.setUp(self)` (line 8)
  - `FixtureReviewTests.test_pass_never_grants_approval(self)` (line 22)
  - `FixtureReviewTests.test_missing_and_conflicting_results_fail(self)` (line 27)
  - `FixtureReviewTests.test_mutated_frozen_source_rejected(self)` (line 30)
  - `FixtureReviewTests.test_duplicate_and_fabricated_approval_rejected(self)` (line 34)

## `rc6/test_g1_g2.py`

Internal dependencies: `rc6.g1_registry`, `rc6.g2_backend`, `rc6.review`

- Class `G1Test` (line 6)
  - `G1Test.test_textual_crosswalk(self)` (line 7)
  - `G1Test.test_no_false_implementation_promotions(self)` (line 14)
  - `G1Test.test_byte_pinning_and_tamper(self)` (line 19)
  - `G1Test.test_root_inventory(self)` (line 25)
  - `G1Test.test_ancillary_inventory(self)` (line 31)
- Class `G2Test` (line 34)
  - `G2Test.setUpClass(cls)` (line 36)
  - `G2Test.verb(self, root='01.0381', lak='Lat', **kw)` (line 39)
  - `G2Test.nominal(self, stem='rājan', case='Prathama', n='Eka', **kw)` (line 41)
  - `G2Test.forms(self, q)` (line 43)
  - `G2Test.test_imported_engine_and_catalog(self)` (line 47)
  - `G2Test.test_verbal_gap_forms(self)` (line 51)
  - `G2Test.test_nominal_pronoun_gap_forms(self)` (line 54)
  - `G2Test.test_prefix_and_derivation(self)` (line 57)
  - `G2Test.test_trace_is_external_and_source_linked(self)` (line 62)
  - `G2Test.test_finite_inverse_retains_syncretism(self)` (line 69)
  - `G2Test.test_inverse_does_not_ignore_bad_request(self)` (line 74)
  - `G2Test.test_optional_variants_preserved(self)` (line 78)
  - `G2Test.test_fail_closed(self)` (line 83)
  - `G2Test.test_devanagari_input(self)` (line 86)

## `rc6/test_g3.py`

Internal dependencies: `rc6.g2_backend`, `rc6.g3_clause`

- Class `G3Test` (line 4)
  - `G3Test.setUpClass(cls)` (line 6)
  - `G3Test.parse(self, s, **kw)` (line 9)
  - `G3Test.one(self, s, **kw)` (line 13)
  - `G3Test.test_generated_index_and_replay(self)` (line 16)
  - `G3Test.test_word_order_all_permutations(self)` (line 24)
  - `G3Test.test_lexical_frames(self)` (line 28)
  - `G3Test.test_non_action(self)` (line 31)
  - `G3Test.test_tam(self)` (line 34)
  - `G3Test.test_ktavatu_agreement(self)` (line 37)
  - `G3Test.test_case_witnesses(self)` (line 40)
  - `G3Test.test_number_negative_and_positive(self)` (line 43)
  - `G3Test.test_pronoun_not_guessed(self)` (line 47)
  - `G3Test.test_ellipsis_and_passive(self)` (line 50)
  - `G3Test.test_adjective_and_genitive(self)` (line 55)
  - `G3Test.test_morphology_does_not_fix_force(self)` (line 61)
  - `G3Test.test_script(self)` (line 64)
  - `G3Test.test_connected(self)` (line 67)
  - `G3Test.test_negative_controls(self)` (line 71)
  - `G3Test.test_bounds(self)` (line 74)
  - `G3Test.test_extend_nominal_profile(self)` (line 76)
  - `G3Test.test_explicit_lexical_ambiguity(self)` (line 81)

## `rc6/test_g4.py`

Internal dependencies: `rc6.g2_backend`, `rc6.g3_clause`, `rc6.g4_ground`

- `e(id, kind, alias, members=None)` (line 5)
- Class `G4Test` (line 7)
  - `G4Test.setUpClass(cls)` (line 9)
  - `G4Test.analyze(self, s, cat=C, **kw)` (line 12)
  - `G4Test.test_grounded(self)` (line 16)
  - `G4Test.test_type_and_alias_ambiguity(self)` (line 20)
  - `G4Test.test_missing_does_not_erase(self)` (line 23)
  - `G4Test.test_pronoun(self)` (line 27)
  - `G4Test.test_speaker(self)` (line 31)
  - `G4Test.test_group(self)` (line 33)
  - `G4Test.test_genitive_ambiguity_not_dropped(self)` (line 37)
  - `G4Test.test_send_and_modality(self)` (line 41)
  - `G4Test.test_invalid_group(self)` (line 44)
  - `G4Test.test_non_document_patient(self)` (line 46)
  - `G4Test.test_structural_rejection(self)` (line 48)

## `rc6/test_kashika_cert.py`

Internal dependencies: `rc6.g2_backend`, `rc6.kashika_cert`

- Class `KashikaBridgeTests` (line 5)
  - `KashikaBridgeTests.setUpClass(cls)` (line 7)
  - `KashikaBridgeTests.parse(self, s, env=None)` (line 8)
  - `KashikaBridgeTests.test_plain_tip(self)` (line 11)
  - `KashikaBridgeTests.test_sanadi(self)` (line 15)
  - `KashikaBridgeTests.test_nominal(self)` (line 18)
  - `KashikaBridgeTests.test_semantic_not_weakened(self)` (line 21)
  - `KashikaBridgeTests.test_nonliteral_root_rejected(self)` (line 23)
  - `KashikaBridgeTests.test_comments_and_ignore(self)` (line 25)
  - `KashikaBridgeTests.test_nonliteral_expected(self)` (line 29)
  - `KashikaBridgeTests.test_passive(self)` (line 31)

## `rc6/test_kashika_cert3.py`

Internal dependencies: `rc6.kashika_cert`, `rc6.kashika_cert3`

- Class `Cert3Tests` (line 4)
  - `Cert3Tests.setUpClass(cls)` (line 6)
  - `Cert3Tests.parse(self, s)` (line 7)
  - `Cert3Tests.test_explicit_root(self)` (line 9)
  - `Cert3Tests.test_explicit_antargana(self)` (line 13)
  - `Cert3Tests.test_nested_taddhita(self)` (line 16)
  - `Cert3Tests.test_no_semantic_weakening(self)` (line 20)
  - `Cert3Tests.test_filter_exactly_surface_conditions(self)` (line 22)
  - `Cert3Tests.test_unsupported_not_pass(self)` (line 27)
  - `Cert3Tests.test_rule_choice_is_not_dropped(self)` (line 29)

## `rc6/test_native_backend.py`

Internal dependencies: `rc6.native_backend`

- Class `NativeTests` (line 4)
  - `NativeTests.setUpClass(cls)` (line 6)
  - `NativeTests.check(self, r, expected)` (line 7)
  - `NativeTests.test_verb(self)` (line 13)
  - `NativeTests.test_artha(self)` (line 15)
  - `NativeTests.test_artha_negative(self)` (line 17)
  - `NativeTests.test_upapada(self)` (line 19)
  - `NativeTests.test_compound(self)` (line 21)
  - `NativeTests.test_sandhi(self)` (line 23)
  - `NativeTests.test_stri(self)` (line 25)
  - `NativeTests.test_avyaya_explicit_slots(self)` (line 27)
  - `NativeTests.test_vakya(self)` (line 29)
  - `NativeTests.test_invalid_constraint_not_weakened(self)` (line 31)
  - `NativeTests.test_closed_fields(self)` (line 34)

## `rc6/test_panini_case.py`

Internal dependencies: `rc6.clause`, `rc6.panini_case`, `rc6.panini_catalog`, `rc6.panini_definitions`, `rc6.sanskrit_clause`

- `p(role, expressed, goal=None, route=None, nominal=None)` (line 9)
- Class `C2Tests` (line 16)
  - `C2Tests.test_definition_pada(self)` (line 17)
  - `C2Tests.test_definition_vacana(self)` (line 21)
  - `C2Tests.test_six_unexpressed_karakas(self)` (line 27)
  - `C2Tests.test_anabhihita_never_assigns_to_expressed_role(self)` (line 33)
  - `C2Tests.test_bounded_nominative(self)` (line 37)
  - `C2Tests.test_motion_exception_keeps_both_cases(self)` (line 41)
  - `C2Tests.test_motion_route_exclusion(self)` (line 47)
  - `C2Tests.test_missing_premise_does_not_commit(self)` (line 51)
  - `C2Tests.test_out_of_domain_and_contradictory(self)` (line 55)
  - `C2Tests.test_certificate_replay_and_tamper(self)` (line 58)
  - `C2Tests.test_morphology_composition(self)` (line 63)
  - `C2Tests.test_unknown_lemma_is_not_guessed(self)` (line 68)
  - `C2Tests.test_active_passive_read_preserve_same_projection(self)` (line 70)
  - `C2Tests.test_sanskrit_send_retains_lexical_and_reference_ambiguity(self)` (line 78)
  - `C2Tests.test_bridge_does_not_erase_omitted_roles_or_mood(self)` (line 83)
  - `C2Tests.test_bridge_does_not_invent_entity(self)` (line 87)
  - `C2Tests.test_catalog_distinguishes_index_from_coverage(self)` (line 90)
  - `C2Tests.test_closed_premise_grid(self)` (line 99)

## `rc6/test_panini_inventory.py`

Internal dependencies: `rc6.panini_inventory`

- Class `Inventory` (line 6)
  - `Inventory.test_frozen_registry_classes(self)` (line 7)
  - `Inventory.test_hypothetical_reference_is_not_encoded_coverage(self)` (line 13)
  - `Inventory.test_rejects_duplicate_reference_numbers(self)` (line 19)

## `rc6/test_plan32.py`

Internal dependencies: `rc6.analyzer31`, `rc6.plan32`, `rc6.review`, `rc6.workflow`

- `packet(s)` (line 9)
- `none(*a)` (line 10)
- Class `Plan32` (line 11)
  - `Plan32.p(self, s, docs=D[:1], **kw)` (line 12)
  - `Plan32.test_exact_plan(self)` (line 13)
  - `Plan32.test_confirmation_to_plan(self)` (line 18)
  - `Plan32.test_restriction_and_unsupported(self)` (line 25)
  - `Plan32.test_read_fixture(self)` (line 30)
  - `Plan32.test_approval_and_time(self)` (line 40)
  - `Plan32.test_explicit_reference_and_independence(self)` (line 50)
  - `Plan32.test_explicit_local_guard(self)` (line 57)

## `rc6/test_release_gates.py`

Release-gate mechanism tests, using synthetic signed packets, no actual approval.

Internal dependencies: `rc6`, `rc6.g1_registry`

- `transcript(close=False, missing=False, skip=False)` (line 9)
- `ci()` (line 24)
- `status(r)` (line 28)
- `keys()` (line 29)
- `packet(root, gate, priv, change=None)` (line 34)
- Class `ReleaseGates` (line 48)
  - `ReleaseGates.ev(self, t=None, **kw)` (line 49)
  - `ReleaseGates.test_baseline_identities(self)` (line 51)
  - `ReleaseGates.test_deleted_python_test(self)` (line 56)
  - `ReleaseGates.test_skipped_test(self)` (line 58)
  - `ReleaseGates.test_missing_result(self)` (line 60)
  - `ReleaseGates.test_duplicate_test(self)` (line 63)
  - `ReleaseGates.test_forced_green_counts_not_enough(self)` (line 66)
  - `ReleaseGates.test_forced_timeout(self)` (line 68)
  - `ReleaseGates.test_native_count_drop(self)` (line 71)
  - `ReleaseGates.test_stale_run(self)` (line 74)
  - `ReleaseGates.test_wrong_run_job(self)` (line 77)
  - `ReleaseGates.test_missing_ci_step(self)` (line 80)
  - `ReleaseGates.test_hash_and_signature(self)` (line 83)
  - `ReleaseGates.test_bad_signature(self)` (line 91)
  - `ReleaseGates.test_failed_metrics_even_signed(self)` (line 97)
  - `ReleaseGates.test_wrong_candidate_packet(self)` (line 101)
  - `ReleaseGates.test_dependency_cannot_be_bypassed(self)` (line 106)
  - `ReleaseGates.test_distinct_independent_roles(self)` (line 110)
  - `ReleaseGates.test_anchored_trust(self)` (line 115)
  - `ReleaseGates.test_synthetic_all_gates_and_no_publication(self)` (line 120)
  - `ReleaseGates.test_counts_not_boolean(self)` (line 128)
  - `ReleaseGates.test_initial_ledger_exact_and_duplicate(self)` (line 130)
  - `ReleaseGates.test_clean_ci(self)` (line 146)

## `rc6/test_review.py`

Internal dependencies: `rc6.review`

- Class `DocumentReview` (line 7)
  - `DocumentReview.setUp(self)` (line 8)
  - `DocumentReview.run_review(self, source=None, docs=None)` (line 17)
  - `DocumentReview.test_ambiguous_version_date(self)` (line 23)
  - `DocumentReview.test_feature_collision(self)` (line 30)
  - `DocumentReview.test_unique_version_is_not_confirmation(self)` (line 33)
  - `DocumentReview.test_no_evidence_match(self)` (line 37)
  - `DocumentReview.test_no_broadening(self)` (line 41)
  - `DocumentReview.test_duplicate_records_and_nonunique_labels(self)` (line 47)
  - `DocumentReview.test_question_id_order_independent(self)` (line 52)
  - `DocumentReview.test_receipt_binds_session_snapshot_exact_source_and_catalog(self)` (line 55)
  - `DocumentReview.test_unknown_choice_cannot_resolve(self)` (line 71)

## `rc6/test_workflow.py`

Internal dependencies: `rc6.review`, `rc6.workflow`, `rc6.workplace`

- Class `Workflow` (line 12)
  - `Workflow.analyze(self, text, documents=DOCS, people=PEOPLE)` (line 13)
  - `Workflow.test_sentence_deadline_binds_to_delivery(self)` (line 16)
  - `Workflow.test_paragraph_preserves_guard_and_order(self)` (line 28)
  - `Workflow.test_unavailable_evidence(self)` (line 41)
  - `Workflow.test_ambiguous_grounding_never_chooses(self)` (line 46)
  - `Workflow.test_negative_inputs_are_not_silently_truncated(self)` (line 53)
  - `Workflow.test_workplace_entry_point(self)` (line 69)
  - `Workflow.test_shared_approval_applies_to_both_and_keeps_time_scope(self)` (line 76)
  - `Workflow.test_negative_constraint_is_represented_not_executed(self)` (line 87)
  - `Workflow.test_positive_and_negative_send_require_clarification(self)` (line 95)
  - `Workflow.test_never_guess_shared_scope_or_antecedent(self)` (line 101)

## `rc6/test_workplace.py`

Internal dependencies: `rc5.runtime`, `rc6.review`, `rc6.workplace`

- Class `WorkplaceIntegration` (line 8)
  - `WorkplaceIntegration.test_raw_prose_kept_and_ambiguous_reference_protected(self)` (line 9)
  - `WorkplaceIntegration.test_unsupported_prose_keeps_exact_report(self)` (line 18)
  - `WorkplaceIntegration.test_distinguishes_two_versions_with_same_feature(self)` (line 24)

## `rc6/unified_prose.py`

Additive English routing: verified bounded review or lossless RC5 fallback.

Internal dependencies: `rc5.runtime`, `rc6.alankar48`, `rc6.contextual_workflow`, `rc6.contextual_workflow_v2`, `rc6.workplace`

- `analyze_unified_prose(packet, documents=(), people=(), *, session='review', snapshot='current', entities=(), clock=None, zone=None)` (line 12)
  - Review all four levels where supported; never infer missing host facts.
- `interpret_unified_prose(packet, ordinary_backend, documents=(), people=(), *, session='review', snapshot='current', entities=(), public_context=None, clock=None, zone=None)` (line 81)
  - New whole review or original RC5 callback contract, always read-only.

## `rc6/vedic_inflection82.py`

Research-only, productive Vedic personal-ending transducer.

The input is a *preselected* tense stem. This is not a root-to-stem
deriver or a Sanskrit accent engine. Neither a supplied stem nor a generated
surface is an authorized corpus reannotation. All alternatives are explicit.
Whitney Sanskrit Grammar §§543–550, 558–563, 830, 836, 906.

- Class `Request` (line 58)
- `_validate(q)` (line 68)
- `_join(q, ending)` (line 90)
- `generate(q)` (line 105)
- `segment_native(surface, person, number)` (line 149)
  - Reverse only the licensed regular suffix table, preserving all parses.
- `generate_nonfinite(stem, construction)` (line 172)
  - Two explicitly bounded historical formations; no finite cell inferred.

## `rc6/vedic_inflection83.py`

CERT83 opt-in historical ending and prefix alternatives.
Not a root-to-stem deriver. CERT82 behavior is intentionally unchanged.

Internal dependencies: `rc6.vedic_inflection82`

- `prefix_stem(prefix, stem)` (line 11)
- `extra_generate(q)` (line 26)
  - Three additional narrowly typed paradigms (Whitney §§547,549,550,
- `generate_prefixed(q, prefix=None)` (line 63)

## `rc6/vedic_probe.py`

Opt-in experimental Vedic derivation probe; never a classical fallback.

Internal dependencies: `rc6.g2_backend`, `rc6.review`

- Class `VedicProbe` (line 6)
  - `VedicProbe.__init__(self, deriver=None)` (line 7)
  - `VedicProbe.input(self, q)` (line 10)
  - `VedicProbe.variant(self, r)` (line 15)
  - `VedicProbe.derive(self, q)` (line 18)
  - `VedicProbe.verify(self, c)` (line 26)

## `rc6/workflow.py`

Whole-request analysis for a bounded English workflow grammar, never execution.

Internal dependencies: `rc6.review`

- Class `Person` (line 27)
- `analyze(source, documents, people, *, session, snapshot)` (line 34)
  - Ground complete parses in a trusted, requester-scoped host snapshot.

## `rc6/workflow_cli.py`

Offline review via python -m rc6.workflow_cli; no effect endpoints.

Internal dependencies: `rc6.review`, `rc6.workflow`, `rc6.workplace`

- `main()` (line 10)

## `rc6/workplace.py`

Opt-in, read-only review facade for unmodified workplace prose.

Internal dependencies: `rc5.runtime`, `rc6.clause`, `rc6.clause_c3`, `rc6.clause_c5`, `rc6.review`, `rc6.workflow`

- `analyze_workplace(packet, documents, *, session, snapshot, people=())` (line 10)
  - Maintain native precedence and preserve the RC5 fallback report exactly.

