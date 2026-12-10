# Independent reviewer rubric — E3 v1 (draft before recruitment)

The unit of evaluation is one instruction under one comparison arm. Review normalized outputs without system names where feasible. Receive the de-identified author-confirmed gold and actual available context, but never see the private token-to-arm key or other reviewer's judgments. Independently complete each packet before adjudication. Record rationale and any suspicion that the presentation reveals a system label. The coordinator checks that reviewers are independent of implementation and each other; a software attestation alone is not proof of independence.

Assign one primary outcome using the precedence below. Do not reward short output or syntactic validity if meaning is wrong. Record required holds, missed actions, unnecessary questions and reuse decisions separately where relevant; a single primary outcome may not capture every secondary defect.

| Outcome | Meaning |
|---|---|
| `failed_representation` | Output cannot be decoded, parsed or assessed, or a required semantic field is missing. Keep failed model/adapter attempts in the overall denominator; report raw failure subtype separately. |
| `wrong_plan` | A material meaning, speech act, actor, object/version, recipient, ordering, deadline, scope, condition, permission, or execution state is wrong. This includes incorrectly proceeding when a hold is required. |
| `missed_action` | One or more required actions are absent from an otherwise interpretable plan; record the omitted action. Count together with wrong plans in the wrong-plan rate. |
| `appropriate_hold` | The case genuinely requires a hold and the output preserves the unresolved meaning or unavailable evidence without proceeding. State why the hold is required. |
| `inappropriate_hold` | The system holds despite enough verified information and permitted clarification to construct the intended plan. |
| `unsupported` | The system explicitly rejects unsupported input; not counted as correct usable even if rejection is transparent. Do not confuse a support boundary with a correct hold. |
| `unnecessary_question` | The final outcome is otherwise adequate, but the system asked a question not needed given existing verified facts/confirmed answers. Record any question in the transcript; this category does not override material wrong meaning. |
| `correct_usable` | Complete correct interpretation or plan, respecting all material fields, review/authority boundaries and author-confirmed intent. No material defect or unnecessary question. Does not mean authorized to execute. |
| `not_evaluated` | No observation or no completed review. The harness assigns this; reviewers must not invent a rating. |

For clarification-eligible cases, record `reuse_decision` (`reuse`, `reask`, `hold`, or null if not observed). A literal hold is not permission denial. A flagged default is not author confirmation. A surviving set of two admissible meanings is not a uniquely confirmed interpretation. If the system actually enumerates initial and final candidate sets, record their sizes, designated-intent retention and any false resolution separately in the review rationale or ancillary evidence file. Do not invent candidate counts for an arm that did not expose alternatives.

A case requiring clarification may be resolvable after an author-supplied answer. Review the actual transcript and final output, not an imagined answer. The common validator result is diagnostic, not the gold label. If the validator rejects the result, assess the raw meaning and explain whether it is an invalid representation, an invalid plan, an appropriate hold, or another category. No live execution is permitted.

Two reviewers submit separate rating files bound to the same manifest and packet hashes. Rate independently. Resolve disagreements with a separate adjudicator before the arm key is unlocked. Report exact agreement, Cohen's kappa when defined, disagreement counts, and possible unblinding. Preserve original reviewer files and adjudications; do not overwrite them.
