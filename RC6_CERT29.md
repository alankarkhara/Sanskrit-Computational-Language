# SCL RC6 CERT29 — 90% combined bounded evidence
Creator: Alankar Sukhdev Singh Khara. Private Sanskrit Plus research checkpoint; RC5 release unchanged; RC6 release gate HOLD.

## Results
CERT28 3,187/3,983; CERT29 adds 416 distinct previously unwitnessed IDs, of which 248 are Chapter 4 and 168 Chapter 8. Combined 3,603/3,983 (90.45945267386392%), 380 outstanding. 431 positive/changed-premise paired fixtures, generated predominantly from the formal specification tables, with separate concrete output and interaction cases. These are developer diagnostics, not independent validation. Native evidence remains 2,669 positive + 1 negative (2,670 total; 1,313 native gaps). No claim of new native rule coverage or strict independent normative certification.

## Functionality
- panini_taddhita29: guarded feminine, descent, designation and taddhita licenses, elision, accent and lexical exceptions. Preserves alternatives and reports incomplete conditions; incomplete inherited-only scope rows deliberately excluded.
- panini_recitation29: duplication, amredita, low pitch/retained pitch, position, contextual pluta duration (typed metadata, not audio). Optional variants preserved.
- panini_phonology29: restricted Tripadi transformations with SLP1 intermediate forms, optional branches, exceptions, retroflexion, ru markers and nasalization.
- g3_clause and native_clause_deriver: explicit nominal licenses can query either compatibility or native taddhita morphology in narrow, matching-base cases; morphology queries do not establish the semantic sense. All results mark semantic constraint unverified, nonexhaustive and never authorize execution. Recitation callable through Grammar. No automatic interpretation of raw clauses inferred.
- New independent-of-table developer assertions cover specific forms, ambiguity, exceptions, interaction and precedence, plus both bridge paths. Not a comprehensive rule-by-rule source adjudication.

## Sources and limitations
Selected edition is inherited. Source register points to Sanskrit Documents traditional commentaries and chapter-level Granthalayah commentary; no modern translation or commentary corpus copied. Examples and machine predicates represent developer interpretations, not independently checked normative specifications. Some rules are narrow lexical guards, default-scope conditions rely on caller declarations, and exclusion/retention evidence differs from positive final-surface derivation. No claim of full anuvrtti or precedence, automatic class membership determination, Vedic recitation, or completeness of unknown dependencies. In particular the 431 fixtures are mostly specification-derived and do not independently validate the spec itself. Exact phonological operations are intermediate, not necessarily final forms after downstream rules. Full licensing and attribution audit remains pending.

## Verification
Fresh RC5 419/419; RC6 211 passed, 14 skipped (225 collected without native binary); inherited supplemental 1,366/1,366. Archived CERT23 native runner separately passed 14/14 adapter tests including new nominal bridge. CERT29 7 enabled test methods passed, plus 1 native method separately; six include repeated rule-level subtests. No latest CERT25 Rust rebuild, no remeasurement of native bridge corpus, forced Kashika failures, or three Vedic full-match groups. Workplace 40 and 1,000 data-point comparison remain outstanding.

## Reproduction
Run restore.py on a fresh extracted checkpoint. See restored source path printed. From the restored Python project:
```
export PYTHONPATH=. PYTHONTZPATH=''
python -m unittest discover -s rc5 -p 'test*.py'
CERT29_WITNESSES=/absolute/path/to/evidence/witnesses.json python -m unittest discover -s rc6 -p 'test*.py'
python -m unittest discover -s tests -p 'test*.py'
```
Configure SCL_NATIVE_BINARY to run rc6.test_native_backend, rc6.test_cert26.Cert26NativeClause, rc6.test_cert28.Clause28.test_native_morphology_bridge, rc6.test_cert29.Clause29.test_native_nominal_bridge. Unset CERT29_WITNESSES for a partial suite. Run build_ledger.py with CERT28 ledger and selected sutrapatha.tsv path. All new witnesses are in the checkpoint; GitHub may store compressed witness JSON, decompress before ledger rebuild.
## Next target
380 IDs: Ch1 7, Ch2 3, Ch3 71, Ch4 47, Ch6 231, Ch8 21. Chapters 5 and 7 have initial evidence for all IDs. Complete residual rule families first, then independent normative review, native derivation and clause integration, SCL sentence/paragraph/discourse/workflow register, validation and publication gates. No public release announcement.
