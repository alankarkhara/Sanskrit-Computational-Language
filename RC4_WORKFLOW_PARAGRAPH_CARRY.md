# RC4: source-traced paragraph carry for workflow review

This feature operates on bounded English directives and the existing native
paragraph reviewer. It proposes what the text could mean, requires explicit
selection against the reviewed trace, and never signs, schedules, or dispatches
real actions. It is an SCL paragraph extension, inspired by the distinction
between a governing scope and what carries forward in a grammatical rule set.

## What carries, and why it stops

- **Actor.** "Then have the same actor..." carries the previous step's
  resolved actor, not its recipient or another prior participant. It
  requires an explicit connection within the same paragraph and a named
  origin. The trace records the original actor span, every carried step,
  and where carry ends. A blank paragraph boundary clears implicit
  actor carry; object antecedents remain candidates for the normal explicit
  translation review. Explicitly named dependencies remain valid.
- **Conditions and deadlines.** An initial named-fact condition or exact
  ISO-offset "before" cutoff can govern its own directive or a longer span
  of connected steps in the same paragraph. The translator enumerates the
  admitted scopes and asks when they differ. Each candidate names its origin,
  which steps inherit it and whether carry ends by chosen scope, a blank
  paragraph, lack of continuation, new explicit same-field source, or end
  of text. "For this step only" expressly limits a deadline to its own step.
  These are finite controlled-language conventions, not claims about
  all English prose or automatic scope recovery.
- **Explicit exceptions.** Native SCL supports the new inheritable
  field 'antima' (exclusive deadline). A named exception can replace just
  that field for a contained step. It does not cancel another constraint,
  remove a success dependency or create a grant. Existing time windows
  intersect with the deadline; retries at or beyond the limit fail review.
- **Success and authority.** "After step 1 succeeds" retains its existing
  success dependency, separately from the nominal schedule. A textual
  claim of success is not a trusted outcome. The underlying execution
  stage still requires explicit approval and checks grants/custody. One
  demonstration uses public test keys and a fictional snapshot to show
  that a denied share blocks the read, even when the interpretation was
  explicitly selected and that synthetic plan signed.

## Try the bounded English example

    python -B -m core080.english_prose_rc4 rc4_examples/workflow_paragraph_deadline.txt --operations rc4_examples/english_operations.json

Use the returned translation fingerprint and a reading ID as required by
the existing English review command, with the matching snapshot and
operations. The demo below contains the same example, the explicit case,
the no-permission control and the named native exception. The deadline
is exclusive, so a read at 18:15 cannot inherit a cutoff at 18:00.

    python -B rc4_workflow_carry_demo.py --output /tmp/scl-workflow-carry.json

No paragraph or translation from this feature is real-world execution.
The release includes ten workflow demonstrations plus regression checks
on exact spans, stale review, explicit scope, retry limits, and reset
boundaries.

For ordered questions with explicit consequences, see [RC4_STEPWISE_WORKFLOW_CLARIFICATION.md](RC4_STEPWISE_WORKFLOW_CLARIFICATION.md).
