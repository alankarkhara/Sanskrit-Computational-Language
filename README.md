# Sanskrit Computational Language (SCL) — v1.0.0-rc.5

**Status: Published E4.46-based research prerelease.** This release is not a stable production system or an independent scientific certification. [RC5 GitHub release](https://github.com/alankarkhara/Sanskrit-Computational-Language/releases/tag/v1.0.0-rc.5) · [RC5 Zenodo DOI](https://doi.org/10.5281/zenodo.25031371). License selected for project-owned source: Apache-2.0; separate third-party terms and unresolved provenance are described in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

## Purpose

SCL is an experimental Sanskrit-inspired computational language and semantic enhancement architecture for human-to-AI and AI-to-AI communication. It is not a transliteration system or simply a wire format. It combines bounded Pāṇinian grammatical inference with original computational rules for sentence and paragraph semantics, candidate-set reasoning, clarification, exact mathematical computation, authorization and independently replayable records. Its research goal is fewer consequential ambiguities and semantic errors at comparable or lower actual model-token consumption than ordinary communication without SCL. JSON is allowed as an envelope; the conventional baseline receives no SCL engine, annotations or proposals.

## What is implemented

- Native bounded phonology, morphology, grammatical roles, agreement, compounds and subordinate constructions; productive finite declarations for new lexical entries.
- Version-bound object and participant identities, sentence/paragraph scope, reference, conditions, quantification, time and dependencies.
- Finite semantic candidates, signed clarification, exact minimax decisions up to 16 candidates and deterministic balanced partitions through 256 candidates where fields distinguish the choices.
- Native typed mathematical computation (35 canonical operators, 37 vocabulary aliases), exact arithmetic, graph dependencies, branching and independently authorized local transactional workflows.
- Unrestricted valid Unicode English source acceptance with three routes: whole-source SCL review; hybrid local hypotheses with original prose intact; ordinary AI fallback with identical unannotated input to the no-SCL arm when no applicable rules are found.
- Semantic and execution records, signed replay, explicit authority boundaries; all simulated operations are local research effects, not live external actions.

## Start here

Use a Git checkout of the exact RC5 tag for the public-source verifier; the standalone ZIP/tarball does not include the Git index. Python 3.13.5 was used for the pinned test environment. Use a clean virtual environment and install exact dependencies. Force Python to use the pinned time-zone database instead of the operating system database (`PYTHONTZPATH` empty).

```sh
git clone --branch v1.0.0-rc.5 --depth 1 https://github.com/alankarkhara/Sanskrit-Computational-Language.git scl-rc5
cd scl-rc5
python -m venv .venv
# Activate the environment using your operating system's normal command.
python -m pip install -r requirements-rc5.txt
PYTHONTZPATH='' python -B tools/rc5_quickstart.py
PYTHONTZPATH='' python -B verify_rc5_public.py --output ../rc5-public-verification
```

On Windows PowerShell set `$env:PYTHONTZPATH = ''` before executing the Python commands. The verification output directory must not already exist and must be outside the source root. The independent GPU laboratory is optional; see the comparative protocol. No API credentials are required for deterministic local verification.

```python
from rc5.runtime import analyze_prose, interpret_prose
packet = {'language': 'english', 'source': 'Explain whether elegance implies scientific truth.', 'context': {}}
report = analyze_prose(packet)
assert report['mode'] == 'ordinary_prose'
assert report['source'] == packet['source']
assert not report['authorized']
# Illustrative fixture only, not AI inference:
answer = interpret_prose(packet, lambda text, facts, annotations: {'text': text})
assert answer['advisory_status'] == 'unverified'
```

For a fully supported registered read/share workflow, hybrid processing, math, signed review and verification examples, use [RC5_API.md](docs/rc5/RC5_API.md) and `tools/rc5_quickstart.py`. All fixture keys are public and must not be used for real authentication.

## RC5 final engineering assessment (E4.46)

The following inventory describes the verified research pre-release, not a claim of complete Sanskrit grammar, universal semantic accuracy or independent scientific certification.

| Measurement | Count |
|---|---:|
| Pāṇinian source references | 119 |
| Directly verified bounded sūtra operations | 20 |
| Joint bounded operation attributions | 4 |
| Bounded grammatical constraint profiles | 8 |
| Structured-premise recognizers | 36 |
| Native executable SCL functions | 45 |
| SCL policy entries and groups | 83 |
| Canonical computational operators | 35 |
| Major architectural subsystems | 12 |
| Fresh successful unit regression tests (E4.46 packaging audit) | 1,770 / 1,770 |

The remaining 51 Pāṇinian reference classifications comprise 6 definition/local-frame witnesses, 34 bounded review witnesses and 11 contextual dependencies or exclusions. The seven classes sum to 119. The 83 SCL policies comprise 40 historical named policies and 43 newly indexed groups (37 architectural and 6 assurance). The 45 native functions and 83 policy entries yield 128 catalogue rows, not 128 independent executable rules. The two native libraries contain 16 RC3 and 29 RC4 functions. The mathematical vocabulary includes 41 entries, 37 executable aliases and 4 reference-only terms. See the [individual Pāṇinian register](docs/rc5/PANINIAN_RULE_REGISTER.csv), [SCL register](docs/rc5/SCL_RULE_REGISTER.csv), [rule counts](docs/rc5/RULE_COUNTS.json), [rule accounting](docs/rc5/RC5_RULE_ACCOUNTING.md) and [mathematical vocabulary](docs/rc5/MATH_VOCABULARY.json).

### Verification evidence and research status

| Verification | Recorded outcome |
|---|---:|
| RC5 regression | 404/404 |
| Inherited RC4 unit regression | 1,366/1,366 |
| Inherited release gate | 68/68 |
| Controlled-language contract | 17/17 |
| Two-agent demonstration | 7/7 |
| Verbal derivations | 54/54 |
| Structured-premise positive/negative checks | 72/72 |
| Unrestricted-prose diagnostic transport | 116/116 |
| Pure-fallback prompt-byte parity | 100/100 |

These are recorded local test outcomes, with overlapping gate checks; do not sum them as independent observations. The documentation refresh does not rerun the full suites. See [validation](docs/rc5/RC5_VALIDATION.md) and [machine-readable verification status](docs/rc5/RELEASE_VERIFICATION_STATUS.json). Independent human semantic adjudication, broader live comparisons, actual model-token measurements, scholarly review and comprehensive rights/provenance clearance remain pending. The public-source CI configuration verifies the shipped source without reintroducing excluded material; private historical replay is separate.

### Controlled ambiguity experiment

The [30-case ambiguity-resolution report and graph](docs/rc5/experiments/ambiguity-resolution-30.md) compare the saved unassisted baseline with a new run using RC5 annotations and an experimental deadline-question display repair. Confirmed resolutions rose from **24 to 30** (ChatGPT), **20 to 29** (Grok), and **19 to 30** (Meta AI), out of 30 cases each. The tested display repair is available through `rc5.e446_hybrid.review_for_display`. These are controlled research results, not unrestricted-English accuracy or release verification.

## Complete system architecture — 12 subsystems

The following documentation taxonomy maps the integrated E4.46 system. Subsystems can share code; not every input invokes every subsystem.

| # | Subsystem | Components and responsibility | Specification |
|---|---|---|---|
| 01 | **Universal communication gateway** | Unrestricted valid Unicode prose, native input, applicability detection, whole-source review, hybrid local hypotheses and lossless ordinary fallback. | [Details](docs/rc5/RC5_COMMUNICATION.md) |
| 02 | **Pāṇinian grammatical architecture** | Māheśvara Sūtras and pratyāhāras; bounded sandhi, nominal and verbal morphology, kāraka, case, agreement, compounds and subordinate constructions. | [Details](docs/rc5/RC5_RULE_ACCOUNTING.md) |
| 03 | **SCL sentence architecture** | Typed participant and object-version identities, predicates, conditions, quantification, reference, temporal precision and scope. | [Details](docs/rc5/RC5_LANGUAGE_SPECIFICATION.md) |
| 04 | **SCL paragraph architecture** | Discourse inheritance, implicit actors, cross-sentence references, event graphs, success dependencies and scope. | [Details](docs/rc5/RC5_LANGUAGE_SPECIFICATION.md) |
| 05 | **Semantic constraint system** | Finite candidate generation, compatibility constraints, evidence-aware dispositions and ambiguity preservation. | [Details](docs/rc5/RC5_LANGUAGE_SPECIFICATION.md) |
| 06 | **Decision trees and clarification** | Exact minimax up to 16 candidates; balanced partitions through 256 where distinguishable; signed answers, source amendments and freshness checks. | [Details](docs/rc5/RC5_CLARIFICATION.md) |
| 07 | **Formal mathematical foundations** | Operational semantics, typed effects, first-order rewriting, critical pairs, restricted proof kernel and confluence. | [Details](docs/rc5/RC5_MATHEMATICS.md) |
| 08 | **Mathematical computation runtime** | Exact integers and rationals, vectors, matrices, linear systems, Boolean operations, dependency graphs, branching, parallelism, caching and replay. | [Details](docs/rc5/RC5_MATHEMATICS.md) |
| 09 | **Execution and authority system** | Independent permissions, signed permits, single-use controls, delegation, expiry, revocation and state-bound verification. | [Details](docs/rc5/RC5_SECURITY.md) |
| 10 | **Transactional agent architecture** | Registered object versions, simulated send/receive/read/approve/modify/transform, atomic transactions and historical replay. | [Details](docs/rc5/RC5_API.md) |
| 11 | **Communication and verification** | Canonical transport, signatures, semantic replay, execution certificates and independently supplied trust context. | [Details](docs/rc5/RC5_COMMUNICATION.md) |
| 12 | **Experimental and assurance architecture** | Regression suites, adversarial fixtures, benchmark runners, paired no-SCL comparison, coverage and token instrumentation. | [Details](docs/rc5/RC5_VALIDATION.md) |

### End-to-end communication and execution

```mermaid
flowchart TD
  A[Original English prose + declared context] --> B{Whole-source review admitted?}
  B -->|yes| C[Full SCL: grammar and graph review]
  B -->|no| D{Supported local islands?}
  D -->|yes| E[Hybrid: local hypotheses + full original prose]
  D -->|no| F[Ordinary: original prose, no annotations]
  E --> G[Ordinary model advisory only]
  F --> G
  C --> H[Protected candidate set and clarification]
  H --> I[Signed review / receiving-agent replay]
  G --> J[Separate unverified output]
  I --> K{Complete supported execution + independent permit?}
  K -->|yes| L[Exact math OR local transaction]
  K -->|no| M[Review only / hold / deny]
  L --> N[Execution certificate and independent replay]
```

Native SCL can enter the productive review directly. Hybrid processing combines local formal hypotheses with ordinary model advisory output; ordinary fallback receives no SCL annotations. Neither hybrid nor ordinary fallback automatically authorizes execution. Only eligible whole-source supported instructions with independent authority can enter the mathematical or transactional runtime. See the [architecture specification](docs/rc5/RC5_ARCHITECTURE.md) and [component-to-source and test index](docs/rc5/RC5_COMPONENT_INDEX.md).

## Documentation and release verification

- [Release notes](RELEASE_RC5.md), [language specification](docs/rc5/RC5_LANGUAGE_SPECIFICATION.md), [architecture](docs/rc5/RC5_ARCHITECTURE.md), [rule accounting](docs/rc5/RC5_RULE_ACCOUNTING.md)
- [Mathematics and proof boundaries](docs/rc5/RC5_MATHEMATICS.md), [decision trees and clarification](docs/rc5/RC5_CLARIFICATION.md), [communication](docs/rc5/RC5_COMMUNICATION.md)
- [API](docs/rc5/RC5_API.md), [security](docs/rc5/RC5_SECURITY.md), [validation](docs/rc5/RC5_VALIDATION.md), [comparison with no SCL](docs/rc5/RC5_COMPARATIVE_PROTOCOL.md)
- [Historical specification index](docs/rc5/HISTORICAL_INDEX.md), [release checklist](docs/rc5/RC5_RELEASE_CHECKLIST.md), [provenance](docs/rc5/RC5_PROVENANCE.md), [citation](CITATION.cff).

Previous E4.46 tests: 404 RC5 and 1,366 inherited RC4 regression methods passed, plus 116 transport diagnostics. The present packaging-cycle results are documented in `docs/rc5/RC5_VALIDATION.md` and the separate evidence ZIP. Prior reports are historical, not claims of independent accuracy. The original RC4 checksum-listed README, citation and CI are retained in `docs/rc5/legacy_rc4_metadata/`; `verify_rc5.py` restores them in a temporary copy for the untouched inherited gate.

## Important boundaries

Whole-source admission is not proof of author intent, nor permission to execute. Hybrid analysis is local and may miss qualifications elsewhere in the prose. Fallback is ordinary interpretation, not formal verification. General language understanding, actual external AI accuracy/token advantage, distributed authentication, real-world execution, independent reproducibility, complete classical grammar, ownership clearance and comprehensive third-party rights verification are not established. Do not connect the experimental execution runtime to privileged external tools.

Citation metadata is versioned in `CITATION.cff`; cite the specific archive/tag and evidence, and distinguish developmental observations from independently adjudicated findings. Historical RC1–RC4 release materials remain present and should be interpreted according to their own dated scopes.

## Published releases and citation

- [RC5 GitHub release](https://github.com/alankarkhara/Sanskrit-Computational-Language/releases/tag/v1.0.0-rc.5) · [RC5 DOI](https://doi.org/10.5281/zenodo.25031371)
- [RC4 GitHub release](https://github.com/alankarkhara/Sanskrit-Computational-Language/releases/tag/v1.0.0-rc.4) · [RC4 DOI](https://doi.org/10.5281/zenodo.24884508)
- [RC3 GitHub release](https://github.com/alankarkhara/Sanskrit-Computational-Language/releases/tag/v1.0.0-rc.3) · [RC3 DOI](https://doi.org/10.5281/zenodo.24857216)
- [RC2 GitHub release](https://github.com/alankarkhara/Sanskrit-Computational-Language/releases/tag/v1.0.0-rc.2) · [RC2 DOI](https://doi.org/10.5281/zenodo.24709063)
- [RC1 GitHub release](https://github.com/alankarkhara/Sanskrit-Computational-Language/releases/tag/v1.0.0-rc.1) · [RC1 DOI](https://doi.org/10.5281/zenodo.24708992)
- [Zenodo all-deposited-versions DOI](https://doi.org/10.5281/zenodo.24708990) · [Project website](https://alankarkhara.github.io/Sanskrit-Computational-Language/) · [RC4 simulator](https://alankarkhara.github.io/Sanskrit-Computational-Language/simulator/)

For RC5, cite the version-specific Zenodo DOI above. The archived sources correspond to Git tag `v1.0.0-rc.5`, commit `9a10bd0844e95ae1fa00c59686cae86beea49b69`. The all-versions DOI refers to the series rather than this exact archive. See the [citation guide](docs/CITATION_GUIDE.md) and [published release citations](docs/rc5/PUBLISHED_RELEASE_CITATIONS.md).
