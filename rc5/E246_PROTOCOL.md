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
