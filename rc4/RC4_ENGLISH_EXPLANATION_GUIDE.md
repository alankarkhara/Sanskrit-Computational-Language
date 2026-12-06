# RC4 English explanation and quantity review

    python -m core080.clause_interpretation_rc4 rc4_examples/english_explanation_review.txt

The clause reviewer returns an `explanation_review` evidence layer:

- **Association does not prove cause.** A passage may portray people mentally connecting two things and explicitly admit there may be no real connection. A metaphor remains an analogy, not a physical identity.
- **A scoped exception qualifies its reason.** The exception does not become a free-standing factual claim or cancel the entire preceding statement.
- **Prior belief can shape reception.** A story may appeal to an existing prejudice; that does not reverse the direction or verify the story.
- **A cause, mechanism and effect stay separate.** Two parenthesized length units can describe one stated upper magnitude, not two independent effects. Exact rational conversion reports exact match, compatible rounding, or inconsistency. Trailing zeros may be nonsignificant, so overlapping intervals imply only compatibility, not exact equality. Different dimensions and absent cause anchors are not matched.
- **A goal is not a fact.** Research purpose, a qualified explanatory claim, and a comparative use are separately typed.

The native SCL `explanatory_claim_kind` rule distinguishes objectives, analogy or association, qualified explanation, asserted causal relation and other claims. Source spans and their boundaries remain visible. These are finite review-only frames, not a general causal reasoner, proof of the claims, or workflow authorization. Fifteen developer-authored controls were pre-frozen and are not counted in the 32-passage benchmark.
