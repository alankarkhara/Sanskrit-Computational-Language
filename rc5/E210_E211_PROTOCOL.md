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
