# RC4 English reference chains: review only

    python -m core080.clause_interpretation_rc4 rc4_examples/english_reference_chains_review.txt

The clause reader exposes `reference_chain_review` alongside its earlier `reference_review` and `normative_review`. Source offsets are retained for the referent, mentions, and the supporting constraints. Candidate chains do not prove identity in the world and never add a workflow action.

The bounded local rule requires evidence in one scope and exactly one nonconflicting destination. The recognizers cover:

- object introductions with an author or title-page context, where the same author is explicitly repeated in the attributed speech; competing introductions, paragraph breaks, and a changed author abstain;
- a narrator introducing and later identifying a single approaching figure, retaining the observer as a distinct role;
- turning to a named person and addressing them in direct speech, while bounding a trailing exactly-once modifier to the supported coordinated action, not the entire speech or earlier oath;
- an explicit return to one topic person, separate from a person used for comparison in like/unlike clauses;
- an assisted event following a separate event done by the named participant with the same object, recording narrator-as-helper apart from the earlier actor.

These rules are local SCL discourse constraints, not historical Sanskrit inflections or a general English coreference solver. The quote reader abstains on conflicts, nesting, or missing closers in these frames. Other genres and constructions may remain unsupported; the previous targeted-clarification path remains separate. None of this grants authority.

The 14 developer-authored controls were frozen before editing the reader and test both positive and withheld readings. Their outcome is separate from the strict 32-passage exposed benchmark.
