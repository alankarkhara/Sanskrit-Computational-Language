# E2.1 protected semantic decisions (development only)
The bounded E2 component is called on the source and evidence, without the expected label. A strict family-specific output contract and context digest bind the review record. The receiver recomputes the component against separately supplied current trusted context; model proposals are diagnostic only. Invalid or changed records hold; revisions require explicit reevaluation. No authority or execution is granted. A digest is not authentication and this mechanism assumes trusted context, code and component; it cannot guarantee correct parsing or evidence completeness. Review protection binds the full context, so unrelated context changes require revalidation of the review record; this is separate from selective clarification reuse inside the component.

## New SCL policies (bounded E2 interface, not Paninian rules)
- RC5-W-DECISION-PROTECT: preserve validated component result.
- RC5-W-DECISION-REVISE: explicit recomputation on changed context.
- RC5-W-EXPLANATION-SEPARATE: optional model proposal is diagnostic, never a decision override; human-facing explanation generation is not implemented.
- RC5-W-STATUS-PRESERVE: exact status preservation.
- RC5-W-OUTPUT-CONTRACT: family-specific required fields and bounded type checks.
- RC5-W-HOLD-PRESERVE: preserve hold decisions; invalid record fails closed.

## Reproduce
From archive root, with pinned RC4 dependency installed:
```
python -B -m unittest rc5.test_protected_decision -q
python -B -m unittest discover -s rc5 -p 'test_*.py' -q
python -B -m rc5.e21_benchmark --csv rc5/e21_evidence/E2_outcomes_700.csv --output e21_fresh.json
```
Both matched protected arms use the same record and JSON round-trip; this is not a native SCL transport comparison. The historical CSV is joined on case ID and arm, with expected status checked; historical raw prompts and responses were not available in this execution. This is a deterministic comparison to reported historical outcomes, not replay of raw model outputs or an independent test. Both arms: 140/140 correct, including 24/24 required literal holds; historical 67 correct, 43 wrong, 30 output failures per arm. Zero new inference calls. Nine new unit methods, 60 total RC5 unit methods passed. Inherited suite invocation timed out with no final count, not a fresh pass. The E2 development cases remain reused and nonindependent. E2.2 constrained generation, complete RC4 adapter, multi-turn evaluation, ablation, held-out validation and full release gate remain unfinished. No publication.
