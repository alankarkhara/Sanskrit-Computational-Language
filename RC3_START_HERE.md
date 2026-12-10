# Sanskrit Computational Language v1.0.0-rc.3

**Research release candidate · Apache-2.0 · Alankar Sukhdev Singh Khara**

RC3 links grammatical participant bindings to language-defined rules for reference, clarification, authority, ordered effects and verification. Native SCL functions decide over typed observations supplied by the host. A role analysis can identify the recipient of a Sanskrit giving clause; an SCL function checks whether the signed delivery record refers to that recipient and the chosen object. See SCL_OPERATIONAL_RULES.md for the functions and their executable checks.

## Start

    python -m pip install -r requirements-rc2.txt
    python core080_cli.py language/rc3_rules.scl
    python verify_rc3.py

For persistent reports use `python verify_rc3.py --output ../rc3-run` with a new directory. The gate checks the release manifest, regression suite, inherited RC2 checks, five original properties over the 384-case domain, clarification, ordered workflows, declarative verbs, typed objects, frozen records and the native rule certificate.

## Interfaces

| Capability | Entry point | Scope |
|---|---|---|
| Sanskrit and controlled English give/read | core080.rc3.submit, verified_report, preview_request | Two named Sanskrit participants, two linked clauses, registry-backed documents |
| Ordered document workflows | review_workflow, execute_workflow, replay_workflow | Explicit actors, per-step permissions, compound document operations |
| Typed workflows | review_objects, execute_objects, replay_objects | Structured participants and declared object types, observe/share/transfer effects |
| State predicates | evaluate_predicate | Trusted reviewer queries is_on and held_by at an initial or post-step snapshot |
| Operational rules | operational_rules and language/rc3_rules.scl | 15 SCL-authored rule entries and their native decision functions |

The public APIs above are in core080.rc3. Detailed examples are in RELEASE_RC3.md, WORKFLOW_START_HERE.md, DECLARATIVE_START_HERE.md and TYPED_OBJECTS_START_HERE.md. The predicate signature is evaluate_predicate(record, trusted_context, owner_keys, authority, query, after_step=n). Step zero is the initial snapshot. Example queries are {"predicate":"held_by","object":"sensor17","person":"Sita"} and {"predicate":"is_on","object":"sw"}. A query rejects an unverified record. Possession describes recorded custody. It does not establish legal ownership.

## Properties and scope

The five native properties concern nominal word order, identity preservation, blocking after failed delivery, durable delivery after a denied read, and replay agreement with the separately written finite reference. Run the gate to obtain case results, grouped property counts and counterexamples. Further suites test atomic publication by declared verbs, typed custody, permissions, explicit-input preservation and predicates across completed, denied and blocked steps.

Missing recipients in generalized giving requests now trigger a question. Unsolicited clarification values for explicit declarative arguments are rejected. To change an explicit choice submit a revised request for fresh review and approval.

Execution is local to a signed synthetic snapshot. The Sanskrit workflow frontend recognizes dadāti and paṭhati in its bounded fragment. Additional object types and state predicates use structured input. Translation uses exact supplied bilingual entries. Independent human annotation, unrestricted language understanding, physical sensor attestation and general proofs of the runtime are outside the reported verification.

Research materials, including the blind inputs and the earlier Colab experiment package, are under research/. Consult LICENSE, THIRD_PARTY_NOTICES.md and CITATION.cff for distribution and citation metadata. Earlier manifests document earlier stages. RC3_SHA256 is the complete payload manifest for this release, excluding itself.

## Verification record

The release engineering run exercised Python 3.12.16 and 3.13.5. The included regression logs record 660 tests on each. The native reference study found zero counterexamples in 384 resolved cases and all 12 unresolved-source checks passed. The declarative and typed studies returned 38 and 33 passing checks respectively. The workflow study passed all 64 bilingual four-action cases. Saved evidence is under release_evidence, including native per-case records and replay transcripts. The rule certificate reproduces compiler output and example evaluation. These bounded checks are distinct from independent linguistic validation. Python 3.11 is configured in CI and was not rerun for this release build.

## Use the rules in an SCL program

Place `(upayoga rc3_rules)` immediately after `krama` to import the standard rule functions into an ordinary strict-core SCL program. Call them with `āhvāna` and the declared role names. Function names and argument types are checked when the program compiles. Imported example outputs are excluded. Run:

    python core080_cli.py core080/examples/rc3_handover.scl

The first expression returns true for the selected letter and recipient. The second returns false for a receipt naming the other letter.
