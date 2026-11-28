# SCL v1.0-rc1 engineering audit — draft release notes

**Type:** research-only engineering candidate, NOT stable v1.0. **Date:** 2026-10-24.

## Included

- Inherited v0.9.9 research modules and bounded release-gate checks.
- Experimental six-field canonical JSON wire envelope and strict negative cases.
- Optional two-local-model HTTP chat adapter (requires separately provisioned model servers).
- Documentation for bounded protocol, threat model, contribution expectations and unresolved release conditions.

## Reported validation in supplied engineering audit

556 unit tests; original compatibility gate and inherited checksums; 4,000 fixed-seed malformed wire inputs; strict `ResourceWarning` run. These are internal findings, not an independent audit. Re-run on the tagged commit before posting GitHub release results.

## Known limitations

No inference-based pair of real LLM agents was executed in the audit; no signed authorization or secure arbitrary side effects; no vendor-independent wire certification; full Pāṇinian linguistic completeness not established; no independent formal or external security verification. Licensing and redistribution rights require explicit decisions.

**Do not tag stable `v1.0.0` until the release checklist is fulfilled.**
