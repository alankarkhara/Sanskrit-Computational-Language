# Existing RC5 profile documentation — source compilation

Historical protocol statements and proposed rules remain as originally written; use later profile limitations and readiness document.


---

# Source: rc5/AMBIGUITY_PROTOCOL.md

# RC5 ambiguity research protocol (development draft)

## Evidence and scope
The executable ambiguity_benchmark exercises two interacting ambiguity axes in one controlled workflow family across twelve dates and all four intended answers. It calls the inherited native RC4 dialogue, checks intended scope, trigger, read timestamp, unique surviving meaning and dialogue replay. The 240 follow-on structured-state handoffs are explicitly separate from native engine integration: required facts are supplied by the benchmark and are not authenticated by the prototype. No live effects. No independent sample or comparator claim. The candidate counts describe engine-enumerated meanings, not the number of all linguistically possible interpretations.

## Preregister before independent evaluation
Collect 24 consented, non-sensitive pilot instructions, with author-confirmed intent, allowed contextual evidence, acceptable hold conditions, and expected operations/roles/objects/time precision. Suggested pilot quotas: 8 clear, 8 resolvable, 8 genuinely unresolved/unsupported; adjust before collecting and record the choice. Freeze a different held-out corpus before tuning; use independent authors/workflow families, not paraphrases split across train and test. Suggested held-out target 120 or more, with sample size refined using pilot paired discordance and a prespecified practical effect. Do not treat a date or name substitution as an independent observation. Preserve raw input, source/consent record, segmentation and intent labels; hash frozen manifests. Real cases and reviewers are currently absent. No filled independent scores.

## Benchmark matrix and endpoints
| Track | Required cases | Primary measure |
|---|---|---|
| Clause grammar | role, attachment, agreement, negation, modality, sandhi segmentation | gold retention and justified exclusion; same segmentation for comparison |
| Paragraph | reference identity, condition/exception, deadline scope, cardinality, success vs order, cross-sentence scope | correct usable plan and wrong plan rates |
| Temporal | date only, time only, time zone, DST, conflicts | exact precision preservation; no invented anchors |
| Dialogue | clear, answerable, unanswerable, conflicting evidence | detection recall/precision, appropriate holds, unnecessary questions |
| Handoff | changed object/version, scope, ordered review list, missing/unrelated facts | stale reuse, needless reasking, inappropriate holds |
| Computation | missing operand, units, precision, permission denied | correct calculation, appropriate question versus denial |
| Authority/replay | changed plan, grant, actor, object, certificate tampering | review/execution separation, replay rejection; trace is not external truth |
| Coverage | unsupported input, malformed native representations, omitted actions | explicit unsupported/failed outcome, no silent drop |

For each case distinguish ruled-out reading (with premise/rule), surviving readings, default (unconfirmed), author-confirmed intent and unsupported. Candidate reduction = 1 - final/initial only for cases with a valid nonempty initial enumerated set; report gold-retention and false-unique rate beside it. Never count an empty set, unsupported input or wrong singleton as ambiguity successfully resolved. Record candidate counts before and after each answer and number of questions. Entropy is not inferred from candidate counts without a distribution. Record exact source spans, semantic slots, evidence and decision trace. Compare syntax-driven exclusion before clarification separately from answer-driven reduction. Review-only singleton does not imply usable plan.

## Comparison protocol
Four arms: RC4, RC5, plain text, equivalent typed JSON. Same source, segmentation where applicable, facts, model/version, available clarification answers, maximum question budget and downstream validator. Use the same semantic inventory in JSON; no intentional weakening. Preserve all observations including unsupported, failures and holds; missing observations are not evaluated, not successes. Use neutral randomized output IDs, independent reviewers blinded to labels where feasible, record disagreements and adjudication, freeze scoring rubric. Native syntax may reveal the arm; disclose residual unblinding. Compare correct usable and wrong plan rates on all cases, separately report missed actions, appropriate/inappropriate holds, unnecessary questions, unsupported and failed representation; report stale reuse and needless reasking on eligible cases. Report paired differences with uncertainty (cluster bootstrap by independent instruction family or paired exact test for binary endpoints); no significance inference from replicated dates. Measure question burden and time as secondary endpoints. Prespecify primary endpoints and multiple-comparison treatment. Report negative findings. Do not claim improvement without held-out evidence.

## Proposed release gates (not achieved by this file)
All inherited regressions and full RC4 gate pass with pinned dependencies; certificate and CLI replay compatible; no live effects; all deterministic critical safety/meaning-preservation regressions pass. Independent comparative claim requires held-out reduction in wrong plans with no unacceptable decline in correct usable plans, plus transparent hold and burden results. Set numerical practical margins before held-out collection. A negative or inconclusive result is reportable but does not justify a reduction claim.

## Reproduce
`python -B -m rc5.ambiguity_benchmark --output rc5/ambiguity_results.json`
`python -B -m unittest rc5.test_rc5 -v`
`python -B -m rc5.score rc5/pilot_cases.json rc5/pilot_observations.json`
See original RC4 language contract and clause interpretation guide for bounded rule/reference distinctions. This protocol adds no Pāṇinian implementations.


---

# Source: rc5/COMPARATIVE_PROTOCOL.md

# Comparative validation protocol (draft; not preregistered)

## Executed component contrast
Run `python -B -m rc5.comparative_development`. All 60 synthetic handoff cases (12 dates × five changes) are reported for each arm. RC4 is its original dialogue replay, which binds answers to the translation/menu, not external object evidence; this is not the full RC4 snapshot/plan/approval path. RC5 is its evidence-dependent handoff adapter. Both receive the same source, answer and available fictional snapshots; RC4 dialogue has no snapshot parameter. The RC4 rejection is mapped to reask for this diagnostic only. Acceptance is not authorization or actual execution. The correct decision is defined by the RC5 dependency policy; it is not independently annotated. These are repeated development examples, not independent samples. Plan metrics remain not evaluated. Plain text and typed JSON remain not evaluated.

## Independent experiment (not yet conducted)
Recruit 24 permission-cleared non-sensitive instructions: suggested eight clear, eight resolvable ambiguous, eight requiring hold. Authors confirm intended actions, identities, ordering, timing precision, scope, preconditions, and whether a usable plan is possible. Retain permission evidence separately; use pseudonymous case IDs. Collect distinct held-out instructions, grouped by author and template to avoid leakage. Freeze exact inputs, context, author-confirmed gold, permitted answers, validators, arm settings and scoring criteria before tuning. Hash the frozen manifest; keep gold inaccessible to evaluated agents. Pilot data must not be reported as held-out. Proposed sample size for held-out to be determined from pilot, not fixed retrospectively.

Four arms: RC4, RC5, plain text, equivalent typed JSON. Same underlying agent model/version, initial input, evidence, clarification budget, scripted author answers, downstream semantic/authority validator, execution prohibition, and compute budget. JSON may express all SCL semantic fields including evidence dependencies, not just a shallow command envelope. Plain text may explicitly state them too. Preserve raw transcripts and failures. Randomize presentation, remove system labels where feasible, score normalized semantic outputs with two independent reviewers, adjudicate disagreement before unlocking labels. Report reviewer agreement and any format-based unblinding. No live actions. A missing input question is not a permission denial; a flagged default is not author confirmation.

Report every case for every arm using `python -B -m rc5.score CASES OBSERVATIONS`. One primary outcome per case (including not_evaluated); separately record reuse decision on eligible cases. Wrong plan includes missed actions in the scorer. Do not report a completed rate when rows are unobserved. Record candidate sets only where actually enumerated, checking gold retention and false resolution. Compare paired outcomes and uncertainty at independent author/template cluster level; do not treat permutations as independent. Do not claim superiority without held-out support; separate usable-plan and wrong-plan rates and question burden. This draft still requires external author/reviewer recruitment, frozen held-out data and matched agent runners.

## External runner implementation
`rc5.trial.freeze(cases, settings)` produces a hash-bound manifest. Settings contain `commands` (one trusted local subprocess argv list per arm), `question_budget`, optional `timeout_seconds` and `blind_seed`. Each adapter reads JSON from stdin: source, context, transcript, execution_allowed=false, question_budget. It returns JSON with authorized=false, executed=false, and either kind=question plus question_id or kind=final plus semantic_output object. Author answers are keyed by question_id; unavailable answers are null. The runner records all arms, including timeouts and invalid responses. Run `python -B -m rc5.trial MANIFEST OUTPUT_DIRECTORY`. Share only review_packets.json with reviewers, alongside appropriate case gold separately; keep private_raw and private_key private. `adjudicate` scores adjudicated ratings by token; independent reviewer agreement and shared semantic validation still require implementation. Adapters must be trusted and externally sandboxed; the review-only flags do not enforce OS isolation. No actual model adapters or independent cases are available in this environment. Tests use transport stubs, not semantic comparisons. The freeze hash detects accidental modification, not malicious replacement or proof of preregistration. Arm-specific output wording may unblind reviewers. Same model/compute budget must be enforced by adapter configuration outside this runner.


---

# Source: rc5/E11_PROTOCOL.md

# E1.1 corrective development experiment
Preserve E1 unchanged. E1's 20 case-arm chains all failed at the first hop; 25/120 actual calls were made. E1.1 retests the five existing synthetic clauses, not held-out data. Two worked examples use distinct clauses. The first-hop sender sees only its own format. A common named-field receiver response avoids requiring every arm to generate compact feature digits. All arms use the same reference projection and semantic checks. Prose is screened for obvious code/array contamination, not parsed by an independent grammar. The named projection uses IAST labels, with no feature codes. It is validated by the same finite semantic engine for all arms. No live actions.

Free generation: sender + receiver per hop, up to 120 calls. Controlled: a shared deterministic source compiler and equivalent renderers for all four arms, followed by independent model reception; the next hop renders the RECEIVED meaning, never the original gold. Up to 60 calls. This is a controlled reception experiment, not an end-to-end natural-language understanding test. RC4 generation refuses nonunique surface round trips rather than selecting an interpretation. Gold is scorer-only. Two modes must be reported separately. Both use the E1 model revision by default, greedy generation, batch 1, maximum 384 output tokens (E1 used 192). Prompt and receiver changes mean comparisons to E1 are descriptive rather than causal ablations. The runtime reports actual input/generated lengths and wall time including tokenization/decoding; no setup time. Count all cases, even early stops, plus matched completed chains as a secondary cost analysis. Null on these unique clauses is an inappropriate hold. Any wrong hop prevents a correct chain. No independent reviewer or real pilot yet. No guided decoding implemented: evaluate separately using matched constraints, not RC5-only assistance. Larger-model comparison is optional and separately labeled. No superiority claim until appropriate independent comparison.

Commands (GPU Colab, install transformers==4.57.3 and accelerate first):
python -B -m rc5.e11 --mode free --output e11-free.json
python -B -m rc5.e11 --mode controlled --output e11-controlled.json
python -B -m unittest rc5.test_e11 rc5.test_model_transport_trial rc5.test_trial rc5.test_rc5 rc5.test_context_review -q

Local tests are transport fixtures, not model calls. No full RC4 gate or inherited suite rerun in this cycle. Original 753 RC4 files compared byte-for-byte with the attached release archive; zero changed. No publication.


---

# Source: rc5/E12_PROTOCOL.md

# E1.2 — matched bidirectional codec assistance

Private development only. Preserve E1 and E1.1. Run `python -B -m unittest rc5.test_e12 -v` and `python -B -m rc5.e12 --output e12_actual.json` on a GPU with transformers 4.57.3 and accelerate installed. Model Qwen/Qwen2.5-3B-Instruct revision aa8e72537993ba99e69dfaafa59ed015b17504d1, greedy, 384 output tokens, three hops. Five existing synthetic clauses, four arms, at most 60 calls. No tools or execution.

At each hop the shared source/current IR is encoded and deterministically decoded, including a deliberately restricted controlled-prose codec. All arms receive identical model-facing named semantic JSON for an identical IR; this is a transport isolation experiment, not a comparison of native model comprehension. The receiver reconstructs the record, and its validated output becomes the next hop's IR. Gold is used only by the scorer. Identical prompts with deterministic generation should yield identical outputs across arms; differences are not evidence of inherent format intelligence. The model reconstruction is a deliberately simple copying task, not independent intent understanding. Compare wire bytes, codec times, complete token accounting and per-case outcomes. Keep failures and early stops in denominator. No claim that fewer wire bytes implies fewer model tokens. E1.1 free and assisted results are separate, not overwritten. Fresh held-out workflow cases, matched constrained generation, stronger models and independent review remain pending.

Fixture outputs are not inference results. Existing 31 unit methods passed locally; inherited RC4 suite not rerun in this cycle.


---

# Source: rc5/E13_PROTOCOL.md

# E1.3 — morphology-aware five-arm transport control
Private synthetic development, not held-out validation. No execution authorization.

The five E1.2 source cases and original semantic oracles are reused without modification. Compare controlled prose, compact typed JSON, RC4 inflection, RC5 explicit S5, and RC5 M5.1 adaptive morphology. All arms deterministically encode/decode the same current record, then give Qwen the same named JSON representation without an arm label. Each validated response becomes the next record; the gold oracle is only used by the scorer. Failed and missed hops remain in the denominator. Maximum 75 calls (5 cases × 5 arms × 3 hops). Same pinned model as E1.2. This isolates transport, not interpretation of arbitrary prose or native syntax by models.

M5.1 uses the existing RC4 inflection engine with exact unique recompile verification; it falls back to explicit semantics when the inflected surface is ambiguous or not smaller. The new arm reuses the existing codec, not new grammatical rules. The five cases all select inflection. The prior morphology suite tests ambiguous/fallback and extended constructions separately; these are not part of the five-arm GPU manifest. Extended constructions, sandhi, compounds, and workflows need separately matched comparators before model trials.

Local reproduction: `python -B -m unittest rc5.test_e13 -v`; all development tests: `python -B -m unittest discover -s rc5 -p 'test_*.py' -q`. Use the pinned RC4 tzdata wheel where required. `e13_fixture.json` is an identity-echo fixture; its timings are not inference measurements and token counts are null. Actual: `python -B -m rc5.e13 --output e13_actual.json`. Output must not exist beforehand. Keep original E1/E1.1/E1.2 results unchanged. The notebook records the runtime and exports the raw output. Wire bytes exclude framing, codebook distribution, signatures and certificates. Report model tokens and codec time separately. Identical model-facing inputs imply no expected model-token advantage; observed latency differences need repeated measurements. Report all attempted cases, not only matched successes.

E2 remains a 140-case synthetic component suite; a matched four-arm ambiguity trial with clarification access and semantically equivalent JSON validators remains unfinished. Do not represent the E13 codec control as E2 ambiguity evidence or independent evaluation. No publication or release certification.


---

# Source: rc5/E210_E211_PROTOCOL.md

# RC5 E2.7b / E2.10 / E2.11 private development addendum

