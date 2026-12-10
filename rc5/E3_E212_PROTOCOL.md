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
