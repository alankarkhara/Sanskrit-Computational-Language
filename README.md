# Sanskrit Computational Language (SCL)

<img src="docs/scl-logo.jpg" alt="SCL project logo" width="104" height="104">

SCL is a research language for making instructions between people and AI agents explicit enough to review. It draws on Pāṇinian grammar to represent who acts, what they act on, and who receives the result. Its workflow layer adds constraints that grammar alone does not establish: timing, permission, approval and evidence of an outcome.

## RC4: paragraph-level workflow review

A request like “Share the draft with Rama before 18:00, then have him read it at 18:15 after the share” leaves several distinct decisions. Which draft, if two records have the same text? Does 18:00 apply to both steps? Does “after” mean scheduled order or verified success? RC4 keeps those readings separate, asks one focused question at a time, and flags impossible timing without silently changing the plan. Confirming an interpretation creates a reviewable plan, not approval or permission to execute it.

| Layer | What RC4 adds |
|---|---|
| Controlled paragraphs | Exact object IDs, explicit role and deadline scope, local exceptions, success dependencies and questions bound to the current readings. |
| Grammar and vocabulary | Bounded Sanskrit inflection, voice, sandhi, compounds and role analysis, with provenance and explicit ambiguity; workflow terms cannot grant authority. |
| Native computation | Exact bounded mathematics and computation with explicit imports and replayable results. |
| Simulation and evidence | Separate review, signature and custody checks; deterministic replay in a local synthetic environment. |

## Get started

The RC4 source and its verification instructions are in [`rc4/`](rc4/). Use Python 3.12 or 3.13, and run from that directory:

```sh
python -m pip install -r requirements-rc4.txt
python -B -m core080.workflow_clarification_rc4 rc4_examples/workflow_clarification.txt --operations rc4_examples/english_operations.json
python -B verify_rc4.py --output ../rc4-verification
```

Choose a directory that does not already exist for verification output. For the exact reviewed package, use the named research ZIP from the GitHub release rather than GitHub’s automatic repository archive.

[Start here](rc4/RC4_START_HERE.md) · [Stepwise clarification](rc4/RC4_STEPWISE_WORKFLOW_CLARIFICATION.md) · [Code map](rc4/docs/RC4_CODE_MAP.md) · [Rule and vocabulary catalog](rc4/docs/RC4_RULE_AND_VOCABULARY_CATALOG.md) · [Release assessment](rc4/docs/RC4_RELEASE_ASSESSMENT.md)

## What the checks establish

The final RC4 ZIP passed 1,366 regression tests on each of Python 3.12 and 3.13, the 17-case controlled language contract, and nine stepwise clarification demonstrations. A separately frozen, developer-authored check passed 12 workflow cases and two safe-rejection controls. The catalog distinguishes sūtra references from implementations and SCL-specific rules. These results do not establish unrestricted prose understanding, complete Sanskrit grammar, or eligibility for production authorization, external actions or live scheduling.

## Try the RC4 simulator

[Open the guided simulator](https://alankarkhara.github.io/Sanskrit-Computational-Language/simulator/). The [step-by-step guide](https://alankarkhara.github.io/Sanskrit-Computational-Language/simulator/#guide) includes six runs and expected outcomes. On review branches, the page shows the exact native SCL program emitted for the selected English reading. It replays the pinned RC4 engine’s answers for two controlled examples so visitors can see the difference between deadline scope, a real success requirement, and document identity. It does not run the full parser in the browser, grant authority, or execute anything. Reproduce the fixture with `python -B website_tools/generate_rc4_simulator.py --check`.

## Author and maintainer

**Alankar Sukhdev Singh Khara (Alan Khara)** created and maintains the Sanskrit Computational Language project. He is an Associate Researcher at the [Natural Philosophy Research Centre (NPRC)](https://nprc-crpn.ca/) in Vancouver, Canada. His work spans formal methods, AI reasoning, and the Structural Descent Framework. In SCL, he develops Pāṇinian-inspired ways to represent agent instructions and check how they are interpreted.

[GitHub profile](https://github.com/alankarkhara) · [ORCID](https://orcid.org/0009-0000-1757-6450) · [Contact the project](https://alankarkhara.github.io/Sanskrit-Computational-Language/contact/)

## Releases and citation

- [RC4 release](https://github.com/alankarkhara/Sanskrit-Computational-Language/releases/tag/v1.0.0-rc.4) · [RC4 DOI](https://doi.org/10.5281/zenodo.24884508) · [RC4 wiki guide](https://github.com/alankarkhara/Sanskrit-Computational-Language/wiki/RC4-guide-for-paragraph-workflow-review)
- [RC3 release](https://github.com/alankarkhara/Sanskrit-Computational-Language/releases/tag/v1.0.0-rc.3) · [RC3 DOI](https://doi.org/10.5281/zenodo.24857216)
- [RC2 release](https://github.com/alankarkhara/Sanskrit-Computational-Language/releases/tag/v1.0.0-rc.2) · [RC2 DOI](https://doi.org/10.5281/zenodo.24709063)
- [RC1 release](https://github.com/alankarkhara/Sanskrit-Computational-Language/releases/tag/v1.0.0-rc.1) · [RC1 DOI](https://doi.org/10.5281/zenodo.24708992)
- [Zenodo all-versions DOI](https://doi.org/10.5281/zenodo.24708990) · [Project website](https://alankarkhara.github.io/Sanskrit-Computational-Language/) · [Project wiki](https://github.com/alankarkhara/Sanskrit-Computational-Language/wiki)

Cite the version you actually evaluated. The original RC1–RC3 release tags are preserved. [License: Apache-2.0](LICENSE) · [Third-party notices](rc4/THIRD_PARTY_NOTICES.md) · [Security guidance](SECURITY.md)