**Status:** additive, private research development. Not a certified release. No live authorization or execution. No new model inference in the local experiments. The preceding 909-file E2.7–E2.9 snapshot and all original RC4 files remain unchanged. The historical E2.7 results remain 205/207, including the two original discrepancies; no historical expected labels were edited.

## E2.7b: generated nominal features and interacting extensions

`e210_morphology.py` introduces opt-in G5.1. It uses the inherited finite nominal inflection engine and explicitly admitted noun lexicon (plus the already admitted legacy address lemma bāla); the underlying active-present predicate frames remain unchanged. All singular, dual and plural address forms are generated from admitted paradigms, with all matching vocative analyses retained. A single adjective lexeme nava/navā is generated in the three inherited regular gender profiles. The bounded segmentation convention admits at most one comma-marked nominal address, one adjacent postposed saha/vinā phrase and one free adjective. The adjective may attach to any compatible nominal head, including the address or participant. It does not infer identity, actual speaker or authority. This is not unrestricted Sanskrit, general compound parsing, arbitrary lexical derivation or a new implementation of complete Aṣṭādhyāyī sūtras.

21 fully specified authored canonical candidate-set checks pass, including deva, devau, devāḥ, ambiguous sīte, interacting modifier/accompaniment, and a modifier compatible with both a dual address and dual agent. The new oracle for vane explicitly preserves locative singular and accusative dual motion-goal candidates; this is a new documented grammatical expectation, not a rewrite of C6. The earlier C5 unsupported result reflects the previous fixed address table. These are syntactic probes, not independent linguistic adjudication or human-confirmed natural instructions. G5.1 source-replay reconstructs the *entire* report and candidate set; it cannot use an ambiguous source as a uniquely selected meaning. 16 admitted reports round trip exactly; unsupported cases remain visible. The new G5.1 report and witness policy are tested separately, not substituted into historical E2.6 decisions in E2.11.

## E2.10: minimal sufficient verified guard-truth evidence

For a normalized formal guard G, let V be the observed exact Boolean facts and recorded outcomes. Evaluate G in the inherited Strong Kleene semantics, where unknown is not false. If G(V) is definite, enumerate all inclusion-minimal subsets W of V for which G(W)=G(V), treating omitted facts as unknown. For a definite Strong Kleene result, extending the information state with compatible assignments preserves that result. This is sufficiency for the bounded formal condition, not causality or general human intent. Enumeration is bounded to ten distinct referenced identities; complexity and unsupported predicates fail closed. Repeated complementary literals can remain unknown under Strong Kleene even when classical bivalent completions agree; no general tautology prover is claimed.

The explicit confirmation scope `confirmed_verified_guard_truth_only` is required. A signed record contains the original question, confirmed Boolean answer, run and plan versions, normalized guard, original observed evidence and all inclusion-minimal witness sets. The receiver verifies the trusted key and current anchor and recomputes the witness certificate. Reuse is permitted only if at least one originally sufficient witness remains unchanged and verifies the same truth. A new witness cannot silently replace an original one. If original evidence is lost or current truth is unknown, hold; otherwise invalidate and ask when no original sufficient witness remains. Changed question or guard requires reconfirmation. Generic human clarifications still use conservative E2.9 or the earlier evidence-bound dialogue mechanism; this new policy is not automatically applied to arbitrary answers or authorization. Production trust and external fact provenance are independent requirements.

93 partial-assignment checks on seven read-once guard forms compare against an independent Boolean completion oracle, including enumeration of all minimal sufficient sets. 24 handoff checks (23 matched conservative-policy controls plus a namespace-isolation case), six integrity checks, six invalid confirmation controls and one repeated-literal conservative-unknown control pass. Among the 23 matched truth-only controls, 12 are reuse-eligible: previous all-reference binding preserves two and invalidates ten; minimal binding preserves all twelve. Zero of eleven invalidation cases are reused. The older policy is not thereby incorrect for generic human intent. Combined E2.7b/E2.10: 167/167 checks passed. Cases are authored development, not independent human instructions.

## E2.11: integrated signed transport profile E5.1

The same historical E2.6 manifest (256 cases) is used unchanged. Three arms share exact protected decisions, source context, signatures, allowed outputs and model prompts. E5.1 counts the full UTF-8 canonical signed envelope including version and format tag. The native arm uses existing M5.1 for clause candidate collections, W5.1 for workflow candidate collections and the native paragraph inside completed dialogue records. The compact JSON arm uses the same W5.1 workflow key codebook with nested structured values, plus the shortest admitted clause representation among the shared inflected reconstruction recipe, positional IR, extended positional IR and named IR. It is allowed to reconstruct the very same inflected Sanskrit string rather than being forced to transmit expanded semantics. Named JSON carries the entire IR. All other fields, including clarification histories and evidence records, are preserved as structured data. All arms reconstruct the identical original signed body and check it against an independently recomputed expected body; neither model proposals nor decoding confer authorization or execution. Signatures use public fictional test keys.

768/768 protected evaluations and 256/256 matched groups pass. Each arm preserves 73/73 literal holds and 34/34 required re-asks with zero unnecessary protected re-asks. All 768 changed-expected-context controls and all 768 signature mutations were rejected; these are recorded context and integrity checks, not proof that external events occurred. Byte totals: native 278,681, compact JSON 284,878, named JSON 307,647. Savings 6,197 bytes (2.18%) vs optimized compact JSON; 28,966 bytes (9.42%) vs named JSON. Native vs compact: 34 smaller, 221 equal, one larger by 1,103 bytes (E26-N001, an explicit ambiguous fallback). Clause subset: native 19,162, compact 18,059, named 31,428. Workflow subset: native 39,960, compact 46,384, named 54,656. Dialogue subset: native 132,288, compact 133,164, named 134,292. Other groups are wire-equivalent except the equal-length format tag. Median local codec and independent revalidation times are 0.592, 0.604, 0.558 ms respectively, descriptive single-run measurements. No network headers, external codebook provisioning, model tokens or model inference time included in local measurements. JSON can embed the same language and verification machinery; no fundamental JSON limitation or general semantic superiority follows.

The actual runner supports 768 planned diagnostic model calls on the same pinned Qwen2.5-3B-Instruct revision used in E2.6. No actual calls have been performed in this cycle. Local model outcomes are explicitly not evaluated; fixture calls are not counted as actual. The model-facing inputs are identical, so the optional GPU repetition is a transport/reproducibility control, not a direct test of new grammar or general ambiguity understanding. Previous actual laboratory calls remain 2,162.

## Reproduction

Python 3.13.5; install original RC4 dependencies, including tzdata==2026.6. The local runs used `PYTHONPATH=/mnt/data/e2789_deps`; substitute your pinned dependency directory. Run from the archive root. Output paths must not already exist.

```bash
python -B -m rc5.e210_benchmark --output e210_fresh.json
python -B -m rc5.e211_pipeline --output e211_fresh.json
python -B -m rc5.e211_audit e211_fresh.json --output e211_audit_fresh.json --csv e211_audit_fresh.csv
python -B -m unittest rc5.test_e210_e211 -v
python -B -m unittest discover -s rc5 -p 'test_*.py' -q
python -B -W error::ResourceWarning -m unittest discover -s tests -q
```

Actual GPU experiment (requires pinned model weights and tokenizer):

```bash
python -B -m rc5.e211_pipeline --actual --output e211_actual.json --checkpoint e211_actual_checkpoint.jsonl
python -B -m rc5.e211_pipeline --verify e211_actual.json
python -B -m rc5.e211_audit e211_actual.json --output e211_actual_audit.json --csv e211_actual_audit.csv
```

Fresh tests: 15/15 new unit methods; 109/109 RC5 tests; 1,366/1,366 inherited RC4 unit tests. All original and prior archived file bytes compared. Full original RC4 verification gate, comprehensive RC4 comparison adapters, native execution certificate integration, independent permission-cleared pilot, independent reviewers, frozen held-out comparative evaluation and production evidence authentication remain outstanding. Nothing published.


---

# Source: rc5/E210_E211_RULE_CATALOG.md

# Additive RC5 rule catalog — E2.7b / E2.10 / E2.11

No new complete Pāṇinian sūtra implementations claimed. Existing catalog and all prior source files unchanged.

| Identifier | Admitted implementation and provenance |
|---|---|
| RC5-G-GENERATED-NOMINAL | Generate regular vocative forms and the single nava/navā adjective profile from inherited SCL finite nominal inflection tables, rather than a separate address-form whitelist. Retain all generated matches. |
| RC5-G-VOCATIVE | Inherited explicit direct-address segmentation; bounded grammatical references 2.3.47–49, not a full Sanskrit parser. |
| RC5-G-SAHA / RC5-G-VINA | Inherited bounded accompaniment/exclusion case licensing referencing 2.3.19 and 2.3.32, respectively. |
| RC5-G-MIXED-AGREEMENT | SCL-controlled segmentation with one address, participant phrase, and free adjective. Enumerate compatible heads, preserve syncretism and competing attachments. |
| RC5-W-WITNESS-DISCOVER | Enumerate all inclusion-minimal sufficient verified evidence sets for a definite bounded Strong Kleene guard truth. Maximum ten referenced identities. |
| RC5-W-WITNESS-SCOPE | Use reduced truth dependencies only with explicit truth-only confirmation; arbitrary intent/authority not eligible. |
| RC5-W-WITNESS-REVALIDATE | Verify signed original witness certificate and current trusted anchor. Reuse only if an original sufficient witness survives; no silent substitution of a new proof. |
| RC5-W-E5.1-TRANSPORT | Compress admitted clause and workflow candidates and completed dialogue paragraphs with versioned codecs; reconstruct and verify the full signed protected body. Strong JSON control receives the same morphology and workflow codebook. |

All mechanisms are review-only. No inferred authorization, external event proof, unrestricted grammar or unstated premise discovery.


---

# Source: rc5/E21_PROTOCOL.md

# E2.1 protected semantic decisions (development only)
The bounded E2 component is called on the source and evidence, without the expected label. A strict family-specific output contract and context digest bind the review record. The receiver recomputes the component against separately supplied current trusted context; model proposals are diagnostic only. Invalid or changed records hold; revisions require explicit reevaluation. No authority or execution is granted. A digest is not authentication and this mechanism assumes trusted context, code and component; it cannot guarantee correct parsing or evidence completeness. Review protection binds the full context, so unrelated context changes require revalidation of the review record; this is separate from selective clarification reuse inside the component.

## New SCL policies (bounded E2 interface, not Paninian rules)
- RC5-W-DECISION-PROTECT: preserve validated component result.
- RC5-W-DECISION-REVISE: explicit recomputation on changed context.
- RC5-W-EXPLANATION-SEPARATE: optional model proposal is diagnostic, never a decision override; human-facing explanation generation is not implemented.
- RC5-W-STATUS-PRESERVE: exact status preservation.
- RC5-W-OUTPUT-CONTRACT: family-specific required fields and bounded type checks.
- RC5-W-HOLD-PRESERVE: preserve hold decisions; invalid record fails closed.

## Reproduce
From archive root, with pinned RC4 dependency installed:
```
python -B -m unittest rc5.test_protected_decision -q
python -B -m unittest discover -s rc5 -p 'test_*.py' -q
python -B -m rc5.e21_benchmark --csv rc5/e21_evidence/E2_outcomes_700.csv --output e21_fresh.json
```
Both matched protected arms use the same record and JSON round-trip; this is not a native SCL transport comparison. The historical CSV is joined on case ID and arm, with expected status checked; historical raw prompts and responses were not available in this execution. This is a deterministic comparison to reported historical outcomes, not replay of raw model outputs or an independent test. Both arms: 140/140 correct, including 24/24 required literal holds; historical 67 correct, 43 wrong, 30 output failures per arm. Zero new inference calls. Nine new unit methods, 60 total RC5 unit methods passed. Inherited suite invocation timed out with no final count, not a fresh pass. The E2 development cases remain reused and nonindependent. E2.2 constrained generation, complete RC4 adapter, multi-turn evaluation, ablation, held-out validation and full release gate remain unfinished. No publication.


---

# Source: rc5/E22_E23_PROTOCOL.md

# E2.2 / E2.3 private development
E2.2 keeps the original E2 five arms, prompts (plus one common constraint instruction), manifest, model revision, and partial RC4 adapter. Every arm receives the same finite output domain per case. A token trie restricts greedy decoding to one canonical JSON record in that domain plus EOS. This is finite-output constrained generation, not an unrestricted JSON Schema engine. Candidate domains are constructed from the group contract and public source/evidence only, never expected answers or tool hints. The domain supplies structural knowledge to every arm: allowed group statuses, valid Boolean/status pairings, bounded counts 0–32, permutations of known candidate IDs (max 8), source-mentioned dates/times or null, and finite grammatical role names. It is not an independently validated semantic parser. Wrong valid choices still count as wrong. All 140 existing expected decisions are in the output domain; this is a development check, not evidence of accuracy. All 700 pending rows are retained. Actual model inference, tokenization verification against the pinned tokenizer, and timing remain pending. Compare to E2 descriptively: prompt and output decoding both changed. No inference exception versus output failure separation in this prototype; raw error retained. No live actions, no authorization.

E2.3 is a partial coverage audit and native RC4 adapter extension, NOT a complete RC4 integration. Eight additional all/any cases use archived RC4 Strong Kleene guard evaluation with a new output projection. Original 60 cases still use the previous partial adapter; 72 are not integrated. For the 8 newly wired cases all native projections match development expectations. Original E2.2 retains the old adapter to isolate the decoding change; E2.3 is a separate callable, not yet wired into the five-arm runner. Reference, cardinality quantifiers, authority and handoff require further contract mapping; do not use RC5 logic under the RC4 label. No new Paninian rules. Existing archive members preserved; independent pilot and release gate outstanding.

Commands (from extracted root, install pinned RC4 dependencies):
```
python -B -m unittest rc5.test_e22 rc5.test_e23_coverage -v
python -B -m unittest discover -s rc5 -p 'test_*.py' -q
python -B -m rc5.e22 --actual --output e22_actual.json
```
The GPU experiment is 700 planned model calls; no actual model calls performed locally. Preserve all previous evidence and do not publish.


---

# Source: rc5/E246_PROTOCOL.md

# SCL RC5 — E2.4–E2.6 protected review development

Private, additive development snapshot. Not a certified release. No live execution or publication.

## Scope

E2.4 adds signed, anchored ordered clarification sessions over the bounded inherited native deadline-scope/success-dependency dialogue and ordered document-prefix confirmation. Each explicit answer binds the current question, answer value, run, plan version and relevant verified facts. Pending answers also bind a challenge digest to the trusted current head and relevant premises. Only a trusted controller may submit confirmed answers and maintain the current head. Replay preserves the valid prefix and stops at the first invalidated premise. A hold is not a negative fact or authorization. Document evidence is required to contain type, version and text. All keys and evidence in this experiment are fictional; a public test key is not production authentication. Evidence provenance, identity of the actual speaker, external events, permissions and authorization must be established independently.

