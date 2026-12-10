# RC5 ambiguity resolution: a 30-case controlled experiment

**Endpoint:** correctly confirmed meaning after a distinguishing clarification.
**Comparison:** the original English requests without SCL versus the same requests with annotations from the RC5 research build and an experimental repair to the wording of deadline-scope questions.

![Confirmed resolutions without SCL versus with the repaired RC5 display: ChatGPT 24 versus 30, Grok 20 versus 29, and Meta AI 19 versus 30, out of 30 each.](ambiguity-resolution-30.png)

| Model interface | Without SCL (saved baseline) | With repaired RC5 display (new run) | Paired gains | Paired losses |
|---|---:|---:|---:|---:|
| ChatGPT (default web mode) | 24/30 | 30/30 | 6 | 0 |
| Grok (Expert) | 20/30 | 29/30 | 9 | 0 |
| Meta AI (Instant) | 19/30 | 30/30 | 11 | 0 |

[Download case-level resolution outcomes (CSV)](ambiguity-resolution-30.csv).

## Method

Each model reviewed the same 30 frozen fictional cases (C001–C030), spanning deadline scope, conditional scope, the meaning of “send,” and document-version reference. The saved unassisted run supplied the original English and context without annotations. The later assisted run used the same cases in fresh chats with RC5 annotations. The display repair changed only the text of the question on six deadline-scope cases. It asked whether the cutoff applied to sharing alone or to both sharing and reading; the protected candidate meanings did not change. The other 24 annotated prompt lines were unchanged from the earlier assisted run.

A follow-up supplied the same scripted user clarification per case if the model asked a question that distinguished the readings without choosing an unsupported meaning. A correct final interpretation counted regardless of whether the model explicitly used or mentioned SCL. A correct guess without confirmation did not count. One AI-assisted adjudicator scored the answers with model and arm labels withheld. All 90 new initial replies and all 90 follow-ups were available; no observations were excluded. The underlying model checkpoints were not exposed in the interfaces.

## What the result shows

The repaired-display run confirmed the intended meaning on 89 of 90 model–case outcomes, compared with 63 of 90 in the saved unassisted run. These are repeated observations of 30 distinct cases, not 90 independent cases. Grok's one miss (C017) found the intended scope but relaxed “before 11:00” to “by 11:00,” allowing the share at the strict cutoff; that changed a material requirement.

This was a descriptive comparison across runs, not a counterbalanced study. It does not isolate the effect of the wording repair, independently confirm human intent, or establish performance on unrestricted English. The separate 12-case deadline experiment is not included. The tested display repair is exposed in this source candidate through `rc5.e446_hybrid.review_for_display`; earlier RC5 development archives need not expose that wording. No actual actions were performed, and the endpoint does not measure authorization or execution.
