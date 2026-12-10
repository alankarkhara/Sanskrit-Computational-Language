# RC4 English time anchors and scenario scope

    python -m core080.clause_interpretation_rc4 rc4_examples/english_time_worlds_review.txt

The new `time_world_review` structurally separates time references and propositions in the narrator's account:

- Earlier and later attitudes have separate source anchors. Narrative “now” is not the system's current time.
- “Years ago” is relative to narration, not to runtime or necessarily the previous event. A named century is a different type of anchor. Contextual arrival can help localize the narration, but it is not taken as a dated timestamp. An abbreviated date heading is source text, not an inferred year or time zone.
- Instructions inside a report can retain the stated speaker, addressee, condition, and consequence; none of the events are verified, and a pronoun in the consequence is not automatically an authenticated actor. An ordinary report can retain its addressee without resolving the embedded subject.
- A wish to revise an earlier choice under an unreal premise is separated from current intent. A demonstrative can borrow a bounded antecedent from the preceding sentence if the frame supports it.
- A supported “too soon / too late” pair produces two possible outcomes tied to the same described timing decision. No actual branch is chosen.

The SCL `prose_event_world` rule labels the distinction between asserted-in-text, reported, conditional and hypothetical evidence. No output permits execution, confirms truth, or retroactively creates an event. Novel framing remains unsupported. The 15 developer-authored checks were frozen before code; they supplement, rather than change, the strict 32-target English rubric.