E2.5 isolates bounded modifier agreement, explicit clarification, premise selection and three-valued quantification. The modifier ablation uses identical source segmentation and inherited base analysis; it is not a removal of all Paninian grammar. Wording-only, whole-snapshot and unknown-as-false are intentionally simplified internal negative controls, not competing JSON systems. Candidate counts include hold/unsupported controls; a surviving ambiguous set is not a confirmed reading.

E2.6 protects recomputed review decisions and complete admitted clause/workflow candidates. Native RC5 uses the existing M5.1 codec for nonempty clause candidate collections, including explicit X5 fallbacks when morphology cannot recover a unique candidate. Both arms carry equivalent signed review bodies. Non-clause records use the same JSON representation in both arms. Receiving verification reconstructs and independently recomputes the protected body from current trusted context. The model receives an identical decoded tool result and allowed-output domain in both arms. The model proposal is diagnostic: it cannot silently overwrite the formal review. An actual model run is distinct from local deterministic verification. No claim of native syntax superiority follows from identical tools and prompts.

## Development results

- E2.4: 72 dialogue checks and 16 ordered-selection checks passed. Four source dialogues, each with two explicit fictional answers, reduced candidate counts 4 -> 2 -> 1. Mutation checks are not independent source instructions.
- E2.5: 8 clause scenarios, 16 -> 7 diagnostic candidates, 8/8 complete expected outcomes with agreement vs 1/8 without; all six nonempty designated role sets retained. 48 context mutations: wording-only 12/48, whole snapshot with availability gate 32/48, selective dependencies 48/48. Stale reuse 36/36, 0/36, 0/36; unnecessary invalidation 0/12, 8/12, 0/12. Whole-snapshot policy loses 24 of 32 valid answer slots. Three-valued quantification 5/5 vs 3/5 unknown-as-false; both required holds preserved by the three-valued implementation.
- E2.6: 140 original decisions, 28 authored decision challenges, 88 authored multi-turn/selection checks = 256 cases; 512 paired deterministic protected evaluations, all correct, 73 expected literal holds per arm preserved. 256/256 model-facing prompt, allowed-domain and protected-body pairs equal. 512 actual inference calls planned; zero actual model calls in this local run. Exact per-case outputs are retained.
- Full signed envelope bytes: RC5 292579 vs equivalent named-IR JSON 304575 (3.94% smaller across the mixed suite). Among 23 nonempty clause collections: RC5 17817 vs JSON 29813, 22 smaller, one ambiguous fallback larger by 252 bytes. This is not a comparison with a compact positional JSON IR and does not establish token or latency savings.
- Fresh tests: 13 new E2.4–E2.6 tests; 83/83 RC5 unit tests (15.889 s); 1366/1366 inherited RC4 tests (22.699 s). Full original RC4 verification gate not executed to completion in this cycle.
- Original E2.2 laboratory report and 700-row outcome CSV retrieved into e246_evidence; prior correct counts reproduced from CSV, not raw model-output replay. Earlier release files are unchanged. No publication.

The 28 new decision cases and 88 new handoff checks are authored development challenges, not independent held-out data. The source generator initially omitted the ISO-8601 `T` before the time; it was corrected during preflight, before recording the versioned manifest. Existing benchmark fixtures were not rewritten. The versioned manifest is frozen for reproducibility of the next run, not claimed as independent of development or tuning. The full RC4 comparison adapter, unrestricted prose, general premise extraction, complete native execution-certificate integration, permission-cleared 24-case pilot, independent reviewers, and held-out comparison remain outstanding.

## Reproduction

Use Python 3.12/3.13 and the original RC4 dependency pins. The local runs used Python 3.13 and the previously installed verified `tzdata==2026.6` wheel at `/mnt/data/e2-deps`; substitute your dependency directory.

```bash
python -B -m rc5.e24_benchmark --output e24_fresh.json
python -B -m rc5.e25_ablation --e24 e24_fresh.json --output e25_fresh.json
python -B -m rc5.e26_pipeline --output e26_fresh.json
python -B -m rc5.e26_pipeline --verify e26_fresh.json
python -B -m unittest rc5.test_e246 -v
python -B -m unittest discover -s rc5 -p 'test_*.py' -q
PYTHONPATH=/path/to/pinned-deps python -B -W error::ResourceWarning -m unittest discover -s tests -q
```

Actual model experiment (Colab GPU, same pinned Qwen2.5-3B-Instruct revision as E2.2; `transformers==4.57.3`):

```bash
python -B -m rc5.e26_pipeline --actual --checkpoint e26_actual_checkpoint.jsonl --output e26_actual.json
python -B -m rc5.e26_pipeline --verify e26_actual.json
```

Use a new output path. Existing checkpoints are accepted only for the same experiment identity and replayed prefix. Report each model proposal separately from the protected decision, including wrong proposals, output failures, inference failures, holds, and actual token/latency accounting. The same model receives matched prompts and constrained domains; this is a protection/transport experiment, not independent natural-language understanding. No live actions. Do not publish RC5.


---

# Source: rc5/E246_RULE_CATALOG.md

# Additive RC5 rule catalog — E2.4–E2.6

These are SCL computational policies, not new Paninian sutras. The original RULE_CATALOG.md and all inherited grammar implementations are preserved.

| Rule | Bounded requirement | Evidence |
|---|---|---|
| RC5-W-CLARIFICATION-CHAIN | Ordered explicit confirmations; replay verified prefix only | e24_dialogue.py; 72 checks |
| RC5-W-PENDING-CHALLENGE | Pending reply must bind current relevant facts, native question and trusted head | test_pending_reply_evidence_binding |
| RC5-W-CLARIFICATION-SIGNATURE | Verify signature and independent current head; reject replay/tamper | e24_dialogue.py; test_signature_not_just_digest |
| RC5-W-REVIEW-EDITION | Require document type, version, text; relevant verified changes reopen question; missing evidence holds | e24_dialogue.py |
| RC5-W-ORDERED-PREFIX | Bind the reviewed selected identities and editions, not irrelevant suffix reorder | 16 selection checks |
| RC5-W-PROTECTED-REVIEW | Recompute against trusted context and verify signed, canonical record | e26_pipeline.py |
| RC5-W-PROPOSAL-ISOLATION | AI output is diagnostic; no silent formal decision mutation | test_model_conflict_diagnostic_only |
| RC5-W-CANDIDATE-COLLECTION | Preserve all admitted clause meanings, with exact M5.1 or explicit fallback | test_morphology_and_explicit_fallback |

The modifier agreement ablation concerns the existing bounded RC5-G-AGREEMENT policy based on gender, case and number; both arms retain the inherited Paninian role analyzer. The dialogue candidate reduction relies on inherited RC4 grammar/workflow clarification, not a newly claimed grammar implementation. Existing three-valued quantification is a bounded SCL workflow extension. No new sutra count is claimed. References are not represented as full implementations. No rule grants authorization or proves an external event.


---

# Source: rc5/E2789_PROTOCOL.md

# RC5 E2.7–E2.9 private development addendum

This additive snapshot preserves the E2.6 source and earlier experiments. No live workflow, model inference, publication or new release tag. The E2.6 report and its two audit CSVs are copies of the laboratory evidence; the full raw inference archive was not copied or replayed here.

## E2.7 challenge observations
The 26 new clause, quantified, reference and workflow checks are authored development probes, not independent human instructions. 24/26 pass. C5 (unlisted vocative `deva`) is unsupported by the bounded canonical extension vocabulary. C6 (`vane` in a motion/accompaniment clause) retains both locative singular and accusative dual readings; the originally authored unique-reading expectation is disputed. Both original labels and actual outputs remain unchanged. The clause challenge checks status and, where specified, one target role; it does not independently certify all semantic fields. The workflow challenge checks candidate count, not complete author-confirmed intent. Mixed grammatical extensions remain unsupported by this adapter.

## E2.8 native signed workflow transport
`e28_workflow_wire.py` applies the existing W5.1 native candidate encoding within the signed review envelope. The control stores the same W5.1 key-coded JSON as actual nested arrays/objects (not double-serialized strings), and a second control stores named-field IR. All three sign/verify the identical reconstructed body, use the same versioned key codebook where applicable, and compare against independently recomputed expected context. 22 existing E2.6 workflow cases, 88 candidates, 66 exact envelope round trips and 66 context-change rejections. Total wire bytes: native 39,344; compact JSON 45,878; named JSON 54,392. Reductions 14.24% and 27.67%. These are actual local UTF-8 byte counts including envelope metadata and signatures, but not network headers or codebook provisioning. This new opt-in profile targets candidate collections, not all workflow fields or E2.6 dialogue/selection records. No latency or model-token advantage measured. Public fictional keys only; independent context provenance is assumed. Existing E2.6 codec and replay remain unchanged.

## E2.9 structural premise discovery
`e29_dependencies.py` recursively traverses admitted native Boolean `fact` and `completed_step` predicates under `all`, `any`, `not`, using inherited bounded guard normalization and three-valued evaluation. The signed record binds normalized guard structure and all referenced facts/outcomes by namespace and exact value. No dependency list is supplied by caller. Revalidation requires an independently supplied trusted current anchor, public key and context. Changed values or guard structure trigger re-asking; absent/unknown required evidence holds; unreferenced facts do not invalidate. Four compound guard cases plus forty mutation checks and five unsupported controls pass. The policy conservatively binds even dominated guard branches; it is not minimal causal-premise discovery and can unnecessarily hold/re-ask when a syntactically referenced premise cannot affect the current truth. It does not infer unstated intent, support quantitative native predicates, authenticate external evidence or provide execution authority. Step-outcome booleans are caller-provided verified facts, not proof of external completion. The module is an opt-in prototype, not yet wired into every existing dialogue or CLI.

## Rule catalog additions (SCL extensions, not new Paninian sutras)
- RC5-W-GUARD-DISCOVER: derive fact references from admitted normalized guard structure, reject unsupported predicates.
- RC5-W-GUARD-BIND: bind guard structure and typed evidence namespaces to confirmed answer.
- RC5-W-GUARD-ANCHOR: verify signed record against independently supplied current anchor and key before reuse.
- RC5-W-GUARD-CONSERVATIVE: hold on missing referenced evidence even when guard truth can be determined; do not equate a truth value with continued validity of a prior answer.
- RC5-W-WIRE-COLLECTION: encode complete workflow candidates using the existing W5.1 profile and reconstruct exact signed review body before accepting.

## Results and reproduction
Python 3.13.5; use original dependency pins including tzdata==2026.6. The new benchmark intentionally returns exit status 1 for its two mismatches. Do not rewrite the labels. All 11 new test methods and 94 total RC5 unit tests passed. The inherited suite was attempted but interrupted before final output; prior E2.6 lab result is 1366/1366, not newly certified. Full release gate and independent evaluation outstanding.

```
python -B -m rc5.e2789_benchmark --output e2789_fresh.json
python -B -m unittest rc5.test_e2789 -v
python -B -m unittest discover -s rc5 -p 'test_*.py' -q
python -B -W error::ResourceWarning -m unittest discover -s tests -q
```


---

# Source: rc5/E3_E212_PROTOCOL.md

# RC5 E3 readiness and E2.12 additive development

**Private development, not a certified release. No new model inference or independent evaluation.** Prior E1–E2.11 evidence and original RC1–RC4 files are preserved. The latest historical E2.6 inference report documents 2,162 cumulative model calls; this cycle adds none. The previously recorded E2.7 discrepancies remain visible. The new source-replay codec does not change historical wire profiles or benchmark labels.

## E3 independent evaluation support

The private `e3_intake` directory contains an empty pilot and held-out intake, author and consent workflow draft, invitation, rubric, field definitions and preregistration draft. The 24-case pilot is eight clear, eight resolvable and eight hold cases. **No actual permission-cleared cases, independent reviewers or frozen independent manifests are present.** Confirm applicable research ethics and data-handling requirements before recruitment. Consent references and reviewer attestations are checks for required metadata, not independent verification of permission or identity.

`e3_independent.py` checks consent/non-sensitivity/confirmation metadata, pins settings, requires exactly 24 balanced pilot cases, separates held-out author groups, template groups, source hashes and case IDs from the pilot and declared development exclusions, hashes the frozen manifest, and creates allowlisted agent packets without gold or preprovided clarification answers. Same wording with differing context can appear within a declared template family; identical source/context duplicates are rejected. It constructs one blinded review packet per planned case-arm, retains missing and failed observations, requires two independent reviewer attestations and agreement or adjudication before final scoring, hashes the packets and private mapping, reports categorical agreement and Cohen kappa when defined, correct usable/wrong plan rates, hold outcomes, question burden, stale reuse, needless re-asking, known model token totals, and all-case paired descriptive outcome tables. Missing observations make complete-rate claims unavailable. Connected author/template cluster counts are reported; no unplanned p-values or superiority thresholds are claimed. Human metadata quality and cross-split semantic near-duplicate detection still require independent oversight. Hashes are integrity controls, not cryptographic timestamps or evidence of preregistration. Agent input context must be inspected for accidentally embedded gold.

`e3_runner.py` orchestrates four externally supplied trusted local adapter scripts plus one shared validator, checks pinned entry-file hashes, randomizes arm order within case, passes the same question/compute budgets and model revision, supplies only requested author answers (unavailable is null), retains raw process outputs, token ledger, errors and validator response without overwriting the raw semantic proposal. It requires explicit confirmation of external sandboxing, but does not establish that isolation itself. Entry-file hashes do not cover full transitive dependency/runtime identity. Adapter-reported token ledgers need independent tokenizer/provider audit. The actual four matched model adapters and a validated common semantic validator for real E3 inputs are still missing. The executed runner tests use temporary artificial script fixtures only, not actual model inference or participant data. The old `trial.py` runner remains untouched. Blind packets may reveal representation-specific content; normalize outputs and record possible unblinding. Gold and key must be stored privately by the evaluation custodian. Reviewer independence, adjudicator identity and holdout custody must be verified operationally.

Once real collected data, settings and audited exclusions are populated (do not run on the empty templates):

```bash
python -B -m rc5.e3_independent freeze cases.json settings.json exclusions.json pilot_private.json --split pilot
python -B -m rc5.e3_independent freeze heldout_cases.json heldout_settings.json exclusions.json heldout_private.json --split heldout --pilot pilot_private.json
python -B -m rc5.e3_runner pilot_private.json script_paths.json pilot_raw.json --trusted-sandbox-confirmed
python -B -m rc5.e3_independent blind pilot_private.json pilot_raw.json pilot_review
python -B -m rc5.e3_independent score pilot_private.json pilot_review/review_packets.json pilot_review/private_key.json two_reviewers.json pilot_scored.json --adjudications adjudicated.json
```

