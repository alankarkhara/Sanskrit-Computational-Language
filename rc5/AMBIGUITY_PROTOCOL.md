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
