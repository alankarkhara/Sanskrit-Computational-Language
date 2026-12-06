# RC4 selection, guards, and precision

This unpublished RC4 revision addresses the gaps surfaced by the frozen contrast evaluation. It does not change the meaning of an inclusive deadline or exclusive window, and it makes no new claim about free-form prose translation.

## Object selection

- Exactly N requires a positive integer count. A reviewed list of distinct exact IDs can be supplied. Otherwise, RC4 asks which exact set to use when there are at most 16 possible sets. Above that cap it requires explicit IDs instead of cutting off alternatives or guessing.
- Any means one under an explicit policy. The supported policy, first_by_id, chooses the lexically first registered ID from the frozen eligible set, computed using the exact type, action grant, snapshot custody, and any bound clause context. An omitted policy requires affirmative confirmation even when only one policy or object is available. No eligible objects means no plan.
- These rules do not create grants. They select an immutable set of targets for review. A later custody or condition change can deny execution; it never triggers an unapproved substitute. Exactly N means N intended targets, not a guaranteed count of successful effects.

Native examples: (karma (niyatasaṃkhyā Document 2 (sūcī noteA noteB))) and (karma (yathāyogyam Document first_by_id)).

## Compound conditions

Structured all/any/not and native sarvaśarta/ekāpiśarta/viparītaśarta support bounded Strong Kleene logic. The reviewer validates every branch, including branches that cannot affect the result. A known false may decide a conjunction with an unknown; a known true may decide a disjunction with an unknown. Negating unknown does not make it true. If an unknown trusted fact can still affect whether a step runs, review asks for evidence rather than guessing. Time-ordered outcome tests only consume terminal results of a previous scheduled step; they do not read provisional or unsigned events.

## Exact precision

Each precision operation requires an exact number and an explicit integer count of decimal places from 0 through 32. Half-even rounds to nearest with exact ties toward the even retained digit; half-away rounds ties away from zero; truncate drops excess places toward zero (not floor). The result remains an exact rational or integer, not a printed decimal formatting template. A bare round call is refused with a message asking for an explicit scale and tie policy.

| Input at two decimal places | Operation | Result |
|---|---|---|
| 0.265 | round_half_even / samāntanikaṭīkaraṇa | 0.26 exactly |
| 0.265 | round_half_away / dūrāntanikaṭīkaraṇa | 0.27 exactly |
| −0.279 | truncate / śūnyābhimukhacheda | −0.27 exactly |

The Sanskrit handles are modern SCL labels. Native vocabulary remains scoped; no implicit rounding is introduced into ordinary exact arithmetic.

## Run

    python paragraph_rc4_cli.py rc4_examples/selection_guard.scl rc4_examples/snapshot_selection.json
    python -m core080.math_compute_rc4 run rc4_examples/rounding.scl
    python validation_rc4/validate_contrast.py
    python verify_rc4.py

The regression runner uses the original byte-identical 39 fixtures, declares eight expectation changes for the newly implemented features or improved messages, and checks two answered clarifications. This is a regression after implementation, not an independent held-out study. It separately verifies synthetic authorizations and replay.
