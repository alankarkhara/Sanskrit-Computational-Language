# Experimental protocol: communication with versus without SCL

## Research question

Does the complete integrated SCL system — its Pāṇinian-inspired grammar, SCL sentence/paragraph rules, temporal/reference/quantified constraints, clarification and verification — reduce consequential ambiguity compared with ordinary AI communication without SCL? Equal actual model-token use or equal message size is acceptable. Compression is not a release acceptance target.

Only two arms in the principal experiment:

1. **No-SCL JSON**: model receives original English and the common public factual context. It reasons using its own language capabilities, produces ordinary typed JSON, and may request author clarification. `no_scl_model.py` imports only the Python standard library. It performs structural JSON validation; it never calls, imports or receives output from an SCL grammatical or semantic engine. No SCL-derived proposal, role analysis, candidate answer or protected decision is supplied to the raw JSON arm. The agent is not prohibited from ordinary grammatical reasoning.
2. **Integrated SCL**: the same English and factual context enter the active integrated gateway. The locally installed SCL lexicon/rules are part of the intervention. The system retains full admitted candidates, signed source corrections and candidate-bound clarifications, and verifies its native handoff. The same pinned model may provide the downstream advisory output; it cannot overwrite protected semantics. Unsupported source remains unsupported, not magically translated or re-labelled correct. Any future model-proposed native translation requires separate verified author confirmation before acceptance.

Two communication modes:

- Human → agent: one original instruction, matched total question and token budgets; JSON uses the actual model for interpretation, SCL uses the integrated engine plus downstream model. Preserve protected result and model-generated response separately.
- Agent → agent: sender conveys the interpreted instruction, then a separate receiver processes the message. JSON sender can include the original English and confirmed answers; no intentional withholding of source. The raw receiver sees the message and same public factual context, never SCL outputs. SCL sends a signed source-replay envelope and the receiver independently reconstructs; downstream model output is advisory. This is a local handoff protocol and separately invoked model, not a live distributed deployment.

The experiment measures system-level effectiveness of the entire SCL architecture. It does not claim that a mathematical serialization format alone is less expressive. Do not add a JSON arm with SCL tools to this principal experiment.

## Matched conditions

Freeze case text, context, expected legitimate meanings, independently confirmed clarification answers and assessment rubric before results. No gold/reference labels in model-facing packets. `public_context` exposes identical factual identities, versions, known pronouns, facts, clock, zone and addressee. SCL-specific lexemes are installed language machinery, not extra hidden intent. The live runner rejects opaque native receipt/member-fact inputs until both arms can receive an equivalent human-readable evidence description. No real external action is taken.

Default limits: 16,000 total input+generated tokens and two author questions per case/mode/arm. Questions draw from the same private author-answer map only when actually requested, and missing answers remain unavailable. Raw JSON uses freely reasoned question text and an addressable field. SCL chooses exact available partitions. Preserve unasked, unanswered, invalid and missing cases. No retries or replacement models without recorded protocol revision. The backend is Qwen/Qwen2.5-3B-Instruct at `aa8e72537993ba99e69dfaafa59ed015b17504d1`, FP16, greedy, Transformers 4.57.3. Each model request is a fresh call with explicit prompt; count actual chat-template input and generated token IDs. Do not count local computation as model tokens.

## Scoring

Use a common **semantic projection**: ordered events, operation, identity/version roles, force/intent, schedule, success/order dependencies, conditional/deadline scope, distribution mode, modifiers, and subordinate relations. A raw JSON candidate and a protected SCL candidate are scored on the same fields; native derivation witnesses are separate evidence, not required JSON content. `score` does exact normalized candidate-set comparisons; normalization changes only unordered candidate/role collections, not semantic values. Equivalent but differently written guard trees and ambiguous reference labels require blinded semantic adjudication. Exact projection conformity is not a substitute for independently confirmed human intent.

Retain full planned denominator by case × mode × arm. Report exact complete candidate-set match; missing valid alternatives; incompatible alternatives; false uniqueness; unsupported, invalid, failed, appropriate hold/clarification and missing cases as distinct. Report raw model proposal outcomes separately from protected SCL outcomes. A reduction in candidate count is not a success if a legitimate meaning was eliminated. Independent reviewers must distinguish a substantive error from a policy/applicability disagreement. Report paired gains/losses and correlated case families, not treating repeated modes as independent observations.

Token accounting: record actual input/output token IDs and totals for every model call, including clarification and handoff; unmeasured token values remain null. For agent handoffs additionally record message UTF-8 bytes, tokenizer count of the wire itself (not the same as total model tokens), public context synchronization bytes separately, and summed model wall time. Do not require SCL size reduction. Semantic efficiency = 1000 × verified correct interpretations / total actual model tokens, only when both quantities are measured and coverage reported. No simulated tokens are evidence.

## Immediate development and live evaluation

`integration_examples/historical_40.json` is the prior targeted regression with a declared development registry; its reference labels are in the separate evidence package. It is not a held-out comparison. `integration_examples/no_scl_pilot_public.json` is a newly authored diagnostic case set, not independently authored human data. It includes known unsupported possibilities rather than cherry-picking successes. Freeze an independently reviewed reference file separately before the live run; do not generate gold from SCL's output. The included cases have no independently established author answers. In the absence of answers, preserve uncertainty. The earlier external AI panel and older no-tool E2 results are historical evidence, not measurements of E4.44.

```bash
PYTHONTZPATH='' python -B -m rc5.no_scl_trial rc5/integration_examples/no_scl_pilot_public.json new_actual_results.jsonl --tokens 16000 --questions 2
python -B -m rc5.no_scl_score new_actual_results.jsonl independently_adjudicated_reference.json rc5/integration_examples/no_scl_pilot_public.json new_scores.json
```

The reference JSON is a list of `{id,status,candidates}` using the public semantic schema in `no_scl_model.SCHEMA_GUIDE`. It must be constructed independently and kept private. The scorer reports strict outcomes; final scientific conclusions require independent technical review and explicit uncertainty. The current environment lacks Transformers and CUDA/model weights, so the live model benchmark has not run here. The contract tests use labelled fixtures, not inference results.
