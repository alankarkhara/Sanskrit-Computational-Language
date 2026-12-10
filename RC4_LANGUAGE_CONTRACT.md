# RC4 language contract and release scope

SCL's goal is to let people and agents exchange computational intent in a form
that can be checked, clarified, and replayed. Its Pāṇinian-inspired controlled
representation makes roles, references, time, scope and conditions explicit.
SCL does not need to understand unrestricted prose to do that.

## What belongs in the release gate

- **Represent intent.** Preserve typed identities, scope, temporal anchors,
  conditions and dependencies in the supported controlled language.
- **Do not guess when a supported input is ambiguous.** Return the applicable
  choices and a targeted question. Do not count a clarification or a rejection
  as a correct full interpretation of unrestricted prose.
- **Separate review from authority.** Review has no effects. A reviewed plan does
  not itself confer a grant. Simulated effects require valid approvals and
  policy checks on the frozen plan and snapshot. A failed prerequisite blocks
  its dependents. Replay must detect altered results.
- **Keep natural-language intake optional.** Use prose to propose review
  candidates or request clarification, not as an execution language. A bounded
  approved lowering path is separate from general review and never authorizes
  execution. Unsupported cases can be left unlowered or rewritten in SCL.

## How to read 100%

Run `python -B verify_rc4.py --output ../rc4-verify`. The verifier includes a
fail-closed, 17-check controlled workflow contract, using the native CLI and
synthetic signatures. See `language-contract.json` and `regression.log` in the
output directory. Every prescribed result is required. A denied effect is only
a pass in a test that explicitly requires denial; a supported, authorized
example must actually complete in the simulator and replay exactly.

Keep the existing regressions, including prose-review boundary checks. Report
independent prose generalization separately; no literary attribution score has
been promoted, dropped from a denominator, or relabeled as a pass. The narrow
17-check contract and full regression suite are evidence for the specified
candidate, not proof that every native program or arbitrary paragraph will
work or that deployment to a real service is authorized.
