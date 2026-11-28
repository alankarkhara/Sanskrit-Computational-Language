# SCL — machine audit and task-centred evaluation (2026-10-24)

## Principle
SCL is evaluated as a formal AI task contract and multi-agent exchange language, with a simple user-facing interface. Python/C++/Java performance comparisons are not evaluation targets. The primary baseline is **ordinary AI task requests**, with a secondary baseline of structured task forms.

## Executed verification
- `python -m unittest discover -s tests -q`: 460/460 tests passed.
- `python publication/release_gate.py`: passed historical release gate.
- `python publication/machine_task_audit.py`: 48/48 bounded checks over six immutable documents passed.
- No Lean/Coq toolchain available, no machine-checked universal proof; bounded executable tests cannot establish universal correctness.

## What the task protocol resolves
The accepted formal contract names an exact object digest, the operation and output type, the requester and executor, scoped grants, an expiration and replay nonce, and a signed result. Once this is fully supplied, message interpretation is deterministic **for the restricted token-count task**.

## What it does not resolve
- Translating free-form user language into one contract (and identifying unintended assumptions).
- The distinction between 'words' and Unicode-whitespace-delimited tokens.
- A user-friendly experience for someone unfamiliar with any programming language.
- Generalized summaries, sending emails, document research, or other action types.
- Human study evidence on ease-of-use or reduced mistakes.
- Full cryptographic trust provisioning and machine-checked proofs.

## Task-first benchmark design (future empirical study)
1. Recruit nonprogrammers and give representative AI tasks, not programming exercises.
2. Conditions: (A) ordinary conversational AI requests; (B) structured task fields; (C) guided natural-language-to-SCL workflow with targeted clarification, contract preview and explicit approval.
3. Randomize task order; identical AI agent capabilities and tools; normalize time and access.
4. Measure independent rater-scored intention fidelity, unintended external actions, ambiguity clarification rates, task success, time to task, user corrections, confidence calibration, and subjective usability.
5. Separate: source intent -> draft contract (translation), contract validation, permission checks, task execution, signed result verification.
6. Include adversarial prompts, misleading object names, unclear pronouns, omitted destinations, evolving consent, and ambiguous 'words' metrics.
7. Record unresolved ambiguity as `needs_clarification`, not as a fabricated default; never execute an external-effect task without confirmed approval.

## Five illustrative requests, not a benchmark result
- 'Count the words in document42' requires a verified object reference and tokenization policy.
- 'Summarize this file' requires an exact file, source scope and summary criteria.
- 'Send the report to the client' requires identified report, recipient, destination and approval.
- 'Review the code' requires a version and review criteria.
- 'Add 19 and 23' has clear arithmetic, but agent/authority metadata still comes from the system.
These are manually identified gaps, *not* an observed improvement relative to a baseline.

## Human-facing architecture requirement
Natural-language request -> proposed SCL contract -> focused clarifications -> readable contract preview -> informed approval -> signed execution -> independently checked result. The system may generate the contract, but must not infer unsupported authority or claim that formalizing a sentence makes its real-world referents true.

## Assurance decision
SCL v0.8.9 is a bounded, deterministic executable prototype with documented security assumptions. A full machine-checked semantics and live nonprogrammer usability evaluation remain uncompleted.
