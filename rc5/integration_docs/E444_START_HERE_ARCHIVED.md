# Sanskrit Computational Language — RC5 E4.44 integrated research candidate

**Private research development; not published or scientifically certified.** This is an additive successor to the E4.43 frozen implementation. The historical RC4 directory name, files, licence, citation metadata, source manifests, release fixtures, and experimental records remain unchanged. This document is the current RC5 entry point; historical READMEs and certificates describe their own releases, not this candidate.

## What to use

- `rc5.runtime`: public research facade for review, source clarification, signed semantic choices, agent handoffs, authorized mathematical workflows, and local transactional agent workflows.
- `rc5.integrated.evaluate`: one review interface for English or native IAST/controlled SCL. The English adapter preserves inherited RC4 candidate paragraphs and lowers supported alternatives to productive P5.21 grammatical event graphs. A separate finite declarative English adapter invokes the native discourse, modifier, and subordinate-action compiler directly.
- `rc5.integrated.amend`, `confirm`, `resume`, `handoff`, `receive`: explicitly confirmed source corrections, minimax choice selection, signed source-replay messages, independently verified reconstruction.
- `rc5.no_scl_model` and `rc5.no_scl_trial`: **two arms only**, ordinary JSON with no SCL assistance versus integrated SCL. Both human-to-agent and agent-to-agent modes. No comparator receiving SCL tools is part of this experiment.

## Read in order

1. [Architecture and active implementation map](rc5/integration_docs/ARCHITECTURE.md)
2. [Language, grammar and rule inventory](rc5/integration_docs/LANGUAGE_RULES.md)
3. [API, trust and supported input contracts](rc5/integration_docs/API.md)
4. [No-SCL comparative experiment](rc5/integration_docs/EXPERIMENT.md)
5. [Reproduction, test status and limitations](rc5/integration_docs/REPRODUCE.md)
6. [Preserved consolidated historical specifications](rc5/E437_SPEC_SOURCES.md) and [rule index](rc5/E437_RULE_INDEX.json)
7. [Inherited bounded research scope](rc5/E443_RESEARCH_SCOPE.md)

## Quick start

Use Python 3.13.5, install `rc5/E443_LOCAL_REQUIREMENTS.txt` in an isolated environment, and set `PYTHONTZPATH` to the empty string to force the pinned tzdata resource instead of a host database. The new calendar-aware gateway declines unpinned calendar configuration. From this directory:

```bash
python -m pip install -r rc5/E443_LOCAL_REQUIREMENTS.txt
PYTHONTZPATH='' python -B -m unittest rc5.test_integrated -v
PYTHONTZPATH='' python -B -m rc5.integrated_regression /path/to/historical_40_reference.json /path/to/new_regression_directory
```

The reference is in the separate evidence package; never give it to an evaluated agent. Both evaluation modes require actual model access for a live comparison. The local deterministic checks do not demonstrate a model accuracy or token advantage. See the experiment protocol before running the model script.

**Primary goal:** fewer incorrect interpretations and false resolutions of ambiguity than communication without SCL, while retaining legitimate alternatives. Equal message size or equal actual model-token consumption is acceptable. The complete language architecture, not merely its notation, is the intervention. All operations in the research runtime are local/simulated or pure mathematics. No live external actions are authorized by the review gateway.
