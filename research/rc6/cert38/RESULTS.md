# SCL RC6 CERT38 — native contextual affix and linked-predicate licensing
Cumulative private research checkpoint — Alankar Sukhdev Singh Khara.
Development branch `development/rc6-cert23`; public RC5/main unchanged;
RC6 is not released.

## Verified progress
CERT37: 2,828/3,983 (71.0018%) distinct native execution-evidence IDs.
CERT38: 3,230/3,983 (81.0947%), +402 distinct IDs. 753 remain without initial
native evidence; 355 more to 90%. 439 paired fixture cases, all passed,
412 unique rule IDs, 10 already covered. Unique newly credited IDs by
domain (deduplicated in nominal/affix/nonfinite/predicate order):
nominal 238; contextual affix 101; nonfinite 49; predicate 14.
Chapter 3 +124 and chapter 4 +278. All new evidence is **bounded native typed
licensing** rather than native surface derivation. Prior native execution
evidence remains unchanged. Earlier initial typed evidence for 3,983/3,983
does not establish full normative coverage.

Chapter coverage:
1: 219/351; 2: 159/268; 3: 520/631; 4: 628/635; 5: 555/555;
6: 517/736; 7: 438/438; 8: 194/369.

## Fresh regression
Verified code commit: 4868c23b3b28d5e89a85a9a28d51aab220112134.
CI: https://github.com/alankarkhara/Sanskrit-Computational-Language/actions/runs/51188986981.
Both jobs succeeded. RC5 419/419; RC6 276/276; CERT38 Rust 5/5 test groups
(439/439 paired tests, explicit interaction, precedence and uncertainty tests);
CERT37 2/2 groups (113/113 paired probes); CERT36 4/4 groups; CERT35 5/5;
CERT34 4/4; CERT24 22/22; CERT25 25/25; CERT6–23 532/532 enabled (10 ignored);
supplemental 1320/1320 (37 ignored); Kāśikā 2133/2133 enabled (78 ignored).
Forced Kāśikā 2149 passed, 62 failed; exact failure identifiers unchanged.
Forced Vedic compilation remains blocked by three external corpus TSVs absent
from GitHub; no new Vedic pass/fail statistics. Historical audit: 27,927
overlapping comparison records, 27,865 exact, five witnessed IDs already covered.
Native bridge translation completeness, unrestricted workplace accuracy,
independent linguistic adjudication, and full normative coverage are not newly
established.

## Architecture and restoration
Verify SHA256SUMS and run restore.py in a clean directory with adequate disk
space. It recursively restores the unmodified CERT37-base.zip and overlays
CERT38 files. See native-overlay/research/rc6/cert38/IMPLEMENTATION.md.
The Rust engine loads compiled declarative profile rows from prior CERT28–30
bounded specifications and actually evaluates explicit typed premises, derives
license alternatives, handles precedence, and records unresolved exceptions.
G3 connects licensing to morphology where supported without fabricating
a surface. Existing compatibility API is retained; native instance routing is
explicit. Missing facts never become authorization. Source hashes and
deterministic profile export are documented; the selected-edition rule links
are in registers.

Evidence includes the exact positive and negative native witness records,
439 fixed pairs, 3,983-row ledger, remaining IDs, regression extract, rule
registers, and outcome summary. Reconcile the ledger with
verify_ledger.py BASELINE FIXTURES_FOLDER PROBES OUTPUT.

## Outstanding objectives
Independent normative review of rule scope, lexical inventories, exceptions,
interaction and precedence is still required. No unrestricted input semantics,
sentence or paragraph analyzer completeness or workflow authorization is
claimed. Next target is 90% native operation evidence, prioritizing the
remaining phonological, accent, compound-morphology, tense/modality and
designation rules. More complete source-grounded validation must follow.
