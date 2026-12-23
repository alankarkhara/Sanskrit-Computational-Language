# CERT41: native contextual composition and diagnostics

Creator: Alankar Sukhdev Singh Khara. Development only, based on CERT40.
## Implementation
- `rc6/g3_clause.py`: native modality and temporal licensing now precedes
  finite morphology, unions alternative candidates without conflating the
  contributing rule IDs, retains abstract/unrealized licenses, and refuses
  morphology on a provisional native context. Legacy compatibility functions
  and return fields are preserved. `complete` means all returned candidates
  realized; it never means exhaustive grammatical analysis.
- `rc6-native/vidyut-prakriya/src/tripadi/pada_8_2.rs`: explicit bounded
  nipātana on unprefixed kta stem, no following terms. 8.2.58 (wealth or
  recognized status: vitta), 8.2.59 (shard denotation: bhitta), 8.2.60
  (debt: ṛṇa); default forms unchanged. The enum and runner expose these
  explicit contexts. Unsupported root/suffix/context combinations fail closed.
  Sources: [8.2.58](https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/8/8.2.58.htm),
  [8.2.59](https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/8/8.2.59.htm),
  [8.2.60](https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/8/8.2.60.htm).
  The lexical senses are caller premises, not meaning inferred from text.
- `rc6/test_cert41.py`: native dispatch, branch alternatives, provenance,
  provisional and absent premises, prohibition, ordinary tense, explicit
  lexical positive and negative tests. The new lexical cases intentionally
  do not modify the older untyped Kāśikā fixtures.
- Restored the three Vedic diagnostic TSVs (826 + 605 + 182 = 1,613 data
  rows), with separate attribution. Historical data retained unchanged.
- CI's RC6 Python regression pipeline now fails on the actual test exit status.
## Outstanding
The prior forced diagnostic inventory has 62 failures in 60 rule identifiers:
15 missing-only, 6 additional-only, 41 both. Each discrepancy is recorded
without silently changing gold sets. A mismatch is not a proof that either
the fixture or the engine is wrong; adjudicate semantic scope and surface
derivation independently. No forced diagnostic is reclassified merely because
a scoped new case passes. Complete independent normative certification,
unrestricted text analysis, ambiguity clarification and validated workflow
authority remain separate release gates. Native initial evidence remains
3,983/3,983, with no new identifiers to add.

## Compatibility correction after initial CI
CI run 51212727939 passed every new CERT41 case, but one inherited native
temporal bridge test failed because the previously optional flags were absent.
The corrected native adapter forwards neutral values only for omitted flags
whose irrelevance follows explicitly from the time/construction, and records
those flags in `inapplicable_premises`. The original premises remain available
in `original_premises`. Relevant omitted flags and explicit nulls remain
unknown, not false. One focused regression test covers the correction.