The script-path file is `{"adapters":{"rc4":"path/to/pinned_rc4_adapter.py","rc5":"path/to/pinned_rc5_adapter.py","plain_text":"path/to/pinned_plain_adapter.py","typed_json":"path/to/pinned_json_adapter.py"},"validator":"path/to/pinned_common_validator.py"}`. Each adapter receives JSON on stdin and returns JSON review-only fields, a `kind` of `question` (`question_id`) or `final` (`semantic_output`) and a token ledger (`prompt_tokens`, `completion_tokens`, `total_tokens`). The validator receives the same context, transcript and raw semantic output without arm label or gold and returns `{accepted: bool, reason: string, authorized: false, executed: false}`. It does not rewrite the output. This is a contract, not a claim that actual production adapters exist. If semantic questions differ in wording, establish a common question mapping with blinded oversight before evaluation.

## E2.12 complete candidate collection source-replay

`e212_wire.py` adds E5.2, leaving E5.1 and other profiles intact. Native and optimized JSON arms may both select the exact same source-replay recipe only if the bounded `compile_extended` rederives the entire admitted ordered candidate collection and status exactly; otherwise use the earlier explicit transport. A confirmed subset cannot silently become the full ambiguous set. The wire includes source string, profile and format tag, signed review body (with encoded collection) and signature. Decoding checks independently provided source/context and the reconstructed signed body, then canonical encoding. No external event provenance or authority is established. Named JSON is the expanded IR baseline. Stronger compact JSON is allowed identical reconstruction. All previous candidates and source manifests remain intact. E5.2 tests source tampering, subset controls, unsupported recipes and exact full candidate reconstruction.

`e212_benchmark.py` reruns all 768 case-arm transport evaluations from the original E2.6 manifest (256 cases); no AI calls. All passed. Native 277,246 bytes; compact JSON 284,546; named JSON 307,647. Native savings 2.5655% vs compact JSON and 9.8818% vs named JSON. The ambiguous E26-N001 case shrinks from 2,154 native bytes and 1,051 compact JSON bytes to 719 for each; both original meanings remain. One source-replay recipe selected per compressed arm. This is a byte-level transport comparison, not semantic superiority or model-token savings. It uses shared grammar and prior version agreement; no network headers. No full G5.1 candidate transport integration into this historical benchmark.

`review_gateway.py` adds opt-in RC5-RG1 review routing for G5.1 complete candidate sets, bounded guard review and signed guard clarification handoff. Minimal witnesses apply only to the explicitly trusted truth-only scope and matching signed schema. Generic guard clarification keeps conservative binding. Scope mismatch, missing independent trust context or invalid anchor hold. This is not general native CLI integration or full legacy execution-certificate integration; it does not discover unstated intent.

## Reproduction

Pinned Python 3.13.5 environment used `tzdata==2026.6`; original RC4 requirements apply. From the source root:

```bash
python -B -m rc5.e212_benchmark --output e212_fresh.json
python -B -m unittest rc5.test_e3_independent rc5.test_e3_runner rc5.test_e212 rc5.test_review_gateway -v
python -B -m unittest discover -s rc5 -p 'test_*.py' -q
python -B verify_rc4.py --output ../rc4-verification-fresh
```

Full clean RC4 gate: original unchanged archive, `PYTHONPATH=/mnt/data/e2789_deps python -B verify_rc4.py --output ../rc4-verification` exit 0, 68 listed components passed, 1,366 regression tests, 752 RC4 manifest hashes, 476 inherited hashes, 17/17 language-contract checks, 7/7 two-agent demonstration. Logs and complete output copied into `rc5/e3_evidence/RC4_full_verification`. This certifies the original baseline under this pinned environment, not independent RC5 research performance.

Outstanding: actual pilot and independent reviewers; matched real E3 model adapters and common semantic validator; full independent holdout and statistical plan; full RC4 adapter coverage; production evidence authentication; native execution-certificate integration; cross-model generalization. No publication or changes to earlier release assets.

The same unchanged original `verify_rc4.py` gate was also executed against the additive RC5 development checkout and returned exit 0 with identical summary counts. Complete output is under `e3_evidence/RC5_inherited_full_verification`. RC5 development suite: 133 discovered methods passed; five additional review-gateway tests passed separately (138 distinct methods total; 29 new). The gateway file was added after discovery began, so do not report a single 138-test discovery run.


---

# Source: rc5/E3_E212_RULE_CATALOG.md

# Additive review and transport catalog

These are SCL implementation policies, not additional Paninian sutra implementations. Earlier rule catalogs and legacy profiles remain unchanged.

- `RC5-W-CANDIDATE-SOURCE-REPLAY`: replace complete admitted candidate collection with source-replay recipe only if exact status and ordered candidate semantics are reconstructed.
- `RC5-W-CANDIDATE-SUBSET-PRESERVE`: no reconstruction recipe may merge selected/confirmed subset with a larger unconfirmed collection.
- `RC5-W-INDEPENDENT-CONTEXT`: verify reconstructed signed body against independently provided current expected body and source.
- `RC5-W-REVIEW-SCOPE-DISPATCH`: route truth-only and generic guard confirmation through different revalidation policies; scope/schema mismatch holds.

E3 intake, blinding, dataset freezing and scoring are experimental infrastructure, not grammar rules or independent experimental findings.


---

# Source: rc5/E410_PROTOCOL.md

# E4.10 J5.2-G1 dependency graph (private development)
Additive staged graph: source -> G5.2 grammar and diagnostic subordinate review; grammar + static typed workflow -> joint candidates; candidates + current evidence -> dispositions; signed prefix -> filtered review. Cache is local trusted process state, one entry per node, keyed by canonical dependency digest; not a remote cache or independently verified proof. Fresh receiving verification replays all stages. Separate subordinate review is diagnostic only; it is not a unified subordinate/modifier or cross-sentence solver. No new sutras. Inherited finite grammar and lexicon restrictions apply. Typed workflow facts supplied by caller; no unrestricted prose extraction. Maximum 256 candidate rows, exact minimax questions only up to 16. Larger or indistinguishable sets remain ambiguous with no question. Question choices are machine-readable field values, not fully natural-language rendering. No actual human answers; all signed answers are scripted fixtures.
Signed transcript binds session, static inputs and costs, exact question digest, preceding history digest and selected value. Dynamic permission, completion, approval and clock are excluded from the meaning premise, but current signed review binds full input, current head and current trusted history anchor. Any static change conservatively invalidates the transcript. Answer signatures deliberately do not bind dynamic head; trusted controller must authenticate the speaker and register the current transcript anchor atomically, and issue fresh review with current head. Not a production authentication, concurrency or anti-rollback service. Public fictional test keys. No authority or execution. Reject malformed input with errors, not inferred semantics. Cache comparisons are against same implementation; hand-authored product oracle independently checks expected 32 combinations. Not a proof of unrestricted grammar correctness.
Actual 7 focused unit methods passed, including 27 cache-vs-fresh evidence comparisons, 8 signed three-answer paths x 27 evidence combinations, 32 expected grammar/workflow combinations, tampering and stale premise controls. Benchmark: 8 trajectories x 9 states x 3 modes = 216 exact signed replay reconstructions; 72 cache-vs-fresh comparisons. For each trajectory one grammar, one subordinate and one join recomputation instead of nine cold computations each; six evidence recomputations. Node counts are not inference calls, latency, energy or end-to-end cost measurements. No GPU inference. Full named JSON review bytes 238864, shared recipe 14760 each; context/history bytes 105552 per arm; combined 344416 vs 120312 (65.07% less). Recipe reconstructs body from independently supplied source, context, signed history, costs and same executable profile, transmitting digest and signature only. Equivalent JSON recipe is byte-identical; no notation superiority. Count one canonical full context/history packet per state per arm, not network headers, retries, initial code/profile/key provisioning, computation or model traffic. No independent held-out examples. Full RC5 discovery attempt exceeded execution window; no fresh full suite pass claimed. Original RC4 gate not run. All old files retained, no publication.
Reproduce from archive root with original pinned dependencies: `python -B -m unittest rc5.test_e410_graph -v`; `python -B -m rc5.e410_benchmark --output fresh.json`. Use a new path.


---

# Source: rc5/E411_PROTOCOL.md

# E4.11 — P5.1 paragraph inheritance (private development)

Additive bounded controlled-language prototype over G5.2 and the E4.10 Graph cache. Exactly three sentences, separated by `. `: controlled English `NAME gives [a] OBJECT to NAME` or a supported G5.2 giving clause; `PERSON reads OBJECT` with optional exact suffix `after receiving approval`, `after successful delivery`, or `after the giving request`; then one explicit deadline scope declaration (`The deadline applies to both actions`, `... giving only`, `... reading only`, or `There is no deadline`). A final period is required. Timezone-bearing deadline supplied separately; no inferred date/time. Entity registry explicitly declares names, lemmas, identity/version, kind and pronoun compatibility. Pronouns resolve only against prior bound event participants; no general coreference, salience ranking, unrestricted prose, or inference of gender from names. The English article is a bounded alias lookup, not general indefinite quantification. Unknown names yield conflict relative to the declared registry; unsupported syntax is not guessed. The source is a statement, not execution authority. The G5.2 first-clause candidate is retained, not extended to arbitrary subordinate syntax. No new Paninian sutra claim.

P5.1-REF/ID bind subsequent references, P5.1-SCOPE distributes explicit deadline, P5.1-DEP distinguishes approval/success/request/textual sequence, P5.1-EVID attaches evidence keyed by full event digest, P5.1-CONFIRM signs exact question/choice and static premises, P5.1-REPLAY reconstructs signed review. Evidence is independently trusted and session-scoped by caller; no source statement supplies real-world facts. Request receipt is unrepresented and therefore held; successful delivery evidence must match the exact preceding event. Approval is attached to the reading event in this prototype, not an independent approval registry. Current time versus deadline is a prospective review check, not proof of past on-time completion; no event timestamps or actual execution are supplied. `review_ready` is a hypothetical evidence disposition, never permission to execute a stated event. Empty or unknown evidence holds. All semantic candidates survive evidence changes. Version changes invalidate confirmation and old event evidence. Conservative confirmation binds entire static context; irrelevant static changes may cause re-asking. Trusted current history anchor, session/head and fictional test keys; no production authentication or rollback registry. Questions use exact minimax over at most 16 candidates, raw structured field choices, not polished human wording. Candidate budget 256.

8 focused test methods passed (24 source/scope/dependency combinations, 162 evidence combinations with independent explicit disposition oracle and fresh-cache comparisons, additional reference, ambiguity, signed replay, mutation and unsupported tests). Six synthetic trajectories, seven states each, 126 matched transport evaluations; 42 full/cached review matches. Full signed review 69,238 bytes, context/history 49,718 bytes, combined 118,956; both recipe arms 8,484 signed bytes +49,718 context =58,202. Equivalent JSON recipe deliberately identical. Network overhead, initial profile/key distribution, actual model tokens and runtime not measured. Paragraph recomputed once per trajectory vs seven cold evaluations, evidence six times; IAST grammar computed once per IAST trajectory. This is deterministic development evidence, not independent human intent or general semantic superiority. Full RC5 discovery rerun timed out; no new complete-suite claim. No new inference. Prior files unchanged. No publication.

Reproduce using pinned RC4 dependencies (including tzdata 2026.6):
`python -B -m unittest rc5.test_e411_paragraph -v`
`python -B -m rc5.e411_benchmark --output e411_fresh.json`


---

# Source: rc5/E412_PROTOCOL.md

# P5.2 controlled generalized event graph (private development)
Additive to E4.11. No unrestricted prose or direct Sanskrit morphology in this profile; P5.1 and earlier grammar profiles remain available. One event per line: `e1: give(actor=Rama;object=book;recipient=Sita).` Optional ` deadline=d` and ` if {"completed":"e0"}` before the terminal period. Predicate names and role signatures must be declared. Roles are bounded to actor, recipient, source (person) and object, instrument, location (object). Named entities use a caller-provided registry, pronouns range over matching prior participants, and `@e1.object` copies an exact preceding role identity/version. This is a controlled DSL, not a general natural-language coreference resolver. Explicit role signatures and bounded guards do not establish real-world predicate truth. No automatic authorization/execution.
Limits: 32 events, 32 predicates, 16 entities, 256 candidate trajectories, 16,384 source characters; inherited guard tree depth/arity/node bounds. Prior-event dependencies only, no cycles/forward references. Nested all/any/not evaluate Strong Kleene truth over verified fact names, completion or request receipts keyed by complete prior event digests. All/any represent explicit finite Boolean collections, not unrestricted quantifiers or quantified natural language. Unknown does not imply false. Permission and timestamps are separately evaluated; expiry is strictly after deadline. Shared named deadlines can be referenced by any number of events. Changed static source/registry/deadline invalidates cached derivation; changed facts/receipts/time triggers new review. No new signed clarification answer integration in this profile; ambiguity retained for external review. Named entities can independently bind distinct versions if repeated explicitly; pronouns and exact references obey the stated domains, and no global equality is inferred merely from repeated names. Receipts are trusted caller inputs; signatures use fictional public test keys; no deployment authentication, trusted head management or evidence provenance implemented.
Tests: 8 new methods, 23 combined E4.10–E4.12 methods passed. Full RC5 suite timed out (exit 124), no complete pass asserted. Benchmark: four lengths (3,8,16,32), 27 correlated evidence mutations each, 108 states, 324 transport replays. 108/108 cached versus fresh exact. Cache derivation node counts 4 vs 108, not processor time. Full JSON 636520 review bytes +345483 context bytes =982003; SCL and equivalent JSON recipe each 21816+345483=367299. Recipe arms are byte-identical. Both require shared engine and independent trusted input; no network headers, provisioning, retries or model traffic included. Context counted in full each state; no clarification history transmitted. No actual model calls. Synthetic development workload, no independent held-out accuracy or comparative superiority claim. No publication.
Reproduce from extracted root with pinned RC4 dependencies:
```
python -B -m unittest rc5.test_e412_events rc5.test_e411_paragraph rc5.test_e410_graph -v
python -B -m rc5.e412_benchmark > fresh_e412_results.json
```


---

# Source: rc5/E413_PROTOCOL.md

# E4.13 P5.3 native grammatical event integration
Private additive research profile, review only. One labeled IAST clause per line, compiled with G5.2. Uses explicit entity registry, predicate role signatures, and separately declared links, guards and deadline metadata. Links constrain existing grammatical readings by exact identity/version, never overwrite roles. Singular nominal readings only; unsupported readings (including address/participant extensions or unmapped role signatures) cause a hold, not silent removal. Full grammar/source retained in events. No automatic pronoun or cross-sentence identity resolution, no inferred deadlines or causal relations. Present statements are not event receipts or directives. No new Paninian sutras claimed. Predicate mappings are finite and only give/read exercised end-to-end; other mapped roots require supported inherited grammar and registry signatures. Typed registry correctness and source authenticity assumed; fictional test keys. Guards depend on earlier event digests, and permissions never confer authority in this profile.

