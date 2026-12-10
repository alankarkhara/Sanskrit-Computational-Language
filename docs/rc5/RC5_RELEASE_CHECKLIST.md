# Maintainer release checklist

Proposed tag `v1.0.0-rc.5`; title “SCL RC5 — Universal Prose Compatibility and Integrated Semantic Architecture”; mark as a research pre-release. Do not overwrite RC1–RC4 tags or archives. Do not claim final independent scientific certification.

- [x] Current source rule registers and documented counting conventions.
- [x] Current README, release notes, citation, 12-subsystem architecture, API, mathematical/clarification/communication/security/comparison documentation and historical index.
- [x] Separate public-source CI for pinned Python 3.13.5; original historical gate retained and executed separately on the private historical fixture set.
- [x] Reproducible manifest and release wrapper; see current validation record for executed checks.
- [ ] Independent Sanskrit scholarly validation of source attributions and exhaustive rule independence classification.
- [ ] Repository-wide ownership, privacy/secrets, third-party provenance and redistribution clearance; see `RC5_PROVENANCE.md`.
- [ ] Run final verification from public staging checkout in GitHub Actions (not executed remotely in this cycle).
- [ ] Independently authored semantic evaluation and actual token measurements remain pending; the controlled 30-case study is reported separately.
- [ ] Maintainer review of public asset list and approved release notes.
- [ ] Commit, push and publish tag/release only after clearance; verify tag commit and uploaded asset checksums. No remote changes made in this cycle.

Use `git status`, review a staged diff against the intended existing repository, ensure any public asset set is cleared, and use a new release branch rather than force-pushing a prior tag. CI must run on the exact staged commit. Recompute the manifest if any asset is changed/removed; preserve original release archives separately. Use release source ZIP, evidence ZIP (after privacy review), SHA-256 sidecars, notes and citation metadata as separately versioned assets.
