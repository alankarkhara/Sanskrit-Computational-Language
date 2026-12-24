# Sanskrit Computational Language (SCL) — v1.0.0-rc.6

[![RC6 DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25591039.svg)](https://doi.org/10.5281/zenodo.25591039)

**Pāṇinian grammatical reasoning and Alankar semantic architecture for human–AI and AI–AI communication.**

Created by **Alankar Sukhdev Singh Khara**, Natural Philosophy Research Centre.

RC6 is the public successor to RC5: the inherited language, mathematical computation, clarification, handoff and transactional interfaces are retained, while Sanskrit grammar, bilingual construction analysis and the unrestricted-English intake architecture are substantially extended.

[RC6 Educational Videos](https://alankarkhara.github.io/Sanskrit-Computational-Language/rc6/videos/) · [Interactive RC6 Simulator](https://alankarkhara.github.io/Sanskrit-Computational-Language/simulator/rc6/) · [Release notes](docs/rc6/RC6_RELEASE_NOTES.md) · [Architecture](docs/rc6/RC6_ARCHITECTURE.md) · [Developer guide](docs/rc6/RC6_DEVELOPER_GUIDE.md) · [Rule registers](docs/rc6/RC6_RULES.md) · [Verification](docs/rc6/RC6_VERIFICATION.md)

## Why SCL?

Ordinary language can leave the intended actor, object, recipient, scope, condition, reference, order or deadline underspecified. SCL is a computational semantic layer designed to preserve expressed intent, identify ambiguity, represent admitted readings and support verifiable handoffs. It is not merely transliteration, a prompt template or a JSON wire format.

## RC6: a unified architecture

```mermaid
flowchart TD
    A[Unrestricted Unicode English input] --> B[Unified source and context gateway]
    B --> C[Clause: Pāṇinian grammar + Alankar clause rules]
    C --> D[Alankar sentence analysis]
    D --> E[Alankar paragraph analysis]
    E --> F[Alankar workflow analysis]
    F --> G{Complete verified review?}
    G -->|Yes| H[Typed SCL review and replay]
    G -->|No| I[Original English through RC5 ordinary callback]
    J[Alankar special services: math, clarification, authority, provenance] --- C
    J --- D
    J --- E
    J --- F
```

This diagram describes the logical layers; the unified gateway selects applicable review profiles rather than forcing every prompt through every grammar function. The original source survives every route. A typed review is distinct from permission to execute.

### What RC6 adds

| Architecture | RC6 advancement |
|---|---|
| Pāṇinian grammar | Native typed operations, trace-backed derivation, morphology, sandhi, kāraka, compound and phonological evidence across all eight chapters |
| Alankar rules | Consolidated original extensions across clause, sentence, paragraph, workflow and special families; searchable historical aliases and source anchors |
| Clause and sentence | Bilingual construction profiles, nonfinite structures, relatives, quotation, nesting, genitive attachment, quantifier and polarity scopes |
| Paragraph | Typed discourse references, object identity/version, participant grounding and whole-document candidate composition |
| Workflow | Scoped local/global approvals, negative instructions, explicit dependencies, references to prior steps and local-calendar deadlines |
| Native interoperability | Source-conditioned alternatives, sandhi profiles, historical inflections, explicit intermediate-form constraints and fixture bridge |
| English gateway | Accept unrestricted English; promote only complete replay-verified reviews; otherwise retain original input and use the ordinary callback |
| Assurance | Source spans, context bindings, reproducible review transports, independent execution authority and regression evidence |

## Evidence at a glance

| Measurement | RC6 |
|---|---:|
| Selected native rule-ledger IDs with initial execution evidence | 3,983 / 3,983 |
| Alankar register entries | 172 |
| RC5 public interfaces retained as identical objects | 22 / 22 |
| Total RC6 facade interfaces | 60 |
| Historical native inflection parity (including empty/rejected outcomes) | 4,243 / 4,243 |
| Source assertion identities accounted for | 10,118 / 10,118 |
| Source-derived translation plans | 10,113 / 10,118 |
| CERT96 enabled Python regression | 574 RC6 + 419 RC5 |

These are distinct evidence measures, not interchangeable accuracy scores. Exact source registers, strict benchmark results and the independent certification contract are maintained in the [verification dossier](docs/rc6/RC6_VERIFICATION.md). RC6 is a public research release candidate, not a claim that all normative certification gates have passed.

## Install and run

```sh
git clone --branch v1.0.0-rc.6 --depth 1 https://github.com/alankarkhara/Sanskrit-Computational-Language.git scl-rc6
cd scl-rc6
python -m venv .venv
# Activate the virtual environment for your platform.
python -m pip install -r requirements-rc5.txt vidyut==0.4.0
PYTHONTZPATH='' python -B tools/rc5_quickstart.py
PYTHONTZPATH='' python -B research/rc6/cert97/smoke_public.py
```

Use Python 3.13.5 for the pinned verification environment. For native development, build the Rust runner using Cargo:

```sh
(cd rc6-native && cargo build --locked -p scl-cert-runner --bins)
export SCL_NATIVE_BINARY="$PWD/rc6-native/target/debug/scl-cert-runner"
export PYTHONTZPATH=''
python -B -m unittest discover -s rc6 -p 'test*.py'
```

### Integrating your ordinary English backend

```python
from rc6.runtime import interpret_unified_prose

def ordinary_backend(source, context, annotations):
    # Connect your ordinary language backend here.
    return {"source": source}

result = interpret_unified_prose(
    {"language": "english",
     "source": "Explain whether elegance implies scientific truth.",
     "context": {}},
    ordinary_backend,
)
```

The [developer guide](docs/rc6/RC6_DEVELOPER_GUIDE.md) shows the complete typed-context workflow example with two named participants, a versioned document and replay verification. Existing RC5 calls remain usable through either `rc5.runtime` or the additive `rc6.runtime` facade.

## Source references and citation

**RC6 source archive and version DOI:** [10.5281/zenodo.25591039](https://doi.org/10.5281/zenodo.25591039) · [Zenodo record](https://zenodo.org/records/25591039). The [concept DOI](https://doi.org/10.5281/zenodo.24708990) identifies the complete SCL version history.

- [Pāṇinian register (CSV)](docs/rc6/RC6_PANINIAN_REGISTER.csv) — one row per native ledger identifier, checkpoint and evidence anchor.
- [Alankar register (JSON)](docs/rc6/RC6_ALANKAR_REGISTER.json) — 172 specifications, origins, sources, evidence and taxonomy.
- [Public API (JSON)](docs/rc6/RC6_PUBLIC_API.json) — all 60 interfaces and RC5 identity correspondence.
- [Complete RC6 documentation](docs/rc6/README.md) and [native runner](rc6-native/README.md).
- [RC5 release](https://github.com/alankarkhara/Sanskrit-Computational-Language/releases/tag/v1.0.0-rc.5) and [historical RC5 DOI](https://doi.org/10.5281/zenodo.25031371) remain independently citable. Cite RC6 using its version DOI and exact tag and commit; see [CITATION.cff](CITATION.cff).

Project-owned source: [Apache-2.0](LICENSE). Upstream components retain their respective terms; see [third-party notices](THIRD_PARTY_NOTICES.md).
