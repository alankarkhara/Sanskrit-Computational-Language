# SCL RC6 CERT25 — Chapter 7 morphological integration
Research creator: Alankar Sukhdev Singh Khara. Development research only; RC5 remains the public release.

Parent source: CERT24 archive SHA256 b7703c0c4cd6cb081d698fab8c4cce6f3eb343ab40480f83493048388d4100b1, Git commit 59a7fe13b3e9d3c52dd291f6bc73328a70f4bbf8. The branch subsequently advanced through CI-only 4bb9ee1f15cf1f010173370c0c6832b896b7447d, whose native original blob SHAs were verified before publishing.

## Evidence gate
Eleven new distinct rule identifiers, 2669 positive and one independently tested negative execution identifier (5.4.5). Combined 2670/3983 (67.03%). Chapter 7 is 428/438, Pāda 6.2 remains 199/199; Chapter 5 remains 555/555 combined. 1313 identifiers remain, with 119 more required for 70%. 517 to 80%, 915 to 90%.

New scopes and sources are in source_scope.csv, exact paired witnesses in new-exact-witnesses.json, and cumulative ledger and backlog in evidence files. Commentary sources are consulted for specifications, not copied wholesale; inherited MIT Vidyut source notices and corpus attribution remain in the immutable base. Corpus licensing review is not declared complete.

## Engineering and verification
- Replaced bounded Vedic endings, applied phrase-specific sandhi, added Vedic it augmentation and dhA substitution, enabled typed feminine alternate forms and optional long A, and implemented the attested Vedic zUN perfect across pada, augmentation and reduplication. Retain variants instead of choosing one without evidence.
- 25 enabled CERT25 tests; 554 inherited CERT6–24 enabled; 1320 supplemental; forced Kashika 2149 passed and same 62 failed; three forced Vedic groups still fail. Paired exact traces and result sets identical for all run suites, with no prior rule witness loss.
- Native bridge 8593 exact and 1525 untranslated. Fresh RC6 Python 198/198, RC5 module 419/419, inherited Python 1366/1366. Full native-to-clause integration not completed.
- These are bounded developer-designed diagnostic witnesses. No rule is independently and comprehensively normatively certified by this checkpoint. The public release gate remains HOLD.

## Remaining Chapter 7
7.1.51, 7.1.57, 7.1.103, 7.2.26, 7.2.32, 7.2.69, 7.3.45, 7.4.38, 7.4.39, 7.4.65.
These require typed desire semantics, verse-end/recension context, rare unadi derivation and prefix/negation or study semantics, exact fixed phrase licensing, pronoun akac placement and Vedic yaN-luk dependencies. A generic is_chandasi boolean is insufficient for recension- or verse-position-specific rules. No speculative coverage was credited.