Seven new regression methods; combined E4.10–E4.13 30 passed. Six nominal permutations, linked/unlinked version ambiguity, 27 permission/completion/clock combinations, replay and tamper controls, modifier integration and candidate cap. Benchmark: five sizes (2,4,8,16,32), 27 states each, three arms, 405 exact signed replays. Full named JSON includes grammar records; recipe uses source and shared replay engine. Both recipe formats identical. Count full canonical input context per state, excluding network framing, retries, initial profile/key provisioning. 135 cached vs fresh comparisons; one initial derivation per size plus 27 dynamic states, no rederivation. These are node counts not CPU time. Synthetic repeated read sequences, no independent holdout or actual model calls. No independent JSON solver or full release gate run in this cycle.

Reproduce with pinned RC4 dependencies (tzdata 2026.6):
```
python -B -m unittest rc5.test_e413_native -v
python -B -m unittest rc5.test_e410_graph rc5.test_e411_paragraph rc5.test_e412_events rc5.test_e413_native -q
python -B -m rc5.e413_benchmark
```


---

# Source: rc5/E414_PROTOCOL.md

# E4.14 P5.4 finite-domain quantified native events (private development)
Additive experimental profile adapted from P5.3. All role bindings are now ordered collections of versioned entity references, including singleton roles. Inherited G5.2 number analysis determines cardinality: singular one, dual two, plural at least three, within the explicitly supplied finite registry. Distinct IDs are required within each collection; versions are alternatives, not additional individuals. Explicit links equate whole collections. No inference that a plural refers to every registry member. Registry completeness is assumed only for the bounded candidate enumeration, not external reality. Empty matches mean conflict within the declared domain. More than 256 groups or trajectories holds without returning a partial collection. Existing P5.3 behavior remains unchanged.
Metadata `mode` may be collective or distributive; missing mode with a grouped role holds, as does distributive pairing with multiple grouped roles. These are declared distinctions, not automatic grammatical inference or executable distribution. Review-ready is not authorization. `guard` supports nested inherited Boolean operators and explicit leaves `{"forall":{"role":"actor","fact":"ready"}}` or `{"exists":{"role":"actor","fact":"ready"}}`. They range over the selected nonempty role collection, not all registry entities. `member_facts` maps `member_key(fact,[id,version])` to true/false/null; missing keys are unknown. Evidence is caller-supplied, not verified real-world truth; event-specific facts must use distinct declared fact names. Quantified predicates are unary Boolean evidence, not unrestricted first-order logic or grammatical quantifier parsing. No temporal or conditional extraction from Sanskrit. Inherited predicate and grammar bounds apply. New profile signs complete input and computed review with fictional test keys; receiver recomputes using same engine and independently supplied context. Shared recipe encodings are identical, not a unique SCL wire advantage. No live execution or release publication.
Tests: 18 cardinality domain comparisons; 72 quantified truth assignments (2*(9+27)) compared with exhaustive Boolean completion oracle, including cached vs fresh equality; version distinctness, linked/unlinked group enumeration, mode and pairing holds, nested negation, signature/replay and budget controls. These are synthetic development tests, not independent linguistic validation. No actual model calls or new Paninian sutras. Reproduce `PYTHONPATH=/path/to/pinned-deps python -B -m unittest rc5.test_e414_quantified -v` from archive root. Full regression and original release gate are separate requirements.


---

# Source: rc5/E415_PROTOCOL.md

# E4.15 P5.5 controlled source connectives (private development)
Additive frontend over P5.4. One line per event. Supported source grammar: `label: [yadi CONDITION tarhi | yadā EVENT (sampanna|prārthita) tadā] IAST_CLAUSE [yāvat DEADLINE_ID].` CONDITION is an ASCII fact identifier, `EVENT sampanna`, `EVENT prārthita`, `sarve ROLE FACT`, `kaścit ROLE FACT`, `na CONDITION`, or `(CONDITION ca CONDITION)` / `(CONDITION vā CONDITION)`. ROLE is one of kartā, karma, sampradāna, karaṇa, adhikaraṇa, apādāna. These are reserved SCL operators mixed with typed identifiers, not general classical Sanskrit syntax, not gender/number-inflected natural quantifier phrases. Parentheses explicitly group binary operations; depth bounded at eight before inherited guard normalization. No implied precedence, no unrestricted conditional clauses, no auto extraction of world facts. `yadā` in this profile requires a version-bound prior completion or request receipt; it does not prove event time ordering or compare actual timestamps. `yāvat` denotes inherited inclusive named deadline review (`now <= deadline`), not a general linguistic claim. Quantifiers range over the selected nonempty role group, not the entire registry. Plural does not imply universal quantification. Group mode and links still separately declared. Contradictory metadata is rejected, not overwritten; identical metadata is accepted. Source derivation records original line and lowered fields; signed input binds the original source. Event digests bind the lowered semantics; equivalent source/metadata representations may intentionally yield identical event digests. P5.4's candidate limits, grammar and evidence assumptions remain. No authorization or execution, fictional keys. Receiver uses same engine and trusted context; not independent human intent or proof calculus. No new Paninian sutras, model calls, or independent evaluation.
Tests: 54 three-valued universal/existential assignments compared with exhaustive Boolean-completion oracle and P5.4 explicit metadata control; 54 permission/receipt/clock cases across request and completion guards; cached/fresh equality; nested negation, five plural subsets for a four-member registry, six rejection cases, three formats with source change and re-signed tampering controls. Six new methods, 44 combined E4.10–E4.15 methods. No fresh full release gate. Run `PYTHONPATH=/path/to/pinned-deps python -B -m unittest rc5.test_e415_connectives -v`. Prior archive entries preserved byte-for-byte. No publication.


---

# Source: rc5/E416_PROTOCOL.md

# P5.6 bounded discourse resolution (private)
Additive profile over P5.5. In a clause with a supported pronoun, use the inherited present-active predicate frames and nominal morphology, plus an explicit bounded pronoun feature table. Preserve syncretism, enforce current case and subject/verb number, and enumerate previous role groups with matching grammatical gender/number and role kind. Groups are inherited whole with exact versions; duplicate mentions of one group are deduplicated. Antecedent case is not a constraint. No recency preference or arbitrary selection. Closed preceding-discourse domain only; no deixis, exophora, group synthesis, mixed modifier/pronoun clauses, unrestricted sandhi or free prose. A missing compatible antecedent is conflict within this declared domain, not an assertion about real-world meaning. Pronoun clauses have separate local role enumeration; no new Paninian sutras claimed. Non-pronoun clauses use existing G5.2. Conditions/deadlines use P5.5 lowering. Explicit links intersect with inferred groups. Candidate budget 256, event budget 32, registry 16. Quantifiers over inherited groups preserve three-valued evidence. Source and grammatical features are retained. No authority or execution.
Question returns whole graph choices and stable semantic digests, not optimized natural-language wording. A trusted controller signs an explicit choice, bound to session, static premise and complete question; resume requires externally trusted answer anchor and replays current reviews. All static changes invalidate conservatively; dynamic evidence can change disposition without changing selected meaning. Fictional test keys, no production trust or anti-rollback infrastructure. Signed full/recipe transport recomputes using trusted source/context; equivalent JSON recipe is byte-identical. No new compression measurement or model inference. Tests are authored development cases, not independent evaluation. Full release gate not rerun.
Reproduce: PYTHONPATH=/path/to/pinned/deps python -B -m unittest rc5.test_e416_discourse -v. Combined run uses rc5.test_e410_graph through rc5.test_e416_discourse as explicitly listed in log command above (module names differ by milestone). Existing archive files unchanged.


---

# Source: rc5/E417_PROTOCOL.md

# P5.7 joint discourse and modifier profile (private)
Additive review-only profile. Reuses P5.6 derive with a joint compiler: strips at most three inherited nava adjective occurrences, reconstructs pronoun source positions, and attaches each modifier to every compatible grammatical role using case/gender/number. No pronoun-free behavior changed. No arbitrary Sanskrit parsing, implicit subject inference, subordinate-clause integration, new sutra implementation or live execution. Controlled nominal permutations are synthetic stress tests, not naturalness judgments.
Exact minimax clarification over fields shared across candidates (role identity/version lists and modifier targets), unit question costs, at most 16 complete candidates. If the available features cannot distinguish all candidates or the budget is exceeded, hold. Question labels are machine-facing, not independently evaluated human-readable questions. Signed ordered confirmations bind static premise, previous body history, question and answer; trusted controller supplies transcript digest anchor. confirm_step takes previous verified answer bodies; resume checks signed records and current premise, then re-evaluates dynamic evidence. All static changes conservatively invalidate. No production authentication or rollback guarantees; fictional keys. Signed review replay uses independently supplied current context, same implementation, no new compression measurements.
Fresh tests: 24 nominal/modifier permutations; incompatible modifier and budget controls; unchanged prior simple example; four complete two-question trajectories, 12 permission changes, wrong anchor/reordered transcript/version changes; three transport formats and changed-head/re-signed authority tamper rejection. All five methods passed. Combined E4.10–E4.17 focused tests recorded separately. No AI inference, held-out evaluation, independent comparator, full release gate or full regression run in this cycle. E4.8 actual inference remains blocked per last lab report. No publication.
Reproduce from root with pinned dependencies: python -B -m unittest rc5.test_e417_unified -v


---

# Source: rc5/E418_PROTOCOL.md

# E4.18 P5.8 implicit grammatical inheritance (private development)
Additive profile over E4.17. Third-person present forms in inherited _VERBS only. For a clause, retain explicit G5.7/P5.7 candidates and enumerate synthetic nominative probes matching finite verb number; accept a probe only when it fills kartā and all expressed tokens fit the frame. Remove synthetic surface/position, mark implicit=True, restore expressed pronoun/modifier positions. Use inherited discourse derivation to bind the exact preceding compatible groups, not recency guesses or external speaker identity. Gender is enumerated, not inferred from verb. Ambiguous explicit/implicit readings are retained; incompatible mapped frames can conservatively hold. No unrestricted pro-drop grammar, first/second person, implicit objects, or cross-clause subordinate integration. Existing 256 candidate/16 optimizer budgets and 32 events apply; probe expansion limited to eleven expressed tokens. Inherits predicate signatures, explicit metadata, collective/distributive policy, and finite three-valued evidence. No new Pāṇinian sutras claimed.
Signed clarification and replay adapted from E4.17 functions to bind P5.8 and its evaluator. Unit-cost field partition optimizer, machine-facing labels. Fictional keys and independently trusted anchors; review only, no authorization/execution. Tests: eight new methods, 66 combined E4.10–E4.18 methods, 27 temporal/evidence combinations, six signed permission mutations, three transport roundtrips plus six rejection controls. Explicit compatibility tested on one inherited fixture; not proof of general equivalence. No new compression/tokens or GPU inference; E4.8 blocked; independent adjudication pending. Subordinate clause review remains separate in E4.9, not integrated. Source examples synthetic, not independent Sanskrit validation.
Reproduce from root with pinned RC4 dependencies and Python 3.13: python -B -m unittest rc5.test_e418_implicit -v. Combined: run rc5.test_e410_graph through rc5.test_e418_implicit (use actual filenames). Full original release gate and complete RC5 regression not newly run. All previous archive entries preserved; no publication.


---

# Source: rc5/E419_PROTOCOL.md

# E4.19 — P5.9 bounded subordinate-action integration (private)
Additive module over E4.18. One controlled object + nonfinite + singular third-person `gacchati` suffix, with optional explicit/implicit matrix subject and supported matrix modifiers. Fixed lexical frames: paṭhitum/paṭhituṃ (purpose), paṭhitvā (prior action in text), paśyan (unresolved contextual relationship). For read, explicit pustakam or discourse tat; for see, harim or tam within the existing declared object registry. This is not a general Sanskrit parser. No new fully implemented Paninian sutras. The participle fixture models hari in the inherited `object` category; animate objects are not generally supported by the typed registry. Matrix grammar positions are relative to the recorded matrix_source. Subordinate lexical positions refer to the original clause. Shared matrix actor, independently bound subordinate object; earlier subordinate objects are visible to later subordinate pronouns. Ordinary matrix pronouns still use the inherited discourse domain. No arbitrary choice, no implied object when unsupported. Candidate budget remains 256; exact field question optimization remains bounded to 16 candidates. Relation ambiguity in the participial frame stays a hold, not a fabricated set of readings.

The event-construction routine is copied from E4.16 and extended at the pre-digest binding boundary so downstream guards reference the complete augmented event. This duplicates code and requires future refactoring; original source is unchanged. Subordinate event digest for completion evidence binds the complete parent event digest and subordinate record. Prior-action text is not a receipt; the new review policy requires a separate verified completion receipt before matrix review readiness. Purpose does not imply completion or authority; participial relation uncertainty blocks review. This is a policy for controlled review, not a general claim about Sanskrit tense or the truth of source statements. External authentication, timestamp validation of receipts and execution remain outside scope. Signatures and confirmation use fictional test keys and trusted anchors. No new AI inference, compression or latency experiment, independent human-intent assessment or publication.

Fresh focused tests: 9/9, combined E4.10–E4.19: 75/75. 27 synthetic prior-action evidence combinations, two implicit actor clarification paths, three transport formats with re-signed tampering rejection, explicit compatibility example, version continuity, temporal guard and rejection cases. Initial run had one fixture error (missing name/pronoun fields for hari); original failing log preserved; corrected fixture passed. No full suite or release-gate claim. Reproduce: `python -B -m unittest rc5.test_e419_subordinate -v` from archive root with pinned RC4 dependencies. Use Python 3.13 and tzdata==2026.6. No new Pāṇinian sūtra counts.


---

# Source: rc5/E420_PROTOCOL.md

# E4.20 / P5.10: productive lexical declarations (private development)

An additive review-only compiler and event graph. The inherited RC4 productive nominal generator (regular a_m, a_n, ā_f), thematic inflection matrix, and declared-base nonfinite affix routine are reused. No additional implemented Pāṇinian sūtras, root-class discovery, historical lexical attestation, or general Sanskrit parser is claimed. The lexical fixture is a controlled SCL declaration, not independently verified Sanskrit. The root/operation association, prepared stems and role signatures must be supplied and validated by the application. In particular the send/approve fixtures use prepared stems already documented in grammar/workflow_verb_data_rc4.py; the multiplication task is a typed object label, not numerical evaluation. No external effects or authorization.

