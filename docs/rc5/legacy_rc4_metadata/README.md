# Sanskrit Computational Language (SCL)

**Status:** v1.0.0-rc.4 local research candidate, not yet published. Includes a bounded workflow paragraph layer and separate review-only English and Sanskrit readers.  
**License:** Apache License 2.0 (Apache-2.0). See [LICENSE](LICENSE) and [docs/LICENSING.md](docs/LICENSING.md). Third-party provenance and patent/ownership clearance should be checked before public distribution.

SCL is an experimental Sanskrit-inspired computational language and bounded agent-communication research programme. Its implemented subsystems include a native grammatical layer, constrained execution and certificates, clarification workflows and an experimental canonical JSON frame protocol. These are research mechanisms, **not** general AI-agent authorization or comprehensive Pāṇinian grammar.

**Start with [RC4_START_HERE.md](RC4_START_HERE.md).** The [RC4 language contract](RC4_LANGUAGE_CONTRACT.md) defines the controlled-workflow release gate and keeps unrestricted prose accuracy separate. The [release notes](RELEASE_RC4.md) summarize the candidate, and the [RC4 code and schema map](docs/RC4_CODE_MAP.md) explains the data flow. The [RC3 public API](RELEASE_RC3.md) remains the frozen baseline.

On the exposed development benchmark, RC4 met **32 of 32 interpretation targets** with no partial credit or executable candidates. This was a benchmark used during development, not an independently labeled evaluation of unrestricted English or a claim that the 32 passages were fully understood in all respects. See [validation and packaging](docs/RC4_VALIDATION.md).

## RC2 — bounded semantic integration

RC2 preserves the original request, restricts two model interpretations to a finite menu, recognizes a declared controlled-English fragment, and compiles supported tasks into native SCL dialogue. Model agreement is advisory in semantic102; a uniquely licensed controlled request or owner-selected licensed alternative may reach approval despite model disagreement. The source gate, explicit owner review, signed authority and independently checked execution evidence remain required. Late inherited constraints now propagate, and accepted policy tasks and approved execution contracts cannot be silently revised through the supported lifecycle.

See [RC2 release notes](RELEASE_RC2.md), [E003 evidence](publication/E003_RELEASE_EVIDENCE.md) and [experiment instructions](experiments/README.md). This package does not claim unrestricted natural-language understanding or a complete Pāṇinian semantic frontend. The RC1 wire version is intentionally unchanged for compatibility. Historical policy certificates use schema 091; corrected policy certificates use schema 101.

## What works and what has not been demonstrated

- The engineering-audit package reported 556 passing unit tests, a passing inherited-integrity release gate, and 4,000 fixed-seed malformed wire inputs without uncaught failures. See `V1_RELEASE_READINESS.md` for scope and reproduction.
- The uploaded RC1 Colab E001 evidence records two actual models, 24 validated frames, 2/10 task-decision classifications and no verified execution. E002 recorded 9/10 initial gate decisions and no verified executions. E003 recorded 20/20 initial gate decisions, zero false proposals, 42 validated frames and six of six authorized verified executions, with 626 passing regression tests. These are bounded development-pilot results, not independent benchmark performance.
- No complete formal proof, independent linguistic certification, external penetration test, durable authenticated distributed permissions system, or production safety guarantee is claimed.
- Experimental wire frames do not confer authorization; model output is untrusted.

## Run the RC4 release gate

    python -m pip install -r requirements-rc4.txt
    python -B verify_rc4.py

See [the RC3 release guide](RC3_START_HERE.md) and [the operational language standard library](SCL_OPERATIONAL_RULES.md).
