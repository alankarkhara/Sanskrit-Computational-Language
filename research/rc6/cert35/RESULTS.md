# SCL RC6 CERT35 — larger native grammar batch
Private development checkpoint; Alankar Sukhdev Singh Khara. RC5 public release unchanged. RC6 unreleased.

## Results
CERT34: 2,674 / 3,983 bounded native-trace rule IDs.
CERT35: 2,698 / 3,983 (67.7379%), +24 distinct IDs, 1,285 remaining. All 438 Chapter 7 IDs now have at least one native trace or bounded operation witness in the cumulative ledger. This is not complete normative implementation of Chapter 7. All 3,983 IDs retain earlier initial typed evidence. Independent normative certification remains outstanding; no additional IDs claimed certified. 91 further native IDs are required to reach 70%.

Both implementation commits are on the existing development/rc6-cert23 branch:
* df565f688da513a6981d52f9244babea57fe68bf
* 4eab5d88805bf19c5cd03753ecda38c5b3c4ecdd
* Fresh CI: https://github.com/alankarkhara/Sanskrit-Computational-Language/actions/runs/51178374289 (both jobs successful). Logs and machine-readable evidence are included. RC5: 419 tests; RC6: 265; CERT24: 22; CERT25: 25; CERT34: 4; CERT35: 5 grouped Rust tests. All these suites passed. Of 33 individual diagnostic probes, 29 passed, 4 failed; group test success is not a claim of uniform diagnostic success. CERT33 replay: 515 eligible comparisons, 506 unique requests; no additional credit from replay in this ledger. Full historical native/supplemental/Kashika/Vedic suites not freshly rerun for this checkpoint.

## Remaining diagnostic failures
* 6.4.95: prahlanna expected, prahlAdita observed.
* 2.1.12: matching apagrAmam output without dedicated source-rule trace; no credit.
* 4.3.15: SEvastika expected, SOvatka observed.
* 1.3.48: expected collective-speech outputs coexist with nonmatching voice alternatives, and required scoped trace absent; no credit.

## Reproduction
The cumulative CERT34 archive is retained byte-for-byte, including earlier checkpoint lineage and source licensing. Extract the checkpoint in a fresh workspace with sufficient free storage; run python restore.py. (Full recursive restore was not rerun due to storage limits; archive integrity and base hash were verified.) The overlay includes the new Rust engine, CLI, tests, CI definition and source documentation. GitHub CI builds from the actual code rather than regenerated fixtures. See native-overlay/research/rc6/cert35/IMPLEMENTATION.md, native-rule-register.csv and evidence/ for exact provenance and restrictions. The ledger reconciler reads CERT34's ledger plus final-ci-probes.json and does not generate grammatical witnesses. No corpus was newly copied from the online sources. Native context must be explicit; no new automatic semantic inference or guarantee of unrestricted-language disambiguation is claimed.
