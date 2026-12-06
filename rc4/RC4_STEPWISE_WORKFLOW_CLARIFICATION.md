# RC4: one question at a time for ambiguous workflows

This review-only dialogue sits over the bounded English translator. It
shows a question about one decision rather than a menu of full workflows.
It preserves differing intended operations, objects, timing or permissions;
confirmation of an interpretation is not authorization or execution.

- At an explicit read time, “after the share” can constrain scheduled order
  alone or additionally require that the earlier share actually succeeds.
  The two readings are kept separate even when the share succeeds in one
  example. A read time is not invented. “45 minutes after the share” without
  a clear anchor asks for a scheduled timestamp or a trusted completion-time
  event; no dynamic waiting or rescheduling is implemented here.
- Deadline and condition scope are asked about before trigger, operation, or
  object in this policy. A choice gives the affected steps, a short
  consequence, and any static exclusive-cutoff conflict shared by all
  interpretations under that choice. If every interpretation left has a
  literal deadline conflict, the dialogue asks for a timing revision before
  asking unrelated questions. It does not silently choose the feasible
  alternative, move the time, or use grants to infer intent.
- Only exactly equal canonical *structured paragraphs* are grouped together.
  The original alternative labels remain recorded. Equal projected effects
  in one snapshot are not a basis to merge different IDs, dependencies or
  constraints. The choice is bound to the source and currently remaining
  interpretations; stale answers, answers out of order and options not
  offered are refused.
- Once one meaning remains, explicitly confirm its current dialogue digest
  to enter the existing planner review. It still checks time, scope and the
  supplied snapshot; approval and execution remain separate. Only local
  signed synthetic simulations exercise the later effects in test evidence.

## Try it

    python -B -m core080.workflow_clarification_rc4 rc4_examples/workflow_clarification.txt --operations rc4_examples/english_operations.json

Save the ordered answers as JSON, using the question ID and each offered
option ID, with one record like:

    [{"question_id":"<current question id>","option_id":"option1"}]

Pass that file with '--answers' for the next question. Once the dialogue
returns 'confirm_interpretation', add '--confirm-digest <dialogue_digest>'
and '--snapshot rc4_examples/snapshot.json' to obtain the existing review.
No confirmation flag creates a real permission or performs the workflow.

The release demo covers coupled deadline and trigger scopes, deadline and
document choices, aliases of an exactly identical paragraph, time conflicts
without irrelevant follow-up, and a fictional failed-share scenario where
the two trigger readings actually differ.

    python -B rc4_workflow_clarification_demo.py --output /tmp/rc4-clarification.json
