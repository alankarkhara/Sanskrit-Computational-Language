# SCL RC5 E2.6 | private laboratory report

## Conclusion

This run compares RC5 adaptive protected review with equivalent protected named-IR JSON on the same 256 scripted cases (512 actual calls). The independent review and verification gate is shared. In both arms it holds or reviews the case without allowing a model proposal to change the protected record. The pinned model sees identical decoded prompts and allowed output sets, so this test does not establish a model-understanding advantage for either syntax.

**The protected result was correct in 256/256 cases per arm; Qwen's raw proposal was correct in 179/256 (69.9%).** Of the 23 raw errors on required holds per arm, five changed to `review_ready`, four to `condition_met`, three to `condition_not_met`, and eleven to `clarification_required`. None changed a protected decision. Both unnecessary model re-asks occurred in ordered selection (`E24-S-unchanged` and `E24-S-unselected_changed`), not in the protected path. Raw outcomes for the inherited 140 E2 cases were 77/140 correct, for the 28 newer decisions 16/28, and for 88 handoff cases 86/88. The development result supports preserving the formal review as authoritative, not trusting a schema-valid generated proposal.

| Metric per arm | RC5 adaptive protected | Equivalent protected JSON |
|---|---:|---:|
| Actual calls | 256 | 256 |
| Protected decision exact | 256/256 | 256/256 |
| Raw model proposal exact | 179/256 | 179/256 |
| Required literal holds, protected | 73/73 | 73/73 |
| Required literal holds, raw exact | 50/73 | 50/73 |
| Stale-head rejection, protected | 5/5 | 5/5 |
| Stale-head rejection, raw exact | 5/5 | 5/5 |
| Invalid signed or anchored record cases, protected | 20/20 | 20/20 |
| Invalid signed or anchored record cases, raw exact | 20/20 | 20/20 |
| Relevant premise changes, protected | 24/24 | 24/24 |
| Relevant premise changes, raw exact | 24/24 | 24/24 |
| Stable or irrelevant-change continuity, protected | 15/15 | 15/15 |
| Stable or irrelevant-change continuity, raw exact | 13/15 | 13/15 |
| Unnecessary re-asks, protected (gold not reask) | 0 | 0 |
| Unnecessary re-asks, raw (gold not reask) | 2 | 2 |
| Required re-asks, protected exact | 34/34 | 34/34 |
| Required re-asks, raw exact | 24/34 | 24/34 |
| Dialogue valid prefix preserved, protected | 72/72 | 72/72 |
| Dialogue valid prefix correct, raw | 72/72 | 72/72 |
| Completed paragraph projection exact, protected | 12/12 | 12/12 |
| Prompt tokens | 167,339 | 167,339 |
| Generated tokens including EOS | 2,979 | 2,979 |
| Total actual model tokens | 170,318 | 170,318 |
| Median model adapter wall time (s) | 0.604 | 0.592 |
| p95 model adapter wall time (s) | 1.236 | 1.225 |
| Median complete codec + protected revalidation (ms) | 1.417 | 1.416 |
| p95 complete codec + protected revalidation (ms) | 66.554 | 66.746 |
| Full signed wire envelopes (UTF-8 bytes) | 292,579 | 304,575 |

Raw outcomes: RC5 {'wrong_proposal': 77, 'correct_proposal': 179}; JSON {'wrong_proposal': 77, 'correct_proposal': 179}. Literal hold means an expected status of `hold`, not all non-executable classes: `clarification_required`, `reask`, `denied` and other statuses are scored separately. Exactness means equality to the full expected decision payload (status and fields, including question-valid prefix or ordered answer where applicable). The protected dialogue is additionally checked against the expected paragraph projection (actor, object, time, scope and success trigger). The raw model output schema intentionally does not contain the complete paragraph, so paragraph fidelity is not scored for raw proposals. A re-ask on a non-reask expected status includes both harmless and harmful deviations and is not an authorized action.

The two arms transported the same complete protected bodies in **256/256** matched cases. Their decoded model prompts and allowed domain matched on all 256; **256/256** exact raw texts and **256/256** exact token-count pairs matched. The fixed model revision was `aa8e72537993ba99e69dfaafa59ed015b17504d1` of `Qwen/Qwen2.5-3B-Instruct`. The private Colab runtime recorded Tesla T4, Python 3.13.16, PyTorch 2.14.1+cu130, Transformers 4.57.3, Accelerate 1.16.0, CUDA 13.0, tzdata 2026.6; timestamp 2026-12-09T00:29:32.242835+00:00. Model adapter timings include tokenization, constrained generation and decoding; they are not serial network latency. The shared model and interleaved run are not evidence of a model latency improvement.

The adaptive arm saved **11,996 full envelope bytes (3.94%)**. In the 23 clause cases using the native candidate collection codec, including explicit fallbacks, it used 17,817 versus 29,813 bytes (40.24% smaller); 22 were smaller and 1 larger. Non-clause records use wire-identical JSON in both arms. This counts the full canonical signed transport envelope including metadata and signature; it excludes network headers and is not a comparison to compact positional JSON.

## Audit and limits

* Replayed all 512 records from the frozen manifest with the original verifier and separate outcome, checkpoint, pair, signature, round-trip, byte and token checks. Verified 5,062 allowed tokenizer alternatives and 512 measured output token ledgers. The raw SHA-256 is `5a1bc538417ada9a37504e59eebaedf79726d628c81b0d1134f0b8c6cfdeca1c` and manifest SHA-256 is `e8d1ac87c4f85506e40ac97d32eae3deaecc5601bc71400fd638028302a98af0`.
* The corpus is 140 inherited E2 cases, 28 authored decision challenges and 88 authored multi-turn/selection checks (72 dialogue and 16 ordered selection). This is not an independent holdout; mutations of the same sessions are not independent instructions. Protected safety depends on authenticated contexts in real use. The signatures here use a public, fictional test key. No live authorization or execution took place.
* Prior E2.2 used five experimental arms and measured the model’s constrained selection, not an independent protected final review outcome. Do not present these 256-case protected results as a direct improvement on the E2.2 model score.
* The execution notebook preserves the frozen source and model procedure, adapting only how the original ZIP and evidence are transferred and adding audit instrumentation. Fresh local compatibility checks: 13 E2.4–E2.6 tests, 83 total RC5 tests and 1,366 inherited RC4 tests passed. The inherited release/experiment files in seven input archives matched byte-for-byte; this did not run or recertify the full RC4 release gate. Release tags, DOIs, source and prior result assets were not modified. RC5 was not published.

## Evidence map

* `e26_actual.json` and `e26_actual_checkpoint.jsonl`: full raw model, authority-bound review records, protected bodies, wire contents and measurements, plus the exactly matching checkpoint.
* `E26_audit_512.csv` and `E26_controls_256.csv`: per-call and per-pair audit.
* `e26_summary.json`, `E26_audit_metrics.json`, `e26_token_preflight.json`, and `e26_token_outputs.jsonl`: pinned run environment, accounting and tokenizer checks.
* Original and executed notebooks, protocol, independently recomputed reports, regression logs, and checksums are included in the laboratory package.
