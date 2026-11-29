# SCL v1.0.0-rc.2 — Deterministic Semantic Mediation and Verified AI-Agent Execution

Research pre-release; Apache-2.0. Not a stable or production-security-certified release.

## Changes since RC1

- Recursive inherited constraint propagation and accepted-task immutability.
- Original request preservation, finite-choice model inference, explicit semantic candidate validation and structured clarification.
- `core080/semantic102.py` makes LLM agreement advisory for uniquely licensed controlled requests; `semantic101.py` is retained for comparison.
- Native SCL task contracts, signed owner review, bounded execution and replayable verification evidence.
- Preserves the RC1 wire protocol and historical artifacts; corrected policy certificates use schema 101 rather than historical schema 091.

## Recorded evidence

| Experiment | Initial tasks | Gate correct | Verified executions |
|---|---:|---:|---:|
| E001 (RC1) | 10 | Not integrated | 0 |
| E002 (RC2 intermediate) | 10 | 9/10 | 0 |
| E003 (RC2 final engine) | 20 | 20/20 | 6/6 |

E003 recorded 626 passing tests, 375 source-manifest checks, 229 inherited checksums, ten legacy programs, 42 validated frames, one clarification follow-up and zero false proposals. Model A exact-choice accuracy was 6/20; model B 5/20. The minimal structured-schema comparator correctly classified 8/20. These are distinct metrics and not a full controlled comparison of architectures.

The two models were Qwen2.5-1.5B-Instruct and SmolLM2-1.7B-Instruct on Tesla T4, with pinned revisions recorded in the original evidence archive. The experiment uses finite-menu inference, controlled English ingress, synthetic documents and whitespace-separated token counting only. No unrestricted Sanskrit semantic interpretation, general ambiguity theorem, external production security, or broad superiority claim is established. The twenty scenarios are development probes, not an independently sampled benchmark.

## Reproduction and provenance

See `publication/E003_RELEASE_EVIDENCE.md` and `experiments/README.md`. Run from the repository root:

```bash
python -m pip install -r requirements-rc2.txt
python -W error::ResourceWarning -m unittest discover -s tests -q
python publication/release_gate_rc2.py
```

The original E003 source archive and experiment output are preserved as separate release assets. The publication tree has updated documentation and a regenerated source manifest, not modified executable code. Cross-version CI and rights/provenance review must be completed before public release. See `docs/LICENSING.md` and `docs/RELEASE_CHECKLIST.md`.
