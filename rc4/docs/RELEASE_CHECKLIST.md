# GitHub publication and v1.0 release checklist

## A. Repository publishing prerequisites

- [ ] Ownership and permission audit completed; decide repository visibility.
- [ ] Rights holder elects license and confirms patent implications; replace pending-license notice with approved complete license text **only after approval**.
- [ ] Third-party provenance and dependency obligations checked; update `THIRD_PARTY_NOTICES.md` with verified particulars.
- [ ] Review all examples, transcripts, logs, URLs and Git history for credentials, personal data and private IP.
- [ ] Approve maintainer contacts, community moderation terms and vulnerability-reporting channel.
- [ ] Ensure final `CITATION.cff` version and release tag correspond to actual release.

## B. Technical confidence prerequisites

- [ ] Run Python matrix in CI; archive logs and actual commit hash.
- [ ] Run strict ResourceWarning regression and inherited release gate.
- [ ] Run two independently running local LLM servers and independently validate real SCL transcripts.
- [ ] Close authenticated authorization, semantic mapping, durable replay and side-effect recovery gaps.
- [ ] Independent fuzzing / security review, linguistic review, formal-checker replay and external replication.
- [ ] Publish precise API and protocol compatibility promise and independent conformance vectors.

## C. Evidence wording

- [ ] Separate unit-test passes from external verification and production certifications.
- [ ] No unverified numerical claim is presented as a guarantee.
- [ ] Release tag remains pre-1.0 until technical gates are signed off.
- [ ] Create GitHub release notes with known limitations and SHA-256 for distributable archive.

**As of 2026-10-24:** Items above are open unless separately evidenced. No completion is implied by this checklist.

## RC1 packaging changes (2026-10-24)

- [x] Apache-2.0 license selection reflected in repository documentation and root LICENSE.
- [x] Historical README archived and GitHub README promoted.
- [x] Release-candidate publication instructions added; use pre-release tag `v1.0.0-rc.1`.
- [ ] Independently confirm copyright, third-party and patent clearance before public release.
- [ ] Publish repository/tag manually after clearance.
