# CERT76 — Executable source-scoped forced gate and productive Vedic repair

Research continuation by Alankar Sukhdev Singh Khara. CERT75 parent archive
SHA-256: ba99686c3ab427ee71dfe3cc9a442d65c4892f9e3c66516aaa930c03d0e8c1d9.
Local development only. No GitHub call, merge, release, tag or announcement.

## Separate metrics

CERT72 had already boundedly adjudicated all 47 historical/staged failure
groups. CERT76 converts that evidence into a reproducible, fail-closed
executable regression gate. It always compiles the current code and executes
the **entire** original enabled and forced Kāśikā suites, including ignored
tests, before evaluating the explicitly scoped corrected obligations.
No original test or expectation is modified. The pinned historical suite
identities, source hashes and original fixture prefixes must match.

- Raw forced: 2244/2291 pass, 47 fail (44 historical + 3 staged).
- Enabled: 2210/2210 pass; 81 ignored.
- Source-scoped gate: 2291/2291 obligations satisfied (2244 direct original
  passing identities; 47 additionally covered by source-scoped evidence).
- 56 unique native replacement tests; these already occur in the raw suite,
  so the 2291 obligations are not 2291 independent newly passing tests.
- All 47 are bounded developer adjudications, with no documented independent
  approvals attached to these specific correction records. This is not
  a claim that the scholarly reviews reported by the research owner did not occur.
- Fresh source probes: CERT69 seven, CERT70 35 supported, CERT71 36,
  CERT72 21. Eleven old held/discrepant CERT70 cases remain explicitly
  nonpassing and linked to the later source-conditioned routes rather than
  silently regraded.

Example of an invalid raw input: historical 3.4.96 constructs a dhatu
with an empty string, then expects a lexical form. The corrected test
supplies actual roots and grammatical features. The raw failure is
retained. For 8.4.63, source-specific exact inventories preserve the
different cited variants; the gate does not force an arbitrary union or
pretend one source forbids the other.

Reproduce from the source root (a fresh output directory is required):

    python -B research/rc6/cert76/run_gate.py --offline --output /tmp/cert76-replay
    CERT76_NATIVE_EVIDENCE=/tmp/cert76-replay python -B -m unittest discover -s research/rc6/cert76 -v

The gate does not grant normative approval or execution/release authority.
The CI addition is local only; CI has not been triggered.

## Historical morphology profile

All additions are explicitly conditioned on chandasi, leṬ and the same
Rust-only research profile as CERT75. They do not change the public bridge,
the classical paths, or existing Pāṇinian and Alankar rule counts.

| Research ID | Implementation | Source basis | Scope and limits |
|---|---|---|---|
| VED76-01 | vikarana.rs | Whitney §836; Monier-Williams s.v. man | Optional root-aorist (zero sigmatic marker), restricted to yam/śru active and man middle; actual native inflection and sandhi follow. |
| VED76-02 | angasya/abhyasasya.rs | Whitney §787 | Optional root-initial c→k after ci reduplication for cit perfect; strong grade interacts with CERT75. No general palatal-to-velar replacement. |
| VED76-03 | angasya/abhyasasya.rs | Whitney §810 | Long reduplicative vowel of kan perfect; alternate weak reduplication preserved. |
| VED76-04 | atmanepada.rs | Whitney §§810,893; Monier-Williams s.v. yam | Optional attested active prath perfect and middle rā/yam aorist, no prefixes, agentive only. The default pada path remains. |
| VED76-05 | it_agama.rs | Whitney §893 | Optional rā non-iṭ s-aorist branch prevents late 7.2.73 from overriding the historical branch; declined branch retains the earlier profile behavior. |

Sources:
- https://en.wikisource.org/wiki/Sanskrit_Grammar_(Whitney)/Chapter_X
- https://en.wikisource.org/wiki/Sanskrit_Grammar_(Whitney)/Chapter_XI
- https://dhee.apratiratha.in/scriptures/rigveda/excerpts/5.13.2 (Monier-Williams entry man as reproduced with the verse)
- https://sanskrit.uohyd.ac.in/SKT/MW/211.html (Monier-Williams entry yam)

All surface comparisons are fixed to the 1,613 original raw corpus rows.
They are candidate evidence, not independent validation of accent, sense,
voice, annotation or normative grammatical analysis. The original three
full-match Vedic tests remain separately outstanding. The preceding
profile remains opt-in and no source correction is silently substituted.

## Fixed-row Vedic results

| Stem | CERT75 exact | CERT76 exact | Total | Residual |
|---|---:|---:|---:|---:|
| Present | 641 | 641 | 826 | 185 |
| Aorist | 385 | 440 | 605 | 165 |
| Perfect | 83 | 118 | 182 | 64 |
| Total | 1109 | 1199 | 1613 | 414 |

The 90 new exact matches preserve all prior native generated outputs,
candidate identities, raw source rows and exact candidate identities.
The first mandatory late-iṭ suppression was rejected by the preservation
audit because it removed prior rā research outputs. The final optional
branch passes that audit; both earlier and new alternatives are retained.
All 1,613 rows still have nonempty native output sets. Coverage is
74.33% exact forms, not 100% normative grammar.

Remaining release requirements include all raw Vedic mismatch groups,
independent documented adjudication of changed fixture scopes, any
remaining bridge translation gaps, unrestricted prose and workflow
completeness under evidence-preserving clarification/abstention, and the
40-workplace-prompt and 1,000-point comparative experiments. No release
criteria have been waived.
