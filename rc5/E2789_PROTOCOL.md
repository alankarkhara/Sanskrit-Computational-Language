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
