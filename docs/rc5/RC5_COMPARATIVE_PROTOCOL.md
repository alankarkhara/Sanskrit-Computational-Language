# Definitive experiment: communication without SCL versus with SCL

## Question and comparison

Does adding the full SCL architecture (Pāṇinian-inspired mechanisms, original sentence/paragraph rules, candidate solver, clarification, mathematical/authority and verification components where applicable) reduce consequential ambiguity and semantic errors in human-to-agent and agent-to-agent communication at comparable actual model-token consumption? The primary comparison has exactly two arms. Historical JSON+SCL and independent solver controls are not the primary comparison.

| Factor | no_scl | scl |
|---|---|---|
| Input | Identical original English source and factual context | Same |
| Ordinary model | Same pinned checkpoint, settings, budget, author access | Same |
| Native semantic annotations | None; ordinary model reasons freely | SCL whole-source review or local hypotheses if applicable; fallback none |
| Model-to-model transmission | Ordinary JSON response and source | Same ordinary interface with verified SCL annotation and independent replay proof where supported |
| Questions | Matched budget, actual author answers only | Matched budget, actual author answers only; authenticated formal trajectory separately recorded |
| Execution | No supplied SCL computational engine | Only independently permitted supported local operations; comparative runner itself review-only |

Any valid prose is eligible; do not exclude unsupported or fallback cases. Freeze new English human-authored and AI-authored sets separately, before running. For human-to-agent claims require actual human authors, not synthetic model text. For agent-to-agent use independent sender/receiver contexts, same model/configuration across paired arms. Keep author-confirmed references separate from all evaluation prompts. Record ambiguity alternatives, consequential errors and author-confirmed intended meaning where available; genuine ambiguity is not a single fabricated gold answer. Use independent blinded adjudicators and document disagreement, unavailable slots and candidate eligibility.

## Outcomes and denominators

Report correct final interpretations, complete admissible candidate-set fidelity, incorrect or lost candidates, false certainty, unnecessary clarification, unanswered consequential ambiguity, temporal/referential/scope errors, semantic drift, invalid/unavailable responses and full/hybrid/ordinary coverage. Include every planned slot; distinguish missing and unsupported from proven error and from success. Keep raw data, prompt bytes, input/output token counts, model checkpoint and seed, question/answer record, environment, wire bytes/tokens, replay-proof bytes/tokens, latency and route. Report actual paired effect estimates and uncertainty; do not infer statistical independence from many assertions on one fixture. A primary semantic efficiency endpoint is 1000 × correctly resolved instructions / total actual model tokens. Sum initial and subsequent actual model input/output tokens, clarification, correction and handoffs; report non-model proof overhead separately to avoid double counting. Equal message size is acceptable. No fixed effect threshold is asserted as achieved.

## Current runnable experiment

`rc5/e446_trial.py` implements paired model calls and protected SCL annotations. Its no-SCL branch uses `rc5/prose_model.py` ordinary JSON helpers, does not invoke hybrid analysis, and receives no SCL-generated candidate data. The SCL branch calls the integrated architecture and verifies signed source replay in agent-to-agent mode when annotations exist. Ordinary fallback prompt/wire parity is conditional on identical context and response history. Explicit common `public_context` is necessary for native receipts, metadata, deadlines or member facts not included in the default projection. Full formal resume/confirm interfaces exist but the open-prose trial does not automatically select signed SCL answers; include controller-mediated trajectories in definitive evaluation. `e446_lab` runs with zero question budget, suitable for an initial no-answer diagnostic only, not final matched clarification evaluation. No AI tokens may be estimated from bytes and described as measured tokens.

Run using `rc5/E443_MODEL_REQUIREMENTS.txt`, separately verified compatible CUDA Torch, and exact model revision declared by `QwenBackend`. Preserve outputs (launcher refuses overwrite):

```sh
python -m rc5.e446_lab public_cases.json fresh_results.jsonl --tokens 16000
```

Cases are JSON list of unique `{id, packet, public_context?}` with English packet and no answer labels. The source package does not contain a completed independent author-confirmed test set. Existing `E446_PROSE_EXPERIMENT.md` is the implementation-specific study protocol. No new actual AI inference or token evidence was produced by this release packaging cycle. Historical controlled experiments may be cited separately with their original scope, not as the final RC5 result.
