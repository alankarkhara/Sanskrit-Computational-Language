# SCL RC6 CERT39 — native phonology, recitation and designation
Cumulative private research checkpoint — Alankar Sukhdev Singh Khara.
Development branch `development/rc6-cert23`; public RC5/main unchanged;
RC6 remains unreleased.

## Verified progress
CERT38: 3,230/3,983 (81.0947%) native execution-evidence IDs.
CERT39: 3,609/3,983 (90.6101%), +379 distinct IDs; 374 remain.
418 paired diagnostics passed, 400 unique IDs, 21 previously covered.
Chapter 3 +2, Chapter 4 +7, Chapter 6 +214, Chapter 8 +156.
Chapter 4, 5 and 7 have complete initial native evidence. Remaining by
chapter: 1 (132), 2 (109), 3 (109), 6 (5), 8 (19).
The new native evidence consists of bounded actual typed phonological
operations, accent and designation operations, not unrestricted Sanskrit
surface derivation or independent philological certification.

Chapter coverage: 1: 219/351; 2: 159/268; 3: 522/631; 4: 635/635;
5: 555/555; 6: 731/736; 7: 438/438; 8: 350/369.

## Fresh regression
Code commit: 10f2d810dae626aabc0f2ae953486ef9f929a811.
CI: https://github.com/alankarkhara/Sanskrit-Computational-Language/actions/runs/51205740953.
Both jobs succeeded. RC5 419/419; RC6 278/278; CERT39 13/13 Rust test
groups including 418/418 paired cases, uncertainty and precedence;
CERT38 5/5 groups (439/439 pairs); CERT37 2/2 (113/113 pairs);
CERT36 4/4; CERT35 5/5; CERT34 4/4; CERT24 22/22; CERT25 25/25;
CERT6–23 532/532 enabled (10 ignored); supplemental 1320/1320 (37 ignored);
Kāśikā 2133/2133 enabled (78 ignored). Forced Kāśikā 2149 passed,
62 failed with unchanged exact failure identifiers. Forced Vedic
compilation blocked by three external corpus TSVs missing from GitHub;
no fresh Vedic pass/fail claim. Historical comparison audit 27,927
overlapping records, 27,865 exact; five IDs already had evidence.
Native bridge translation residual, unrestricted workplace accuracy and
normative review remain outstanding.

## Architecture and restoration
Verify SHA256SUMS and run restore.py in a clean directory with adequate
disk space. It recursively restores the unchanged CERT38-base.zip
and overlays CERT39 files. The module phonology39.rs calculates actual
SLP1 intermediate string transforms and accent position operations from
bounded typed facts; it explicitly flags attested-only operations.
Unknown facts, alternative forms and possible exceptions remain visible.
Native G3 typed phonology uses the selected backend; previous compatibility
APIs are retained. The historical tadrāja designation is a bounded
example only and is not a modern social classification. No caller-supplied
rule ID is needed. The six newly credited Chapter 4 scopes execute the
CERT38 native affix compositor on direct positive and negative fixtures.

Evidence includes the 3,983-row ledger, fixed fixtures, rule registers,
exact native output witnesses, remaining IDs, and regression logs.
Reproduce the ledger: verify_ledger.py BASELINE FIXTURES_FOLDER PROBES OUTPUT.
Profile hashes and reproduction generator are in the research directory.
See native-overlay/research/rc6/cert39/IMPLEMENTATION.md.

## Remaining work
374 native evidence IDs; next focus Chapter 1–3 grammatical designations,
compound licensing, tense/modal semantics and the 24 chapter 6/8 residuals.
Strict independent normative specifications, licensing and attribution,
comprehensive exception/interaction validation, native derivation gap,
unrestricted semantic premise extraction, sentence/paragraph/workflow
clarification and 40/1000 comparison gates remain separate. This is not an
RC6 release candidate or a claim of complete Sanskrit understanding.
