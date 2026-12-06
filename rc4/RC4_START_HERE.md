# Start here: SCL 1.0.0-rc.4

This is an unpublished source checkpoint. It is a runnable research package, not an installed service or an unrestricted translator.

## Set up

Use Python 3.12 or 3.13. From the extracted `SCL_v1.0.0-rc.4` directory:

    python -m venv ../scl-rc4-env
    source ../scl-rc4-env/bin/activate
    python -m pip install -r requirements-rc4.txt

On Windows PowerShell, activate with `..\scl-rc4-env\Scripts\Activate.ps1` instead. Alternatively, run the virtual environment's Python directly. This is a source tree; do not run `pip install .`. The dependencies are for local verification and execution of the examples; there are no service credentials to configure.

## Choose one of three paths

| Goal | Run from the source root |
|---|---|
| Inspect English evidence without performing an action | `python -B -m core080.clause_interpretation_rc4 rc4_examples/english_reference_question.txt` |
| Compare roles in Sanskrit active/passive sentences | `python -B -m grammar.voice_person_rc4 'rāmaḥ pustakaṃ paṭhati' --against 'pustakaṃ rāmeṇa paṭhyate'` |
| Review a controlled SCL paragraph against fictional state | `python -B paragraph_rc4_cli.py rc4_examples/scope_and_time.scl rc4_examples/snapshot.json` |

The first path returns evidence and may include a localized question. It never executes anything. The second compares linguistic roles, not real-world identity or facts. The third is a separate workflow simulator: review is not approval or execution.

## Try the two-agent exchange

Run `python -B rc4_peer_demo.py --output ../rc4-peer-transcript.json`. The [two-agent guide](RC4_TWO_AGENT_DEMO.md) explains the conversation, signing and replay. The peers are local programs, not LLMs.

## Verify

    python -B verify_rc4.py --output ../scl-rc4-verification

Choose a new output directory outside the source tree. The [controlled language contract](RC4_LANGUAGE_CONTRACT.md) explains the 17 required workflow checks and why unrestricted prose is not a release requirement. The [validation and packaging guide](docs/RC4_VALIDATION.md) distinguishes technical checks, the exposed 32-target score, and as-yet-unperformed independent validation. The [code and schema map](docs/RC4_CODE_MAP.md) points to examples, tests, data fields and each module's guide.

## Review what RC4 adds

Start with the [release assessment](docs/RC4_RELEASE_ASSESSMENT.md)
and the [rule and vocabulary catalog](docs/RC4_RULE_AND_VOCABULARY_CATALOG.md).
The catalog separates historical sūtra references, bounded SCL predicates,
workflow vocabulary and executable numeric aliases. For the latest
paragraph-level demo, use the [stepwise clarification guide](RC4_STEPWISE_WORKFLOW_CLARIFICATION.md).
