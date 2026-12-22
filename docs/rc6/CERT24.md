# SCL RC6 CERT24 — bounded completion of Pāda 6.2 execution evidence

Private research checkpoint, 22 December 2026 (Vancouver). **Release gate: HOLD.**

Base: CERT23 commit `2906ae3a299ab9c1b0c28c86bc6fd87240fbf4c0` on
`development/rc6-cert23`. All five modified pre-existing native source blobs
were matched byte-for-byte against that branch before edits. The unchanged
public RC5 and main are outside this checkpoint.

## Evidence result

- New positive derivation IDs: 13 (11 remaining 6.2 IDs, plus 2.1.28 and 3.4.14).
- 2,658 positive + separate 5.4.5 negative = 2,659/3,983 (66.76%).
- Pāda 6.2: 199/199 IDs with initial executable evidence, not full normative certification.
- Chapter 6: 505/736; Chapter 7: 417/438; remaining 1,324 overall.
- 130 more IDs to reach 70%; 528 to 80%; 926 to 90%.
- Strict independently normative certified: 0.

## Code and limitations

Implements bounded accent inheritance, simultaneous accents, optional accents,
typed adjacent gati/krdanta cases, Vedic-only restrictions, and provenance
for uttarapada-vrddhi rather than guessing from a long vowel. The 3.4.14
Vedic suffix admission is restricted to pari+pA with karma/bhāva; 2.1.28
admits attested temporal compounds. Exact accent and nonapplication controls
are included. The edition numbering is retained even if a commentary page's
heading uses another number. See source_scope.csv and new-exact-witnesses.json.

This is not a complete implementation of any whole rule family. The old
ignored eka/daSan example still needs preparation; the new dvi/daSan stem
is the witness for 6.2.35. The aDi branch of 6.2.53 and the three-variant
muKa case in 6.2.110 remain open, as do deep compounds, all suffix types,
and all independently adjudicated normative specifications. Lexical domain
restrictions are explicit. The full Chapter 7 residual, clause adapter,
consolidated SCL register, sentence/paragraph/workflow, and real-work prompt
comparisons remain subsequent milestones.

## Verification

Fresh paired native tests: CERT24 22 passed; previous CERT6–23 532 enabled
passed (10 ignored); supplemental 1,320 passed (37 ignored). Forced Kāśikā
2,149 passed / 62 failed, with identical failure set and no loss of earlier
paired-suite rule witnesses. Native codec 15/15; 5.4.5 negative unit 1/1.
Forced Vedic corpus 0/3 full-match groups, unresolved. RC5 module tests 419/419
with pinned tzdata 2026.6 and PYTHONTZPATH empty; other inherited tests
1,366/1,366. Initial unpinned RC5 run had three date review errors, corrected
by running in the required timezone-data configuration, not changing RC5.
RC6 198/198 with SCL_NATIVE_BINARY set; native context 30/30, bridge 8,593 exact
and 1,525 untranslated. These are developer-built diagnostics, not independent
evidence of unrestricted Sanskrit or workplace accuracy.

## Reproduction

This archive embeds the unmodified CERT23 archive (SHA-256
695d0cb537929441876d49102b930c7e91b769042be4b93b2ae18da568f96628)
and the CERT24 changed source files in `delta/rust-source`. Run
`python restore.py` beside this file to reconstruct cumulative source and
copy the new evidence. Then from reconstructed rust-source:

    cargo build --locked -p scl-cert-runner --bins
    SCL_CERT_AUDIT=/absolute/fresh.jsonl cargo test --locked -p scl-cert-runner --test cert24 -- --test-threads=1

For complete fresh evidence repeat cert6–cert24, supplemental and kashika
twice with fresh audit paths (kashika uses --include-ignored); regenerate
the separate negative unit log and run evidence-cert24/build_ledger.py with
the inherited evidence directory. The inherited RC5 source and cumulative
Python overlay are required for Python checks. The private Vedic corpus
remains inherited from CERT23 and must not be republished without its
redistribution review. No binaries or third-party corpus changes are
published by this delta. Vidyut-derived source retains the inherited MIT
licensing/attribution and SCL's own existing licensing.
