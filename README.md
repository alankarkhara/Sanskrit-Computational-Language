# Sanskrit Computational Language (SCL)

<img src="docs/scl-logo.jpg" alt="SCL project logo" width="104" height="104">

**Current research release** · [SCL v1.0.0-rc.3](https://github.com/alankarkhara/Sanskrit-Computational-Language/releases/tag/v1.0.0-rc.3) · [RC3 Zenodo archive](https://doi.org/10.5281/zenodo.24857216)  

## A shared language for AI agents

Sanskrit Computational Language (SCL) is an experimental language designed for agents to use directly when they delegate work, ask questions and report results. Its long-term goal is for an agent to receive a task from a person or another agent, express its understanding in a form both sides can check, and return evidence of what happened. SCL draws on Pāṇinian grammar to make the roles in each action explicit by identifying who acts, what they act on and who receives the result.

Imagine one agent asking another to deliver a letter. The receiving agent finds two letters with the same text. It can ask the sender to identify the intended letter before either agent commits to a plan. The reply supplies the object ID. Permission to deliver it and permission to read it are separate decisions. After execution, the requesting agent should be able to check the signed record and report exactly which steps succeeded.

RC3 gives implementers a bounded environment in which to try that exchange. The engine can validate a resolved plan, check permissions for its steps and replay a simulated execution. The agent protocol describes the messages participants can exchange, and the RC3 guide shows how to run the workflow and inspect its record. [Agent protocol](docs/PROTOCOL_V1_RC.md) · [RC3 implementation guide](https://github.com/alankarkhara/Sanskrit-Computational-Language/blob/v1.0.0-rc.3/RC3_START_HERE.md)

## What RC3 adds

Consider “Give the letter to Rama, then read it.” Two registered letters can have identical text and different permissions. In the supported English fragment, SCL asks which letter the user means when the reference is ambiguous. After approval, the selected ID follows the letter across both steps. A failed delivery blocks the read. A successful delivery still stands if reading is denied. A researcher can replay the signed record to check the outcome.

RC3 includes 15 operational rules written in SCL, declarative verbs and multi-step workflows over typed objects. Execution and replay matched a separately written specification in all 384 resolved give-and-read scenarios. All 12 unresolved-reference cases prompted for clarification. The release also passed 660 regression tests and 64 bilingual four-action cases. These results cover the documented language fragments and simulated workflows.

To reproduce the checks, extract the research ZIP from the release page. In the directory containing `verify_rc3.py`, run the following commands with a fresh output directory.

```sh
python -m pip install -r requirements-rc2.txt
python verify_rc3.py --output ../rc3-verification
```

[RC3 guide](https://github.com/alankarkhara/Sanskrit-Computational-Language/blob/v1.0.0-rc.3/RC3_START_HERE.md) · [Research package and release notes](https://github.com/alankarkhara/Sanskrit-Computational-Language/releases/tag/v1.0.0-rc.3)

## Project background

**License:** Apache License 2.0 (Apache-2.0). See [LICENSE](LICENSE) and [docs/LICENSING.md](docs/LICENSING.md). Third-party provenance and patent/ownership clearance should be checked before public distribution.

SCL is an experimental Sanskrit-inspired computational language and bounded agent-communication research programme. Its implemented subsystems include a native grammatical layer, constrained execution and certificates, clarification workflows and an experimental canonical JSON frame protocol. These are research mechanisms, **not** general AI-agent authorization or comprehensive Pāṇinian grammar.

## RC2 — bounded semantic integration

RC2 preserves the original request, restricts two model interpretations to a finite menu, recognizes a declared controlled-English fragment, and compiles supported tasks into native SCL dialogue. Model agreement is advisory in semantic102; a uniquely licensed controlled request or owner-selected licensed alternative may reach approval despite model disagreement. The source gate, explicit owner review, signed authority and independently checked execution evidence remain required. Late inherited constraints now propagate, and accepted policy tasks and approved execution contracts cannot be silently revised through the supported lifecycle.

See [RC2 release notes](RELEASE_RC2.md), [E003 evidence](publication/E003_RELEASE_EVIDENCE.md) and [experiment instructions](experiments/README.md). This package does not claim unrestricted natural-language understanding or a complete Pāṇinian semantic frontend. The RC1 wire version is intentionally unchanged for compatibility. Historical policy certificates use schema 091; corrected policy certificates use schema 101.

## What works and what has not been demonstrated

- The engineering-audit package reported 556 passing unit tests, a passing inherited-integrity release gate, and 4,000 fixed-seed malformed wire inputs without uncaught failures. See `V1_RELEASE_READINESS.md` for scope and reproduction.
- The uploaded RC1 Colab E001 evidence records two actual models, 24 validated frames, 2/10 task-decision classifications and no verified execution. E002 recorded 9/10 initial gate decisions and no verified executions. E003 recorded 20/20 initial gate decisions, zero false proposals, 42 validated frames and six of six authorized verified executions, with 626 passing regression tests. These are bounded development-pilot results, not independent benchmark performance.
- No complete formal proof, independent linguistic certification, external penetration test, durable authenticated distributed permissions system, or production safety guarantee is claimed.
- Experimental wire frames do not confer authorization; model output is untrusted.

## Reproduce the available checks

Use Python 3.11+ from the repository root:

```bash
python -m pip install -r requirements-rc2.txt
python -m unittest discover -s tests -q
python -W error::ResourceWarning -m unittest discover -s tests -q
python publication/release_gate_rc2.py
```

The optional local-model adapter is documented in `V1_RELEASE_READINESS.md`; it requires users to start and configure two model-serving endpoints and **does not execute tasks**.

## Repository guidance

Read [docs/PROTOCOL_V1_RC.md](docs/PROTOCOL_V1_RC.md), [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md), [docs/THREAT_MODEL.md](docs/THREAT_MODEL.md), [SECURITY.md](SECURITY.md), [CONTRIBUTING.md](CONTRIBUTING.md), and [docs/RELEASE_CHECKLIST.md](docs/RELEASE_CHECKLIST.md) before integrating SCL. The historical README is archived at [docs/archive/README_pre_v1_release.md](docs/archive/README_pre_v1_release.md); the release documentation takes precedence for current claims.

## Academic attribution

See [CITATION.cff](CITATION.cff) and [docs/CITATION_GUIDE.md](docs/CITATION_GUIDE.md). Citation metadata is not evidence of licensing permission or independently peer-reviewed acceptance.

## Notice

Do not deploy for untrusted production execution, financial transfers, medical decisions or critical infrastructure. No implied warranty or security certification.


## Zenodo software archive

[RC3](https://doi.org/10.5281/zenodo.24857216) · [All versions](https://doi.org/10.5281/zenodo.24708990) · [RC1](https://doi.org/10.5281/zenodo.24708992) · [RC2](https://doi.org/10.5281/zenodo.24709063). Cite the version-specific DOI when reporting results from a particular release.
