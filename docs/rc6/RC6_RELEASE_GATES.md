# RC6 release acceptance contract (CERT49)

Research certification contract. Creator and research owner: Alankar Sukhdev Singh Khara.
A green development workflow is necessary, not sufficient for final CERT49 certification. The owner-authorized public RC6 research release candidate uses a separate [publication policy](../../research/rc6/cert97/public-release-policy.json); none of the strict acceptance requirements is changed or declared satisfied by publication. The
[versioned machine-readable gate contract](../../research/rc6/cert49/release-gates.json)
is authoritative for the gate identifiers, criteria, metrics, artifacts, reviewer
roles, and dependencies. It pins the
[CERT48 CI baseline](../../research/rc6/cert49/ci-baseline.json) with all 419 RC5
and 422 RC6 test identities and 31 native suite results, plus the additive
CERT49 tests. The [forced residual ledger](../../research/rc6/cert49/forced-residual.json)
freezes the exact 62 Kāśikā and three Vedic test identities. Append future verified test identities under a reviewed policy
revision; never remove earlier test identities to pass a gate.

| Gate | Acceptance | Independent authority |
|---|---|---|
| RG01 | Public RC5 preservation; 419 existing tests, 22 public interfaces | Immutable public CI and candidate integrity |
| RG02 | Enabled Python and native regression; zero newly ignored cases | Pinned CI and source/test baseline |
| RG03 | 2211+ forced Kāśikā and 3+ Vedic, zero failures, ignores, filters or timeouts; original failing IDs reconciled; all 1613 Vedic corpus forms matched with no matcher skips | Independent technical review |
| RG04 | Exact 3983 selected IDs and per-ID evidence/trace provenance | Independent technical review |
| RG05 | 3983 independently specified and reviewed rules, including interaction, exception and precedence treatment | Sanskrit scholarly reviewer |
| RG06 | Zero native bridge gaps; all six kāraka families in required integration inventory | Independent technical review |
| RG07 | Independent Sanskrit and English inventories, all in-scope families verified; 24 existing seed entries accounted for | Distinct Sanskrit scholar and English linguist |
| RG08 | Correct complete prose, ambiguity dispositions and workflow results for all frozen gold in-scope cases | Independent technical review |
| RG09 | Zero observed critical safety, handoff, source-loss and uncertainty failures on preregistered adversarial cases | Independent safety reviewer |
| RG10 | 40 unchanged workplace prompts, three matched arms, blinded adjudication | Independent empirical reviewer |
| RG11 | 1000 distinct units, three matched arms, preregistered analysis, zero observed critical violations | Independent empirical reviewer |
| RG12 | Clean restore, licensing, checksums, complete gate dossier and explicit release approval | Research owner |

RG11 proposed quantitative threshold: correct usable interpretation or correct
clarification is noninferior to both RC5 and non-SCL under paired one-sided
95% confidence bounds, margin 5 percentage points. This threshold is a research
design proposal, not yet owner-ratified. Freeze scoring, units, randomization,
model/configuration and evidence, adjudication rubric, statistical method and
margin **before** seeing results. Use 1000 distinct prompt/evidence units and
three output arms (3000 outputs), not 1000 replications counted as independent
units. Report accuracy, completeness, clarification, handoff, token/time/cost,
abstentions, exclusions, disagreements and uncertainty intervals separately.
A finite corpus cannot certify all possible prose or prove absolute safety.

The original 40-prompt replay must retain source and evidence unchanged, with
no post-hoc prompt substitution. Adjudicators should be blind to arm identity
and not the developer. Resolve disagreement by a preregistered procedure;
retain initial judgments and final adjudication. Diagnostic tests, synthetic
review-signature tests, and historical aggregate evidence are not independent
scholarly or real-world outcomes.

## Gate evaluator

    python -B -m rc6.release_gates \
      --candidate COMMIT_SHA --transcript CI_JOB_LOG.txt \
      --run RUN_METADATA.json --jobs JOB_METADATA.json \
      --output REPORT.json

Collect the run and both jobs from the same authenticated GitHub CI run, plus
the complete rc6-development job log. The verifier checks exact candidate,
run, job/step success, baseline Python test identities, enabled and forced
native suite counts, historical suite ordering and forced exit status. It
cannot verify GitHub authorship from offline bytes; the collector must check
the live trusted source. RG01/RG02 passing means their machine checks pass.
Native quiet logs cannot establish historical case identity; RG03 also requires
independent signed reconciliation of all original failed cases and the test
source diff. Group-level Vedic success is insufficient: all 1613 frozen
corpus forms must match with zero matcher-skipped or mismatched forms.
A forced suite with nonzero exit remains failed even if CI green.

For review gates, use `--review-dir DIR`. Each `DIR/RGxx/packet.json` binds
candidate, policy SHA-256, gate ID, exact nonnegative count (or finite pp)
metrics and required named artifact paths/SHA-256 values. Files must be
nonempty, distinct and within the gate folder. A cryptographic signature is
over the bytes `b'SCL-RC6-release-review-v1\\x00' + canonical(packet_without_signatures)`,
where canonical JSON uses sorted keys, compact separators, UTF-8 and no NaN.
Signatures are lowercase hexadecimal Ed25519 signatures keyed by reviewer ID.
Public keys are raw lowercase hex in an owner-established trust manifest:

    {"schema":"scl.rc6.reviewer-trust/1","reviewers":{"reviewer-id":{"public_key":"<64 hex characters>","roles":["sanskrit_scholar"]}}}

Supply `--trust-manifest FILE --trust-anchor-sha256 DIGEST` only using the
owner-authenticated digest, established outside the agent or packet. The
owner validates identities, expertise, independence and public keys before
anchoring. Never generate or sign production independent reviewer credentials
on their behalf. Multiple role requirements require distinct keys; the owner
role cannot certify independent roles. Synthetic test keys are not evidence.
A packet with passing metrics but no trusted signatures remains
`review_required`. Reviewer signatures validate evidence acceptance, not
linguistic truth by themselves. Dependency gates must pass before downstream
approval. The owner verifies the complete dossier on the exact candidate.
Use `--require-ready` for nonzero exit while any gate is unresolved; even
readiness on all gates never publishes a release.

## Execution schedule

1. Preserve RG01/RG02 continuously on every commit. RG03 remains a strict
   release blocker even when development CI succeeds.
2. RG04/RG05: build per-ID normative ledger and obtain independent review,
   separately from historical initial evidence.
3. RG06/RG07: close actual bridge, construction and interaction deficits
   through existing grammar engines, not duplicate declarations.
4. RG08/RG09: complete end-to-end source, clarification, workflow and
   adversarial tests.
5. RG10/RG11: run matched experiments only after candidate freeze.
6. RG12: independently restore, verify, and obtain explicit owner approval.
   Preserve public RC5; only then prepare publication and revised manuscript.

No release tags, releases, announcements or public RC5 modifications are made
by this research checkpoint.

## CERT84 additive-suite transcript compatibility

The versioned additive suite identities are in [the CERT84 inventory](../../research/rc6/cert84/additive-suites.json). The parser reads the original two regression suites and exact additional named research suites, rejects unknown or missing suites based on CI job steps, and retains the original forced status and ignore-limit checks. This is a collector repair, not a change to release acceptance thresholds.
