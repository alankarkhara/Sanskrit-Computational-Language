# Declarative document verbs for SCL RC3

Run from this directory with Python 3.12 and the dependencies in requirements-rc2.txt.

    python -m pip install -r requirements-rc2.txt
    python validate_verbs.py --replay verb_evidence.json
    python validate_verbs.py --save fresh_verb_evidence.json
    python validate_workflow.py fresh_workflow_results
    python -m unittest discover -s tests -q

The evidence bundle contains synthetic input, separately supplied context and public keys, ordered clarification prompts, signed records, check results and counterexamples. New runs generate fresh signing keys.

## Add a verb

Use verb_definitions/copy.json or verb_definitions/translate.json as a starting point. Declare the name, inflected English forms, required arguments and their markers, clarification questions, and an ordered body. Pass the parsed JSON definitions to review_workflow using its definitions keyword and include the same definitions in the signed execution context. The public entry points and examples are in validate_verbs.py. To add a synonym include its form in the definition. Conflicting forms are rejected.

The current composition language accepts a source-document read, zero or more table lookups and one fresh document creation. Every operation checks its own permission. A grant for read uses the existing read grant format. A lookup grant names the actor, source ID and language. A create grant names the actor, source ID and destination ID. A successful creation grants the actor possession. Later actions still require their own permissions. Publication is atomic for each declared verb. Earlier completed actions persist across a later refusal.

A researcher supplies a reviewed bilingual table for the demonstration. The program checks the exact input text, recorded output, provenance and resulting state. It cannot evaluate translation quality. API-backed machine translation, new primitive capabilities and new Sanskrit verb morphology would require further work. Existing Sanskrit give/read plans continue to use the original role analyzer. The new declarations operate on structured input or controlled English.

## Example

“Rama translates the letter as edition. Rama reads edition.” The document registry has two identical letters. The first answer selects letterB. The next answer supplies English. The authority and Rama approve the full context including those choices, the definitions, grants and translation fixture. With all three primitive grants the executor creates edition and the final read succeeds. With a missing grant the composed action is denied and the final read is blocked.

The packaged keys and context are demonstration trust inputs. In an actual deployment, callers must supply their own trusted keys and expected context.
