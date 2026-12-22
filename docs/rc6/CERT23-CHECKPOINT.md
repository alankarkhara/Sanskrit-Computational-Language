# SCL RC6-CERT23 — compound gender and accent integration
Private research checkpoint, December 22, 2026 (Vancouver). Release gate HOLD.

## Verified rule evidence
Positive 2645/3983 (66.41%), +48 relative to CERT22. With separate 5.4.5
negative execution: 2646/3983 (66.43%), residual 1337. To 70%: 143 more IDs.
Pāda 6.2: 188/199 (94.47%, +42); Chapter 6: 494/736 (+43);
Chapter 2: +4; Chapter 8: +1. Chapter 5 remains 555/555 combined and
Chapter 7 remains 417/438. Strict independent normative certification: 0.
These are evidence-covered distinct rule IDs, not a count of fully implemented
rules, full Sanskrit grammar coverage, independent certification or parse accuracy.

## Implementation and scope
Adds source-bounded compound gender, compound accent, dual accents, optional
alternatives, typed semantic conditions, Vedic-context guard, and fixes in
kap and dvandva preparation. Fifteen SamasaArtha labels added to native
enum, Lisp codec and vocabulary (some scaffolding). Integrates 43 passing
new cases; 48 new exact trace IDs. Each source link and witness is recorded
in evidence/source-register.csv. Tests and rule IDs are not one-to-one.
Source examples are bounded lexical and semantic inputs; not every alternative,
morphological lineage, semantic sense or multi-member precedence is covered.
6.2.28 covers two alternatives, not the third interpretation; 6.2.197
covers dvipād, 6.2.170 covers a source example; 6.2.199 is uncounted scaffolding.
The old 6.2.174 fixture's kap surface accent was corrected from suyava/ka
to suya/vaka in line with the penultimate udātta condition (Kāśikā/Nyāsa
source, https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/6/6.2.174.htm).
The typed kap detection now actually executes the rule. This is an explicit
change of previous expected result, not an untouched historical regression.
Five ignored cases remain: 6.2.35 (eka/daSan preparation), 7.3.45
(akac placement), and 7.3.46–48 (upstream feminine stem shortening).
No new evidence claimed for these. Rustfmt unavailable.

## Verification
CERT23 43 passed / 5 ignored; previous CERT6–22 489 passed / 5 ignored.
Paired traces byte identical; supplemental 1320 passed / 37 ignored.
Forced Kāśikā 2149 passed / 62 failed, unchanged failure set.
Codec 15/15, separate negative execution test 1/1. Python overlay 198/198;
native requests 30/30; bridge 8593 exact / 1525 untranslated.
Forced Vedic corpus still fails all three full-match groups.
No new regression detected within these suites, but full RC5 backward
compatibility, unrestricted grammar, independent normative verification,
clause/paragraph and workflow ambiguity tests and real-world benchmarks
remain obligations. No commit or push.

## Reproduce
Use pinned toolchain and inherited RC6 overlay from CERT22-base.
From rust-source: cargo build --locked -p scl-cert-runner --bins.
For cert6–cert23, supplemental, and kashika (add --include-ignored for kashika),
run twice using SCL_CERT_AUDIT=<fresh absolute path jsonl> cargo test --locked
-p scl-cert-runner --test <suite> -- --test-threads=1.
Run python evidence/build_ledger.py and evidence/verify_prohibition.py
after generating the 5.4.5 negative execution log.
cargo test --locked -p vidyut-prakriya --lib explicit_5_4_5_blocks_kan_with_trace -- --nocapture
cargo test --locked -p vidyut-prakriya --lib vyakarana_lisp_codec
cargo test --locked -p scl-cert-runner --test vedic -- --include-ignored --test-threads=1 --nocapture
Run python evidence/native_context.py <binary> and bridge_conformance.py
<binary> from inherited Python overlay.

## Next
Close 11 remaining 6.2 IDs: 35,49–53,55,61,105,110,199.
Then prioritize 6.1/6.3 and morphology dependencies in Chapter 7.
