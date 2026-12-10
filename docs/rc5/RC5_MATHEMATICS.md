# Mathematical and formal architecture

## Restricted formal foundations

The original project includes a typed operational semantics, a numerical/Boolean fragment, local progress/preservation/termination arguments under their stated assumptions, and a first-order rewrite kernel with critical-pair generation, finite reachable-state search and joinability checks. See `FORMAL_SEMANTICS.md`, `PROOF_FOUNDATION.md`, `README_FORMAL.md`, `proof_kernel/numeric.py`, `rewrites.py`, `confluence.py`, `symbolic.py`, and `integration.py`. The restricted numerical checker verifies local derivations. The symbolic checker compares the admitted canonical polynomial fragment. The confluence checker applies only to validated restricted rewrite systems and returns failure/unknown when its conditions or resource limits are not met. None proves all Python implementations correct, all SCL programs terminating, or all natural-language instructions unambiguous. `formal/F0.lean` is a mechanization candidate; its historical README explicitly says it has not been machine checked. This release did not run Lean.

## Computational language

The native math interpreter accepts `gaṇanā` blocks with admitted `upayoga` imports, typed bounded literals, variables, functions, `darśaya`, checks and conditional expressions. It avoids Python evaluation and arbitrary imports. The runtime in `core080/math_compute_rc4.py` enforces 65,536 source bytes, 32 expression depth, 4,096 nodes, 20,000 steps, 256-bit integer budget and bounded text/list/report sizes in the documented implementation. The RC5 expression and workflow adapters have their own limits; never assume all bounds are interchangeable. Exact rational arithmetic uses `Fraction`; decimal and rounding operations retain specified semantics. Division by zero, incompatible types and unauthorized operations fail under the profile, not by implicit coercion.

Two native packages: `gaṇita` (mathematical) and `saṅgaṇana` (computational). Actual `vocabulary()` inventory: 41 terms, 35 canonical operators, 37 aliases, four reference-only terms (`karaṇasūtra`, `cararāśi`, `upapatti`, `avakalaja`). Historical Sanskrit lexical attestations or modern SCL technical labels are distinct from runtime semantics. [MATH_VOCABULARY.json](MATH_VOCABULARY.json) contains all canonical operators, aliases, source metadata and status.

| Domain | Canonical operators |
|---|---|
| Arithmetic | add, subtract, multiply, divide, modulo, gcd, lcm, power |
| Relations | equal, less_than, less_or_equal |
| Linear algebra/statistics | dot, matrix_multiply, determinant, solve_linear, mean, median |
| Precision | round_half_away, round_half_even, truncate |
| Boolean | bool_and, bool_or, bool_not, bool_xor |
| Sequences | sequence_concat, sequence_count, sequence_distinct, sequence_index, sequence_range, sequence_slice, sequence_sort |
| Sets | set_contains, set_difference, set_intersection, set_union |

Example native pure computation (no external effects):

```scl
(gaṇanā example (upayoga gaṇita) (darśaya result (divide 7 5)))
```

Run `python -m core080.math_compute_rc4 run rc4_examples/math_compute.scl` for the preserved example. `python -m core080.math_compute_rc4 vocabulary` reproduces the registry. Use `certify`/`verify` for source-bound computation replay according to the existing CLI. Direct pure interpreter calls are not transaction permissions.

## Integrated RC5 computation

P5.11 `e421_compute.py` binds a reviewed exact actor/object event to a typed computation task, operator and program digest; requires an independently signed permit. P5.12 `e422_expression.py` supports nested bounded expressions. P5.13 `e423_workflow.py` binds result dependencies. `e424_cache.py` binds cache premises, `e425_parallel.py` handles bounded dependency/parallel graphs, `e426_control.py` checks conditional branch/merge results. P5.16 `e427_authority.py` supplies local single-use permits. E4.45 `e445_gateway.py` handles controlled English forms (add/subtract/multiply/divide/power and selected explicit step references); advanced native operations remain callable separately. Mathematical workflow certificates and verified external operational effects are different things. No unrestricted mathematical word-problem solver or arbitrary mixed math/transactional execution is established. The public API separates review, execution authorization, computation, result verification and trusted context.

## Evidence

See `tests/test_math_compute_rc4.py`, `tests/test_math_ops_rc4.py`, `rc5/test_e421_compute.py`–`test_e427_authority.py`, `test_e445_gateway.py` for deterministic checks and the validation document for fresh execution counts.