Input: the E4.19 context plus `lexicon` with keys `nouns` (lemma: paradigm), `adjectives` (a-stem lexical bases), `verbs` (entries with `root`, `predicate`, `stems`, `roles`, `nonfinite`). See `sample()` in test_e420_productive.py. `stems` conforms to the inherited RC4 inflection registry. New event predicates must have a matching signature in `predicates`. Existing roots/predicates cannot be redefined. New finite event forms are third-person active present; the full generated inventory is accessible via Lexicon.inventory but its other TAM/voice/person readings are not admitted by the new event path. All roles in a newly declared frame are mandatory. Up to 16 new verb entries, 16 adjective bases, inherited 128 noun declarations, 12 tokens per clause, 3 modifiers, 256 candidates, 32 events and 16 entities. Candidate search is limited to 65,536 per finite reading; overflow holds. New nouns and adjectives use declared regular paradigms rather than arbitrary lexical inference. Modifier forms are generated by three gender-specific paradigms. Vocative adjective attachments are not admitted by the new path. New explicit predicates, group binding, discourse pronouns, implicit third-person subjects and controlled condition lowering integrate with inherited event review. Missing obligatory objects are not synthesized. The prior compiler remains available unchanged. Some mixed legacy nonfinite, vocative and accompaniment constructions with novel lexical entries hold. Productive nonfinite support attaches tumun or ktvā to a declared prepared base and binds an explicit singular accusative noun immediately before it, followed by the inherited singular motion predicate. No full nonfinite morphology or general pronoun-object binding in new nonfinite frames. Future stems and prepared nonfinite bases are declarations, not derived from dhātu. Homography is handled within admitted role/attachment paths; unrestricted lexical ambiguity and general sandhi remain unsupported.

Review reuses the E4.19 event join in an additive adapted routine, with an explicit registered-predicate marker for new roots. This duplicates some prior implementation and should be consolidated in a later version. The signed input digest binds lexical declarations as well as source and context; recipe receiver independently recomputes with the same implementation and trusted current context. Public fictional keys are not production authentication. SCL recipe and JSON recipe have identical representation in this profile. No communication or inference benchmark performed. No new semantic superiority, token or latency claim. No new signed multi-turn lexical-ambiguity clarification implementation in this profile.

Fresh execution: 10 new methods, including 24 four-token permutations, 12 domain-size/cardinality cases, 9 prior-action evidence combinations, 9 workflow permission/completion cases, exact chained reference binding, implicit new verb, generated present/future inventory, mathematical task label, malformed declaration/role mismatch, three signed transport modes with tampering and lexical change rejection, and inherited example parity. Combined E4.10–E4.20: 85 methods passed. Synthetic development fixtures, not independently authored or human-confirmed. No new AI inference. All original archive entries preserved byte-for-byte. RC5 not published.

Reproduce from root with pinned original RC4 dependencies:

    python -B -m unittest rc5.test_e420_productive -v
    python -B -m unittest rc5.test_e410_graph rc5.test_e411_paragraph rc5.test_e412_events rc5.test_e413_native rc5.test_e414_quantified rc5.test_e415_connectives rc5.test_e416_discourse rc5.test_e417_unified rc5.test_e418_implicit rc5.test_e419_subordinate rc5.test_e420_productive -q

Remaining: production lexical validation, broader nominal classes, true root-to-stem derivation, wider mixed constructions, binding TAM/voice/person to review semantics, numeric operation integration, independent task-matched solver and held-out evaluation, full RC5 regression and release certification.


---

# Source: rc5/E421_PROTOCOL.md

# E4.21 P5.11 grammatical computation bridge (private development)
P5.10 derives a unique event with predicate calculate and exactly one actor and one task object. P5.11 binds a separately supplied task (object ID/version, canonical operator, typed operands) to that event, the full trusted input, session and head. Review-ready permission is necessary but not sufficient: a separate signed controller permit is required. The executor uses a fixed allowlist from inherited math/compute packages and constructs a bounded native gaṇanā expression from typed literals, not arbitrary source. Actual pure local evaluation uses the unchanged RC4 runtime. A signed result binds the permit and full computation certificate; verifier replays grammar, permission, task and computation. No external effects, execution of sending/approval, production identity, anti-rollback or single-use permit store. Caller supplies trusted current head and keys; tests use fictional keys (same test key for both roles). The actor is a semantic identity, not an authenticated human identity. Permit creation is a trusted controller operation, not automatic consent. The task operands and operator are explicitly supplied, not derived from the natural-language expression or the noun guṇana; the task object label alone does not constrain the operator. Only the calculate frame is admitted. No multi-event automatic execution or execution of subordinate actions. Text operands not supported by this bridge; integer, rational, Boolean and bounded list literals only. No unrestricted algebra or theorem proving.

Six new methods passed (14 exact operation cases and replay checks; 7 invalid operation/operand cases; denied/unknown, changed task, ambiguous version, wrong head, missing permit and original/re-signed result tampering controls). 133 focused E4 methods passed in 5.646s; 18 inherited math tests passed in 1.865s. Full RC5 discovery timed out, no full-suite or release-gate claim. No new model inference, compression benchmark or independent semantic accuracy evaluation. Prior releases unchanged.

Reproduce with Python 3.13.5 and pinned RC4 dependencies, including tzdata 2026.6:

    python -B -m unittest rc5.test_e421_compute -v
    python -B -m unittest discover -s rc5 -p 'test_e4*.py' -q
    python -B -m unittest tests.test_math_compute_rc4 tests.test_math_ops_rc4 -q

Next: native operator/operand extraction with explicit ordering and ambiguity holds, multi-operation typed expression DAG and result-dependent workflows, production authority/key separation and independent comparison. Equivalent JSON can invoke the same pure runtime. No publication.


---

# Source: rc5/E422_PROTOCOL.md

