# SCL constitutional development goals — v0.8.6

## Mission
Build a **programming language** with precise parsing, typed semantic roles, deterministically scoped rules, explicitly defined effects/resources, and checkable compiler evidence, inspired by computational principles of Sanskrit grammar. **Do not** conflate SCL with transcription, literary parsing, Sanskrit grammatical completeness, or AI training.

## Normative principles
1. **Unique meaning in declared fragment**: one canonical parse and type interpretation for accepted programs; unsupported constructs are rejected. This is a *design requirement*, not an independently proved theorem for the entire implementation.
2. **Explicit roles**: static roles on function arguments; disallow silent positional reinterpretation.
3. **Explicit contextual rules**: inheritance, scope, exception priority, visibility and conflict rejection for allowed compiler rewrites. Classical sūtras are inspirations, not automatic guarantees.
4. **Observation-qualified compiler assurance**: values, failures, output prefixes and step budgets must be distinguished. Never assert universal resource preservation on the basis of finite tests.
5. **Small independent checker**: independent executable validation of restricted compiler evidence; full Lean proof is still open.
6. **Native SCL source for agents**: the native two-party dialogue example is SCL, but it is a *scripted*, finite arithmetic protocol, not communication between independently running models.
7. **Backwards compatibility**: historical sources and tests stay available as an optional legacy/linguistic layer; the new core is the normative research target.
8. **Fail closed**: unsupported roles, evidence, rules and syntax are errors.

## Non-goals
No mandatory analysis of Sanskrit texts, no claim to implement all 4,000 Pāṇinian rules, no transcription benchmarks as release gates, no unsupported claims of superiority to Python/C/C++/Java, no claim that a checked assertion must correspond to an externally true empirical fact.

## Architecture
`core080/` is the modern strict language, native agent code, resource model, and independent executable verifier. `scl.py`, `grammar/`, `morphology/` and older modules remain backward-compatible experimental/linguistic tools, not dependencies of the strict core's language design.
