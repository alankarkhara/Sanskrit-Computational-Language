# RC5 compact workflow and extended canonical compiler — development

This additive build introduces a review-only compact workflow codec `W5.1`. Both native and compact JSON use the same fixed key codebook. The native codec additionally omits quotes around safe nonreserved ASCII identifiers; all other strings use JSON escaping. Both preserve dictionary keys, scalar types, step and list order, scope and all other admitted fields. Unknown keys, noncanonical syntax and duplicate keys are rejected. Envelope validation is not semantic validation: `review_wire` invokes the unchanged RC4 reviewer. Neither transport grants permission. The codec is a prototype transport syntax, not yet integrated into the original executable grammar.

`extended_canonical.compile_extended` retains the inherited active-present base predicate and all base nominal role features, adding exactly one bounded modifier, singular explicit vocative, saha accompaniment or vinā exclusion. It retains competing attachment interpretations and holds on incompatible modifiers. It does not support compounds, mixed extensions, unrestricted grammar, runtime identity binding or general semantic equivalence. No new Pāṇinian sūtra implementation is claimed; the mechanisms reuse the prior RC5 bounded rules. The SCL extension policies are RC5-C-EXTENDED, RC5-C-WORKFLOW-WIRE, RC5-C-REVIEW-INTEROP.

## Actual benchmark

Run from root with pinned tzdata 2026.6 available:

```
python -B -m rc5.transport_benchmark
python -B -m rc5.canonical_benchmark
python -B -m unittest rc5.test_rc5 rc5.test_context_review rc5.test_trial -q
python -B -W error::ResourceWarning -m unittest discover -s tests -q
```

307/307 new development checks, including 120 clause permutations, 24 retained ambiguity cases, 15 workflow candidates from six controlled prose inputs and one explicit native exception, 30 alternating transport chains of 20 hops, 15 matched reviews (10 ready, 5 hold), 45 signed-review integrity checks and 40 legacy certificate replay/tamper checks. Both formats use the same inherited reviewer. Legacy certificates are generated/replayed only in the fictional in-memory simulator with public test keys. No live action, approval or signature is issued. Matching review results do not by themselves establish correctness; legacy replay verifies recorded semantics, not external events. This is not full RC5 execution certificate integration.

Payload totals across 15 candidates: native 3980 bytes, compact key-coded JSON 5210, named JSON 6628, original RC4 native 5578. Savings reflect quoting and key encoding conventions, not a demonstrated intrinsic grammatical or semantic advantage. A different JSON encoding could be smaller. Shared codebooks, prompts, certificates, transport framing and agent computation are excluded. All chains were deterministic codec operations, not model-agent exchanges. No model-token counts or independent efficacy results are reported. The optional offline tokenizer harness requires the external `tokenizers` package and a local model tokenizer file:

```
python -B -m rc5.token_benchmark --tokenizer /path/to/tokenizer.json --model MODEL_ID --output rc5/token_results.json
```

It records tokenizer SHA-256 and payload token counts; model provenance is the operator's responsibility. No tokenizer was available in the build environment, so it was not executed. The complete RC4 gate, full clause and workflow native integration, trusted evidence dependency completeness, full independent four-arm pilot and held-out trial remain open. Prior results are not new independent observations.
