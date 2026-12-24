# CERT81 — source-conditioned historical inflection and annotation-cell replay

Research owner: Alankar Sukhdev Singh Khara. Parent CERT80; local only.

## Scope and implementation
A new research-only historical inflection adapter (replay.py) uses the retained
CERT80 native runtime for source-conditioned, preformed historical stem and
person/number alternatives. Requests are determined only by group, lemma,
root/prefix scope and original grammatical cell. The target surface is read
only after the native response. The adapter records the original and alternative
cells, requested voice, historical stem proxy, source, native derivation history,
all outputs and the independent-adjudication and execution prohibitions.

This is explicitly an **inflection proxy**, not new native historical stem
generation or approval of the alternative analysis. It does not rewrite the
corpus, relax strict expectations, modify the native engine or enter rc6.runtime.
Native source, Alankar register and original RC5 interfaces are unchanged.

Examples:
- Whitney §893 documents second-dual parṣathas and dāsathas, third-dual
  pāsatas, yaṃsatas and yakṣatas. The alternate grammatical cells are kept
  separate; eight previously unmatched records have matching proxy surfaces.
- For reduplicated aorist subjunctives, Macdonell §515 supports the historical
  stem families behind cukrudhāma, rīramāma, rīradhā, pispṛśati, sīṣadhāti,
  sīṣadhāma and vocāvahai. The inflection proxies do not certify their
  reduplication or native historical stem derivations.
- Present dabh and śikṣ lexical alternatives, perfect añj and aś historical
  reduplication alternatives, and additional sigmatic aorist inflection tests.
- Failed attempts are retained, including dhā middle dual, jū, ran and trā
  cases. Exact proxy matching is not independent adjudication.

Sources:
- Whitney, Sanskrit Grammar §§788,836,893, https://en.wikisource.org/wiki/Sanskrit_Grammar_(Whitney)
- Whitney, Roots, Verb-Forms and Primary Derivatives, s.v. dabh,
  https://samskrtam.ru/whitney-roots/
- Macdonell, Vedic Grammar (1910), §515 and perfect imperative discussion,
  https://archive.org/details/vedicgrammar00macduoft
- Kümmel, Vedische Verbliste, s.v. śikṣ and jū,
  https://www.gw.uni-jena.de/phifakmedia/5330/kuemmel-vved.pdf

The cited sources support research hypotheses; they are not a new scholar-signed
certification. Inspect the derivation traces and attestations before integrating
any proxy stem or reannotating a source record.

## Results
- Frozen raw CERT80: 1,430/1,613 (88.65%), unchanged, all row dictionaries
  reproduced exactly by the retained native Vedic test binary.
- CERT80 competing analysis: 64 additional matches, 81 attempted; all row
  dictionaries reproduced exactly.
- CERT81 proxy lane: 46 scoped attempts, 25 additional matches (4 present,
  19 aorist, 2 perfect). Combined diagnostic union 1,519/1,613 (94.17%),
  94 remaining without either strict or alternate/proxy match.
- All three strict aggregate Vedic assertions remain failing.
- 20/20 new dependency-free tests, including scope, target-independence,
  authority and cell tampering, frozen evidence and repeat native replay.
- Retained native binaries freshly executed: focused Vedic 10/10; supplemental
  1,320/1,320; enabled Kāśikā 2,210/2,210; raw forced Kāśikā 2,244/2,291.
- Inherited only (not freshly executed): RC5 419/419; RC6 491/491;
  source-scoped Kāśikā 2,291/2,291 (47 source-scoped obligations),
  3,983 initial Pāṇinian execution evidence IDs. No normative certification.
- No new Alankar Rules. No GitHub action or release authorization.

## Reproduction
The environment lost its Rust compiler and Python test dependencies; the actual
retained native executables were tested, not freshly compiled. The archive has
the Linux x86-64 native runner and Vedic test executable in evidence/bin, along
with their hashes. They are retained only for reproducibility of this checkpoint.
On a compatible host, extract, then from the archive root:

    python SCL-CERT81/research/rc6/cert81/replay.py       evidence/cert80-verified.jsonl evidence/cert80-verified-alternate.jsonl       evidence/cert81-fresh-raw.jsonl evidence/cert81-fresh-alt.jsonl       evidence/bin/scl-cert-runner /tmp/cert81-proxy.jsonl

For replay tests run test_replay.py with CERT81_RAW, CERT81_ALT,
CERT81_REPLAY and CERT81_BINARY pointing to those input/output paths.
To regenerate the strict raw audit, run the retained Vedic binary from
SCL-CERT81/rc6-native/scl-cert-runner with the three CERT80 environment flags
as documented in CERT80. It will intentionally exit nonzero due to the three
unresolved group assertions. Restore the compiler and dependencies before
any native source change, strict closure or release gate. Preserve the fixed
strict corpus, candidate and alternate evidence throughout.