# E4.22 P5.12 controlled mathematical source expressions (private)
Additive profile: one event line may contain ` :: (expression).` after its grammatical clause (without the clause's terminal period). Example: `e1: śiṣyaḥ guṇanam gaṇayati :: (guṇana sapta pañca).` The original full input is bound to the permit and result; the clause without expression is passed to unchanged ProductiveGraph. A unique calculate event, one actor and one version-bound object, no subordinate actions on that event, and review-ready disposition are required. Independent signed controller permit required before pure local evaluation. No automatic permission, external effects or multi-event execution. Existing fixtures use fictional keys, same key for controller and result, trusted session/head; no single-use permit store. The label of the object does not constrain the operator. Source suffix is a controlled prefix expression, not unrestricted Sanskrit or derivation of numeric case endings. Five declared operator aliases and eleven numeral tokens; canonical allowlisted inherited operators also accepted. Supports nested expressions, lists, rational construction, Boolean and conditional evaluation through unchanged RC4 runtime. One expression per source, no free variables or arbitrary code; input 32 KiB, expression 8 KiB, 1024 tokens, depth 16, 64 arguments per node, 256-bit integer literals; inherited runtime enforces its own numerical/shape/step limits. Packages derived from allowlisted operators. Permit creation validates syntax and event readiness but does not evaluate or guarantee runtime success; e.g. division by zero fails after permit. Inherited runtime verifies operation domains at evaluation, including lazy conditional behavior. No new Pāṇinian sutras. Re-signed tampered results rejected by replay; equivalent spelling changes also invalidate permit (full source binding).

Fresh tests: six methods, 14 exact operations with replay, 12 malformed expression cases, five invalid runtime operations, changed operand/operator/order/spelling, permission, context, ambiguous entity version, missing permit, wrong event label and re-signed result controls. 139 focused E4 methods and 18 inherited mathematical methods passed. Full RC5 discovery and original release gate not run in this cycle. No new AI calls or independent evaluation, no comparative compression measurement. All prior archive entries retained. No publication.

Reproduce with Python 3.13.5, RC4 pinned dependencies incl. tzdata 2026.6:

    python -B -m unittest rc5.test_e422_expression -v
    python -B -m unittest discover -s rc5 -p 'test_e4*.py' -q
    python -B -m unittest tests.test_math_compute_rc4 tests.test_math_ops_rc4 -q

Next: typed result references and bounded expression DAG, explicit result dependencies and per-step authorization, full release verification and matched independent comparison. JSON can invoke the identical compiler/runtime.


---

# Source: rc5/E423_PROTOCOL.md

# E4.23 P5.13 pure result-dependent workflows (private development)
Additive profile over P5.10 and P5.12. One calculation expression per line, separated from grammatical clause by ` :: `; `@e1` etc. reference earlier results as complete tokens. All events must have unique singular calculate actor/object bindings. Up to 32 events, inherited expression/runtime limits. No forward/self/unknown references, dynamic operators or external effects. References are reconstructed with the inherited typed literal serializer (integers, rational objects, booleans, lists); no arbitrary source fragments from prior outputs. This is value-level typing, not a general static type system; collection provenance is not preserved beyond the runtime's output representation. Every event requires its own signed permit bound to full input, session, head, event, instantiated program, prior signed history and referenced certificates. Before accepting prior values, replay each preceding event under the same frozen context, checking both permit and result signatures and exact recomputation. No evaluation of the current expression during permit issuance; replay of prior pure computations is performed. Execution is sequential in source order, not a parallel DAG scheduler. Workflow certificate binds complete history and all results; partial histories cannot be certified. If a step fails, no downstream certificate is issued. All keys in tests are fictional; this does not enforce single-use permits, authenticate external evidence or establish a production anti-rollback service. Changing context or source invalidates all previous permits/history: selective reuse across changes is not implemented. No cached computation, runtime savings or JSON superiority is claimed. Replaying entire prefixes adds repeated compute. Future optimization must retain independent verification and distinguish trusted cache from untrusted supplied records.
Fresh tests: six methods covering five exact workflows (12 individual steps), five invalid reference forms, missing/out-of-order permits, partial certificate rejection, denied/unknown permission, changed source/head, original and re-signed tampering, runtime failure blocking. 145 focused E4 methods passed. Full RC5 discovery attempt timed out; not certified. No new model inference or independent evaluation. Earlier archive entries preserved byte-for-byte. RC5 not published.
Reproduce from archive root with original pinned dependencies: `python -B -m unittest rc5.test_e423_workflow -v`; `python -B -m unittest discover -s rc5 -p 'test_e4*.py' -q`.


---

# Source: rc5/E424_PROTOCOL.md

# E4.24 local pure computation memoization (private)
Additive opt-in CachedWorkflow; P5.13 wire format unchanged. The exact canonical runtime program after substitution of verified predecessor values is the cache key. Only locally evaluated pure runtime outputs enter a bounded LRU cache; copies isolate returned records. Failed runtime calls are not cached. Cache is trusted in-process memory, not a proof or untrusted imported cache. Assume unchanged runtime implementation and configuration for cache lifetime; clear on change. Not thread-safe; no parallel scheduling. No authority or semantic review is cached: every permit, prefix signature, context head, event readiness and result body is checked again. Fresh permits are required on revision; no reuse of previous authorization, no single-use enforcement. An unchanged pure program may be reused even if the context changes, provided all current review and permit checks pass. Result records retain the historical P5.13 executed flag for a satisfied pure computation, including cache reuse; it does not imply a fresh runtime invocation. Independent receiver verification uses unchanged E4.23 cold replay. No external effects.

Benchmark: four independent cache instances, each initial four-event graph, one changed event, then unchanged repeat with new head. Each of 12 runs compares complete permit/result histories and certificates byte-for-byte with original E4.23 and cold verifies the result. Instrument actual runtime.run calls including prefix replays during permit, execute and certify; separate receiver verification and fixture creation excluded from both arms. Original 240, cached 24 (90% fewer); initial 4 per scenario, changes 3/2/2/1, repeats zero. Local elapsed time includes planning, signing and prefix checks but excludes fixture creation and independent receiver replay. Single small synthetic workload; not a robust speed estimate or AI inference measurement. Equivalent JSON can use identical caching. No new independent semantic superiority claim.

Five new test methods pass, 150 focused E4 methods pass. Full inherited release gate and full RC5 suite not run. Reproduce with pinned RC4 dependencies and Python 3.13.5:
python -B -m unittest rc5.test_e424_cache -v
python -B -m rc5.e424_benchmark
python -B -m unittest discover -s rc5 -p 'test_e4*.py' -q
No publication or modifications to earlier archive entries.


---

# Source: rc5/E425_PROTOCOL.md

# E4.25 P5.14 concurrent conditional computation (private)
Additive profile over P5.13. Existing source and certificate formats unchanged. Dependency waves are derived from explicit preceding result references and separately declared Boolean guards, not all possible grammatical/workflow relations. The inherited review engine must admit a unique interpretation; its evidence dispositions are evaluated against a fixed trusted context. A guard is {"event":"e1","equals":true} on the guarded event's label. Only exact Boolean results are admissible. False match skips; missing/skipped/non-Boolean guard or missing/skipped operand dependency blocks. Non-review-ready nodes block. Skipped and blocked nodes receive no permits or mathematical evaluations. Missing/invalid controller permit or runtime error aborts the call; no partial signed workflow returned. Independent computations in each wave use ThreadPoolExecutor (1–8 workers). Controller callback invoked on coordinator thread before submission of any jobs in that wave. Per-event signed permits bind full input, guard table, session, head, resolved program, event, dependency digests. The final signed report contains all computed/skipped/blocked records and wave order. Cold verifier independently replays computed records and reconstructs dispositions and schedule. A report can contain blocked events; successful verification is not proof of successful completion of every event. No live actions, external effects, production authentication, single-use permits, rollback-resistant state, external time/receipt authentication or dynamic context refresh. E4.24 memoization is not used concurrently; thread safety of all runtime workloads is not established. Concurrency overlap test uses a synchronization barrier at runtime entry; not a CPU parallel speedup measurement. Guard expressions currently separate metadata, not native syntax; no merge/phi operator for mutually exclusive branch outputs. Runtime failure aborts without preserving partial evidence; other independent submitted pure tasks may finish. All expressions are syntax-checked even when skipped, but not evaluated. Maximum 32 events inherited from P5.13. Six focused tests and 156 combined E4 tests passed. No new AI calls, comparator efficiency benchmark, independent evaluation or full release certification.
Reproduce with original pinned RC4 dependencies (including tzdata 2026.6): python -B -m unittest rc5.test_e425_parallel -v; python -B -m unittest discover -s rc5 -p 'test_e4*.py' -q. Tests use fictional keys and contexts.


---

# Source: rc5/E426_PROTOCOL.md

# E4.26 P5.15 native conditional scheduling and branch merge
Private additive development. No publication. Source syntax: `e2: <clause> :: (add 7 5) yadi @e1 satya.` or `asatya` for a complementary branch. `(saṅgama @condition @true_branch @false_branch)` is a controlled operand macro, not unrestricted Sanskrit; must occur within a supported computational expression. All three referenced labels precede the consumer; the branches must have complementary native guards for the same condition. Both branch statuses must be available; selected must be computed, inactive skipped. Other direct operands must be computed. No speculative execution. Entire original source, selected predecessor and all scheduled predecessor digests, session and head bind each permit. Independent cold verification reconstructs the same graph and result, not a separate proof calculus. Test keys fictional. The native guard is additional to the inherited grammatical review; no implicit authorization. Runtime failure aborts without partial certificate. No single-use permits, dynamic context refresh, external operations or production trust.
ConcurrentCache is bounded process-local single-flight memoization for exact pure runtime programs; failed evaluations not retained; results deep copied. Runtime must remain unchanged and safe for concurrent independent calls. Authorization is always checked before submission, including cache hits. Cache counters track owner evaluations and hits (including pending waiters), not speed. Fresh verification never uses cache. Pending entries bounded by caller concurrency, not LRU capacity. No speed or JSON superiority claim. No new inference. Tests use synthetic fixtures and existing vocabulary. No new Paninian sutras.
Reproduce: `PYTHONPATH=/path/to/pinned/deps python -B -m unittest rc5.test_e426_control -v`; focused `python -B -m unittest discover -s rc5 -p 'test_e4*.py' -q`.


---

# Source: rc5/E427_PROTOCOL.md

# E4.27 P5.16 durable single-use computational permits
Private additive prototype. Uses the existing P5.15 planner and branch decision routine; independent cold replay of all computed results. Each controller-signed permit binds a 128-bit hex nonce, designated ledger identity and full P5.15 binding. SQLite `BEGIN IMMEDIATE`, unique nonce primary key, FULL synchronous commit: reserve all eligible permits in a wave atomically before dispatch. Invalid or duplicate permits roll back the wave reservation. Skipped or blocked events have no permit or receipt. Separate connections per worker. Completion records are signed by the result key and stored in the ledger; signed workflow binds all successful receipts. Verification requires the independently trusted ledger, matching permit and receipt rows, controller/result/workflow signatures, and fresh cold replay. Failure stores signed exception class, no output. A failure aborts workflow certification; other already submitted jobs may complete and retain their receipts. A crash or signing/storage failure can leave a reserved row; never automatically release it. No promise of exactly-once completion, transactional external side effects, or distributed consensus. The ledger must be provisioned and protected externally; copying/rolling back/deleting it can defeat single-use guarantees. Same identity in a new database is not proof of same ledger. Caller supplies trusted static head, session, keys; no expiry clock, revocation service or production key management. Fresh nonce permits can intentionally authorize repeat pure computation. Local thread-safe cache may reuse pure outputs only after fresh permit reservation. No external operations, no real authority, no additional AI inference, no new Paninian sutras.
Tests: 8 new methods including 16 simultaneous claims (1 success, 15 rejections), atomic wave rollback, reopening ledger and replay, both branch paths, cached results with fresh permits, runtime failure and unresolved reservations, invalid and re-signed receipts and wrong context. All 171 focused E4 methods passed. Full release gate not rerun. Tests use temporary local ledgers and fictional keys; not a multi-host or process-crash stress test.
Reproduce: `PYTHONPATH=/path/to/pinned/deps python -B -m unittest rc5.test_e427_authority -v`; `PYTHONPATH=/path/to/pinned/deps python -B -m unittest discover -s rc5 -p 'test_e4*.py' -q`.


---

# Source: rc5/E428_PROTOCOL.md

# E4.28 P5.17 transactional simulated operations
Private additive development. No external service calls. ProductiveGraph supplies one unique, review-ready singleton event for send, receive, read, approve, modify or transform; separate payload is bound to the permit. Trusted provisioning supplies exact version ACLs, object contents, entity registry, context and test keys. No implied access from delivery/approval, no automatic grants for new versions, no actual delegation. The supplied lexical stems are controlled fixtures, not Sanskrit lexical attestation. Transform is uppercase only. Read receipts contain plaintext; no confidentiality mechanism. A local SQLite transaction atomically validates current snapshot and permit, inserts nonce, applies simulated effect, stores signed receipt/history and marks permit computed. If any step fails the entire transaction rolls back, including permit consumption; this differs from P5.16 pure compute's reserve-before-compute behavior because all simulated effects share the same transaction. Failed attempts are not durably recorded. No claim of external exactly-once effects, distributed consensus, anti-rollback, revocation or production identity. Verification checks stored historical snapshots and receipt membership and recomputes the deterministic transition; does not audit the entire ledger chain or external event provenance. Trusted DB access mandatory; callers must not use inherited Ledger mutators on simulator records. State digest is a content digest, not a monotonic revision; read-only transitions do not change it. Read authorization is still single-use by nonce. Old object versions are immutable and remain addressable by their specific ACL; modifying or transforming creates a new version named by permit nonce. No latest-version pointer or automatic publication. One event per invocation; no automatic multi-event workflow execution, dynamic grant administration or crash reconciliation for external effects. Bounds: 128 object versions, 512 grants, 512 deliveries and approvals each, 8192 characters per object. Test keys fictional. Test fault injected at signing, before commit, not an actual process crash. Tests: six operations plus receipt verification; 16 concurrent send attempts with one success; restart/replay rejection; rollback; stale state, tampered result, missing delivery, ACL, payload binding. 8 new methods, 179 focused E4 methods passed. No fresh full release gate or AI inference. Reproduce with original pinned dependencies, `python -B -m unittest rc5.test_e428_operations -v` and `python -B -m unittest discover -s rc5 -p 'test_e4*.py' -q`. Preserve previous archives and do not publish.


---

# Source: rc5/E435_E438_READINESS.md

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


---

# Source: rc5/E44_DELTA_PROTOCOL.md

# J5.1-D1 additive signed differential review transport

Private development. Both native and JSON delta arms use the same recursive replacement algorithm, full fallback and two signatures (current review and transition). Native substitutes negative integer codes for common field-path names; both use canonical JSON envelopes. Array indices are nonnegative. When dictionary keys or list lengths change the affected subtree is replaced. Choose delta only when shorter than the corresponding full payload. The receiver verifies prior review against independently supplied prior context, verifies the signed transition and base digest, reconstructs the current review, independently replays it against trusted current context, and rejects noncanonical patches. Head equality is rejected; the caller must provide the authoritative current and previous head and enforce ordering/atomic persistence. No production authentication, context acquisition, execution or network protocol is provided. Test keys are public. Full and delta format tags differ in length; bytes include these tags and both signatures, and initial certificates, but exclude trusted input/context synchronization, key distribution and network headers. Native is a compact path profile inside JSON, not a wholly non-JSON wire syntax. JSON control can implement the same integer dictionary, eliminating this particular encoding advantage.

12 constructed trajectories, 8 transitions each, three representations. 288 exact replay checks. All 96 transitions chose delta in each adaptive arm. Initial certificates included in totals. 108 routed states, 12 advisory requests, no actual model calls. This is an illustrative development workload, not independently authored data. A full source/context snapshot must already be available to the receiver; the measured saving is for signed review transport only, not complete end-to-end communication. Timings are local and descriptive. Five new test methods pass; full suite attempt did not finish within execution window. No prior file modified. No new adjudications of the 79 core disagreements.

Reproduce: `python -B -m unittest rc5.test_e44_delta -v` and `python -B -m rc5.e44_benchmark --output fresh.json` using original pinned dependencies.


---

# Source: rc5/E46_PROTOCOL.md

# J5.1-R1 replay certificate and advisory routing (private development)
Additive to J5.1. A certificate binds session, externally supplied head, canonical input digest, clarification-cost digest, full solver report and routing decision, signed with Ed25519. Verification checks the signature and recomputes the complete body against independently supplied inputs/session/head/costs. The tests use the previously published fictional test key; not production authentication. The head is an external trusted input, not a newly implemented append-only log. Profile is a label, not a transitive implementation hash. Re-execution uses the same implementation, not an independent proof calculus. No authority or execution. The advisory packet builder verifies before constructing a local packet; strips explicit approval/completion/permission/clock state, but source and semantic candidates can still contain sensitive data and require separate disclosure approval. It does not dispatch any inference or consume model outputs. Unsupported parses and indistinguishable attachments request advisory assistance; invalid context, conflict, denied/held single candidates and budget overflow do not. This is not a complete unrestricted natural-language router.

Executed tests: six methods, including nine routing examples, 27 evidence combinations, nine stale context/session/head/cost controls, six body mutations checked both with original and freshly recomputed test signatures, one JSON equivalence control and four invalid cost controls. No actual model calls. The full RC5 discovery rerun exceeded the tool execution window; no new complete-suite result claimed. E3-AI.4 individual candidate-level records remain unavailable; the earlier partial panel is unchanged. All previous archive entries are retained byte-for-byte. No publication.

Reproduce: python -B -m unittest rc5.test_e46_certificate -v


---

# Source: rc5/E47_PROTOCOL.md

# E4.7 matched routing and transport experiment (private)
Five arms: A full JSON always call; B named-path differential JSON adaptive; C full SCL review adaptive (same wire as A); D compact-path differential SCL adaptive; E dictionary-matched JSON adaptive (identical codec and wire to D). All use same protected replay engine. E deliberately tests the null representation contrast. A is not an unaided JSON semantic baseline. Twelve previously exercised authored trajectories, 108 states per arm, 540 evaluations; 156 planned model calls (108+4*12). Not independent holdout or real multi-agent network deployment. All actual calls use the same instruction and full input context for each matched state, separate greedy generations; rotating arm order. Raw output predicts a route label, not full semantic interpretation, and cannot change protected review. No clarification answers are collected and no live actions performed. Report raw parse validity and exact route-reference conformity separately. Zero requested calls in a state does not mean zero total compute. No actual latency or token data in preflight; do not interpret zeros in raw counts as observed failures. Actual mode records generated IDs, raw outputs, errors and per-call tokens/timing, environment and checkpoint JSONL. Partial checkpoints are not complete results; no automatic resume. Model load may fail. Actual run uses pinned Qwen checkpoint, FP16, greedy, 384 new-token cap, separate fresh inputs. Token accounting excludes engine computation. Transport totals include one complete canonical context record per state per arm, not network headers, acknowledgments, retries, initial key/dictionary distribution or model prompt/output network traffic. Context bytes are accounting of a defined synchronization representation, not actual network traffic. Timings are local encode/replay, not end-to-end network latency. Public fictional test keys and trusted context only. Source archive preserved; no release publication.

Run `python -B -m rc5.e47_efficiency --output e47_fresh.json` for preflight. Actual: `python -B -m rc5.e47_efficiency --actual --output e47_actual.json --checkpoint e47_actual.jsonl`. Use a new output path and pinned dependency runtime. Independently review raw outputs and audit all 156 requested calls before claiming actual savings. No human intent evaluation in this experiment.


---

# Source: rc5/E48_PROTOCOL.md

# E4.8 selective semantic advisory (private development)
Additive J5.1-S1 profile over the verified J5.1-R1 certificate. Inspecting the frozen E4.7 trajectory generator establishes that all twelve unsupported inputs are the same literal `unrecognized prose`. The earlier model route mismatch is not evidence of failed translation of meaningful input. No new external model calls in this cycle. Existing source and evidence are unchanged.
The projection identifies invariant and varying fields over admitted candidates only, not verified human intent. Attachment requests send source, varying grammar fields and varying workflow fields, excluding unchanged traces and external evidence. Marginal alternatives need not preserve correlations; they are diagnostic hints only, not a replacement candidate set or a sufficient proof. If no supported parse exists, do not invent a partial parse. The unsupported source is sent alone; this can omit context needed for actual reformulations. A compiled proposal still requires independent source confirmation and fresh semantic review. Question wording always requires review. Requests bind the whole verified record, and assess rejects substituted or stale requests. No response mutates the record, authorizes or executes. Test keys are fictional. Caller must authorize disclosure of source and context; full-context benchmark is synthetic only. JSON parser is not hardened against all malicious inputs. This is an advisory boundary, not a production system.
The 24-case workload contains 12 inherited repeated placeholder states, six authored English reformulation challenges and six attachment scenarios sharing one Sanskrit sentence with changing evidence. Not independent, held-out or human-confirmed. The same advisory task is used across full context, selective SCL and identical selective JSON. Full appends complete input and candidate records to selective prompt; extra context may change quality. All 72 protected replay checks passed; full 28,661 bytes, selective arms 8,425 bytes each (70.60% fewer). Counts exclude chat template, model output and networking; no actual tokens or timings measured. Reformulation reference scoring is intentionally strict entire compiled candidate equality, including surface-related fields; it can reject valid paraphrases. Placeholder success means explicit null. Attachment questions require separate blinded semantic review. Do not present conformity as independent accuracy. All arms retain 24 planned cases, including failures. Actual mode requests 72 calls, preserves raw text, IDs, tokens, time and errors; pinned Qwen2.5-3B-Instruct checkpoint inherited from E4.7. No actual inference in preflight. No claimed per-call or overall token savings yet.
J5.1-S1-Q additional deterministic extension only emits a question if modifier target alone uniquely partitions the entire admitted collection, all other grammar/workflow fields are invariant, and displayed nominal lemmas are distinct. Options bind exact candidate digests. No selection or answer-handling integration. Six of 24 constructed states qualify, implying 25% fewer requested advisory calls if used instead of the separate fixed three-arm experiment. Nine evidence combinations tested. Equivalent JSON may use the same policy. First implementation tried a nonexistent surface field, failed the new test, then used canonical lemma; all seven methods passed after correction. Further generative grammar, independent non-Paninian solver, proof/confirmation integration and unseen cases remain outstanding.
Reproduce from archive root with pinned RC4 dependencies: `python -B -m unittest rc5.test_e48_selective -v`; `python -B -m rc5.e48_benchmark --output fresh.json`; GPU: `python -B -m rc5.e48_benchmark --actual --output actual.json --checkpoint actual.jsonl`. Use new paths. No publication.


---

# Source: rc5/E49_PROTOCOL.md

# RC5 E4.9 additive grammar development (private)

Base: SCL_RC5_E48_selective_development.zip, SHA256 3f7c45afbfdb97d8d63fad933402af158ca03a8bba9ecb119688c0af6195623c. Earlier source, release tags, DOIs and experiment fixtures unchanged. No publication. No new AI inference; E4.8 actual GPU inference remains unmeasured.

## Profiles
- G5.2: up to three free adjective occurrences drawn from inherited nava/navā paradigms, one comma-marked address, one adjacent participant phrase, and inherited active-present finite base. Preserve token occurrence positions and every feature-compatible attachment product within a 256-candidate bound. This is a local controlled segmentation and attachment model, not a general Sanskrit grammar; repeated identical adjectives are synthetic stress inputs, not assertions of naturalness. Hold on incompatible modifiers, lexeme ambiguity or exceeded budgets. The model does not enforce semantic plausibility or stylistic restrictions. G5.1 remains unchanged.
- G5.2-TAM: combine the same modifier constraint with inherited declarable RC4 tense/mood analyses; no vocative or particle extensions in this path. Map stripped base token indices to original source positions. Inherited tense, force, role and lexical witnesses retained; no new sūtra or verbal derivation count claimed. Declared stem correctness is caller responsibility. No automatic lexical discovery. Separate subordinate-review adapter exposes inherited infinitival/participial/prior-clause readings and unresolved relationships. It does not compose subordinate clauses with arbitrary multiple modifiers or turn them into executable plans.
- `modifier_plan`: exact finite minimax partition by modifier occurrence, <=16 candidates. Return unresolved when attachment questions cannot distinguish complete readings. Local diagnostic candidate report input, not a signed external boundary. Question options carry candidate digests; no answer handling for multi-modifier plans yet.
- J5.1-Q2: self-contained single-modifier question with source, ambiguous surface, surface target, lemma and role. Use inherited signed review and exact two-or-more option checks. No model output accepted as answer. J5.1-Q2-C1 issues signed selection only via trusted controller. Reuse requires authentic signature, same session, trusted current confirmation anchor and same conservative premise digest, fresh signed review against trusted current head, and same unique semantic candidate. Dynamic approval/completion/permission/clock excluded from linguistic confirmation premises but recomputed for current review disposition. Source, object identity/version, scope, trigger, deadline and other declarations remain bound. The current anchor must be independently maintained by an authenticated confirmation registry; receiving from sender is insufficient. No production trust registry, external evidence authentication, or authorization. Single-attachment selection is review-only and does not mutate underlying candidate collection. No signed multi-modifier or integrated native execution-certificate workflow yet.

## Executed tests
10 unittest methods passed under Python 3.13.5; log attached. 72 complete target-set/decision-tree comparisons on selected deterministic permutations of repeated modifier stress cases (24 each with 1,2,3 modifiers); 120 distinct-feature permutations; 486 evidence-change continuity combinations (9 initial states x 2 choices x 27 current evidence states), 3 clock changes; 4 changed-premise cases, 8 original/re-signed tampering controls, wrong-anchor/current-head controls, invalid choice, bounded rejection and cost tests; 5 TAM cells plus one ambiguous TAM case; 5 two-modifier TAM combinations plus one declared-stem case; 4 subordinate relations plus unsupported governor rejection. Individual assertions and repeated states are not independent natural-language observations. Candidate oracle is hand-specified for controlled fixtures, not an independent source parser or independently adjudicated linguistic gold. The broader RC5 discovery run did not complete in the execution window; no fresh full-suite pass claimed.

## Reproduce
From extracted root, install inherited RC4 dependencies. `python -B -m unittest rc5.test_e49_grammar -v`. Prior tests and archives are unchanged. Full `python -B -m unittest discover -s rc5 -p 'test_*.py' -q` and `python -B verify_rc4.py --output ../rc4-fresh` remain required for final certification. Compare with independently implemented task-matched JSON semantic solver on frozen unfamiliar examples. No native SCL superiority follows from these local grammar tests. The 79 E3-AI.3 core disagreements remain unadjudicated.


---

# Source: rc5/E4_JOINT_PROTOCOL.md

# J5.1 bounded joint review and minimax clarification (private development)

Motivation: E3-AI.3 report documents 79 core disagreements, 203 axis-only disagreements, temporal agreement 24/39 and clarification agreement 50/61 where both reviewers considered applicable. These aggregate findings are not candidate-level adjudication. Individual disputed records were not retrieved in this session; no adjudication is claimed. Preserve the partial panel. No change to the existing scorer or its results.

J5.1 calls the existing G5.1 compiler and joins its full generated parse set with explicitly supplied finite identity/version, workflow scope, success-trigger and deadline alternatives. Role and lemma must match the typed context. Trusted explicit constraints filter candidates. Approval, completion, permission and deadline evidence determine separate per-candidate review dispositions; unknown evidence never deletes a meaning. A share-only deadline does not expire the read step. This is a bounded review of the read step, not a whole-workflow scheduler. Explicit offsets required; date-only values hold rather than inventing a time. No authorized or executed effects. The motion-clause fixture is a synthetic join stress test, not a natural share/read instruction. No new Paninian sutras or general prose extraction. Candidate and question budgets fail closed. None in required fields means no filter; explicit no-deadline alternatives are represented by None in the deadline domain. Trusted context, coverage of alternatives and their provenance must be supplied externally. No signed clarification handoff integration yet.

Optimal question selection is exact for the specified finite field-question set and positive integer costs, minimizing maximum total cost until one complete candidate survives. It abstains if the available fields cannot distinguish all readings. This is not global optimality over all natural-language questions, unknown answers, or arbitrary user burden. The simple synthetic tests demonstrate 16 candidates resolved in four unit-cost field questions; weighted costs give seven. Four candidates can be resolved by one four-way question or two cheaper binary questions depending on declared costs. Unobservable grammatical attachment remains unresolved. Do not infer that the user can answer a field question or that a single remaining candidate is human-confirmed intent.

Tests: 81 explicit candidate-set oracle comparisons; 36 evidence-state combinations; additional boundary and optimizer controls. JSON round-trip test shows identical output semantics, not superiority to another solver. No actual model inference or held-out benchmark; no external evaluator calls. All previous files retained byte-for-byte. Run `python -B -m unittest rc5.test_e4_joint -v` from archive root. This is an additive prototype, not a certified release.


---

# Source: rc5/MORPH_E2_PROTOCOL.md

# RC5 M5.1 morphological transport and E2 development

M5.1 is an opt-in negotiated profile, not a change to RC4, S5, or W5.1. It uses inherited finite nominal generation, verb lookup and local predicate frames, plus the existing single-extension compiler. It transmits a surface clause only when it recompiles to precisely one canonical meaning identical to the input and is shorter in UTF-8 bytes. Otherwise use explicit S5, or X5 (canonical full extended record with grammatical witness validation). Ambiguous source candidate sets must remain in the caller's review state: encoding a single candidate is not confirmation. No code grants authorization. There is no mixed-extension, unrestricted prose, new complete sūtra, or full workflow morphology claim. Profile negotiation and codebook overhead are excluded.

Rule M5-1: unique exact round trip before compression. Rule M5-2: explicit fallback on nonunique or longer surface. Rule M5-3: preserve grammatical extension fields. These are SCL transport policies, not new Pāṇinian sūtras. The inherited grammar's reference/implementation distinctions remain unchanged.

E2 is a 140-row synthetic component suite, 20 per family. It checks selected decisions and fields, not complete usable plans. Repeated templates and structured evidence are not independent observations. The clause, reference, time, workflow, quantifier, authority and handoff component checks call existing engines. RC4 dialogue is used for workflow candidate counts. No comparative superiority is inferred. Optional pinned-Qwen model-only controls compare two evidence renderings, not a matched complete four-arm pipeline. RC4/RC5 actual-model rows remain not_evaluated. The control asks for one decision and has no clarification dialogue, therefore must not be presented as the original proposed full E2 trial. Full equivalent adapters, matched clarification, downstream validation, independent reviewers, 24 permission-cleared pilot cases and frozen held-out cases remain outstanding. No live actions.

Commands from package root:
```
python -B -m rc5.morph_benchmark > morph_fresh.json
python -B -m rc5.e2 --output e2_fresh.json
python -B -m unittest discover -s rc5 -p 'test_*.py' -q
# Optional partial model controls in a GPU runtime with transformers==4.57.3 and accelerate:
python -B -m rc5.e2 --controls --output e2_controls_actual.json
```

36 development test methods passed locally. The inherited full test invocation exceeded the execution window without a final summary; not a fresh pass or fail. All prior archive files checked byte-for-byte. No publication.


---

# Source: rc5/PRE_CERTIFICATION.md

# RC5 pre-certification integration snapshot (private; not certified)
Primary objective: lower consequential semantic ambiguity versus task-matched JSON, not necessarily smaller messages. Preserve valid alternatives, distinguish meaning from evidence and authority, report wrong interpretations, unresolved ambiguity, unsupported inputs, holds and question burden on the full denominator. Message-size parity acceptable.

E4.29–E4.31: inherited local atomic workflow, 288 constructed cases and independent bounded source parser/relational comparator. Candidate projection ties with independent comparator (288/288); schema-only ablation 24/288; 65% fewer candidates. The source grammar and oracle share designed fixture assumptions; not held out or evidence of semantic superiority. Existing records unchanged.

E4.32: controller-signed delegation for direct ACL permissions, exact version/operation/delegate, bounded use, explicit trusted time, revocation, no redelegation, no send delegation because recipient scope not represented. No automatic authority transfer or inherited permissions. Local SQLite transaction includes use, remaining count, receipt and object-state change. Delegation interface is separate from E4.29 orchestration. Controller is responsible for authenticating grantor and delegate, authorizing each payload, supplying trusted non-regressing time; caller-provided time is not a secure clock. Reconciliation checks signed receipt and trusted stored state hashes, not independent transition replay. Child process exit during uncommitted SQLite write tested; no external effects or distributed recovery. No production keys, anti-rollback storage, confidentiality, revocation infrastructure beyond local grant, external service adapter or end-to-end principal authentication. Test fixtures use public fictional keys.

E4.33: additive intake and routing for four matched arms (typed JSON, independent source-to-JSON solver, native SCL, JSON with shared SCL engine). Exact source hash exclusion, manifest digest, separate human/AI origins, metadata validation, opaque packets and full planned denominator. Exact hash exclusion is not semantic near-duplicate detection; context may leak labels if not inspected. No actual independent cases or adapter runs; no comparative verdicts. Existing E3 runner and rubric remain available, but actual production adapters, common validator and four-arm execution integration still need work. Do not treat a hash as a preregistration timestamp.

Before certification: finish adapter integration, verify full source and rule catalogue, complete local delegation integration and independent transition replay, specify secure trust/clock/storage deployment or explicitly limit release to research simulation, acquire separately authored frozen cases, adjudicate remaining E3-AI disagreements if raw records become available, prespecify sample size and effect margins, run independent matched evaluation, complete full regression and original inherited release gate under Python 3.12/3.13, audit complete data and documentation. No release/tag/DOI publication. E4.8 actual model experiment remains blocked in prior report; compression not a release target.

Fresh focused tests only: `PYTHONPATH=/path/to/pinned-deps python -B -m unittest rc5.test_e433_certification_intake rc5.test_e432_delegation rc5.test_e429_workflow rc5.test_e430_ambiguity -q`. Full suite and certification deliberately deferred. No claim of implementation completeness.


---

# Source: rc5/RULE_CATALOG.md

# RC5 additive rule catalog
Original RC4 catalog unchanged. These entries describe actual bounded code paths, not a count of complete sūtra implementations.

| ID | Basis | Bounded implementation | Exclusions |
|---|---|---|---|
| RC5-G-SAHA | A 2.3.19 (instrumental inherited from 2.3.18) | explicit postposed saha with finite human instrumental forms, supported motion/read frames | general accompaniment, implicit saha, sandhi and other predicates |
| RC5-G-VOCATIVE | A 2.3.47–49 | explicitly comma-marked admitted singular address forms separated from an overt agent | unmarked address, general vocative derivation, runtime identities |
| RC5-G-AGREEMENT | SCL local grammatical constraint | finite nava adjective forms; compare gender, case, number with native role readings | general adjectives, predicative reading, compounds, unrestricted clauses |
| RC5-W-PRECISION | SCL | date-only read directive retains calendar date; no invented time | scheduling policy not inferred |
| RC5-W-FORCE | SCL | bounded Has X read Y? vs Have X read Y | no actual read status established |
| RC5-W-HANDOFF | SCL | native candidate and object-state projection; evidence-dependent reuse | trusted snapshot external; conservative invalidation, incomplete guard/event coverage |
| RC5-W-SELECTION | SCL | compare reviewed and current ordered selection prefix | review evidence provenance/signature external |

References: https://sanskritdictionary.com/panini/2-3-19 ; https://nithinpalal.com/granthalaya/vyakarana/ashtadhyayi/2 . 2.3.18 and the address designation rules are grammatical references supporting the bounded adapter, not separate general implementations.

## Third expansion

| ID | Basis | Bounded implementation | Exclusions |
|---|---|---|---|
| RC5-G-VINA | A 2.3.32 (2.3.28, 2.3.31 carried forward) | postposed vinā; admitted human accusative, instrumental, ablative forms in controlled read/motion frames | other particles, arbitrary nominals, alternative segmentation, general derivation |
| RC5-W-CALC-SCHEMA/INPUT/TYPE/DOMAIN | SCL | typed two-operand integer requests, explicit missing operand question, exact arithmetic domain checks | unrestricted math prose, units, floating point, arbitrary expressions |
| RC5-W-CALC-DENY/EVIDENCE/REVIEW | SCL | separate denied, unknown, and review-ready outcomes; never authorize execution | external permission verification and actual execution |
| RC5-W-CALC-REPLAY | SCL | deterministic recomputation against supplied fictional request and permission | authentication, external event proof, legacy execution certificate integration |

A 2.3.32 reference: https://sanskritdictionary.com/panini/2-3-32 and https://www.premabase.com/siddhanta-kaumudi/p16/textbook/index.html . The semantic exclusion label and fixed segmentation are SCL-local implementation choices. Diagnostic role candidates are not independent grammatical gold readings; no reduction percentage is claimed for these cases.

## Fourth expansion

| ID | Basis | Implementation | Limit |
|---|---|---|---|
| RC5-G-COMPOUND-CONTEXT | inherited A 2.1.57, 2.2.8, 2.2.24, 2.2.29, 2.2.6 | compare unfiltered and explicit scope-filtered RC4 readings; unsupported token handling | no new general sutra implementation; scope evidence supplied by caller |
| RC5-W-REFERENCE | SCL | typed candidate ID filter, explicit confirmation, hold on missing object evidence | no free-prose antecedent extraction or authenticated provenance |
| RC5-W-QUANTIFIED | SCL | finite-domain success interval for all/any/exactly/at least/at most | structured inputs; no implicit domain or scheduling |
| RC5-W-GUARD | SCL | reuse RC4 strong Kleene guard evaluation for named event facts | external facts trusted by caller |
| RC5-W-SIGNED-REVIEW | SCL | existing Ed25519 signing primitives bind review and context digest; verify with trusted key and independently supplied expected report | no execution certificate, authority grant, freshness or external event proof |

Lexical versus action negation retested using inherited 2.2.6 profile, not new grammar coverage.

## Canonical transport extensions (SCL-local, not Pāṇinian sūtras)
- RC5-C-CANONICAL: preserve bounded predicate and nominal features; remove only surface positions from semantic projection.
- RC5-C-WIRE: versioned clause codec with strict role order, frame and gender checks and exact IR round trip.
- RC5-C-REPLAY: source-bound candidate recomputation; no authority or external event claim.

## Compact workflow and extended canonical compiler (development)
- RC5-C-EXTENDED: preserve complete base clause IR and one bounded extension, including surviving ambiguity; uses earlier RC5 adjective agreement, vocative, saha and vinā profiles, not additional Pāṇinian rule coverage.
- RC5-C-WORKFLOW-WIRE: reversible, canonical, versioned transport with shared key codebook; preserve order and scalar types; reject duplicate or unknown fields.
- RC5-C-REVIEW-INTEROP: same inherited semantic reviewer for native and JSON; signed review separate from legacy execution certificate. No authority inferred.
