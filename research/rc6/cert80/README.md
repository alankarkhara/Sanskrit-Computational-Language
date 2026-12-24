# CERT80 — historical inflection, stem grade and competing analysis expansion

SCL RC6 development research. Creator Alankar Sukhdev Singh Khara. Parent CERT79; work local only and not release authorization.

## Implemented
- Source-scoped leṬ-on-luṄ preservation of long ā in the actual root-aorist branch of dhā (when sic is only a lopped placeholder), using Whitney §836; original 1.2.17 path still available.
- Lengthened grade for the actual non-iṭ sigmatic stem of sah (Whitney §887 and Kümmel, s.v. sah), optional weak radical/long reduplication for the perfect of vṛdh (§§811,815), and strong root/glide before bare first-singular ā (§§558,560). New exact surfaces include dhāmahe, sākṣāma, sākṣate, vāvṛdhāti, vāvṛdhate, stavā, ayā, and bravā. The correct SLP1 vfD spelling is explicitly recognized. An additional active root-aorist candidate of dṛś follows §836.
- Two source-tuple-scoped present lexical routes, the ṛṇu stem associated with the ṛ/ṛch family and pṛṇa thematic stem (§§716,731); the latter is already inflectional, so extra guṇa is not inferred. This is not a claim of productive historical stem derivation.
- Separate replay: root-aorist dṛś, thematic aorist mṛ, preformed augmentless amama and mina (the Lan representation is an inflection proxy, not a claim of imperfect tense for the original aorist), ṛṇva and īya indicative stems, augmentless bādh, native middle aorist optative muc, thematicized perfect imperative jujoṣa, and opt-in -si imperative morphology. Source tuple and person/number determine replay scope, never target string. For -si, juṣ, rad, naś and sah have additional exact surfaces; hu and śru remain unsuccessful. Native root/ending choices and historical sibilant contraction are explicit and preserve ordinary variants; saṃhitā accent is not verified. No source annotation, original target, or raw expectation is changed.
- All 81 alternate rows remain diagnostics. Alternative stem/mood or proxy inflection does not adjudicate the reading. No new independent scholarly approval is claimed.

## Fixed-row audit
| Group | CERT79 | CERT80 | Total |
|---|---:|---:|---:|
| Present | 733 | 744 | 826 |
| Aorist | 539 | 544 | 605 |
| Perfect | 140 | 142 | 182 |
| Total | 1412 | 1430 | 1613 |

18 strict gains: all 1613 rows generate candidate outputs, all earlier raw candidate identities, prior exact candidates and surface outputs retained. Separate competing-analysis lane: 81 attempted, 64 further matching surfaces on strict failing rows (29 new relative to CERT79); all parent alternate outputs and identities retained. 183 strict mismatches, including 64 alternative matches awaiting adjudication; 119 have neither match. Diagnostic union 1494/1613, not the strict score. All 3 aggregate Vedic full-match assertions remain failing.

## Provenance and reproducibility
- Whitney, Sanskrit Grammar, §§558,560,624,716,731,743,811,814–815,836,862,864,887,895: https://en.wikisource.org/wiki/Sanskrit_Grammar_(Whitney)
- Whitney, Roots, Verb-Forms and Primary Derivatives, s.v. i (class IV īya): https://samskrtam.ru/whitney-roots/root_1_i.html
- G. Cardona, The Vedic Imperatives in -si, Language 41 (1965): https://www.cambridge.org/core/journals/language/article/abs/vedic-imperatives-in-si/FB76C61C774720922EAD108E22CCBACD
- Kümmel, Vedische Verbliste, s.v. sah: https://www.gw.uni-jena.de/phifakmedia/5330/kuemmel-vved.pdf
- UZH Atharvaveda edition 4.19.7, thematic aorist annotation in a textual parallel to the mṛ Rigvedic material: https://www.atharvaveda-online.uzh.ch/edition/04/019/07?word=3_06
The last evidence supports considering a competing aorist analysis, not an authorized reannotation of Rigveda.

Run the Vedic tests with SCL_CERT_VEDIC_ALL_OUTPUTS=1, SCL_CERT_VEDIC_ROW_AUDIT, SCL_CERT_VEDIC_ALTERNATE_AUDIT, and SCL_CERT_VEDIC_PROFILE_TRACE; compare the previous and current raw JSONL using verify_rows.py, then verify_alternates.py with current raw, current alternative, and parent alternative paths. The latter enforces the frozen scope, explicit augment skipping solely for Lan proxy candidates, prior exact/outputs, and prohibition on production authorization. The fixed corpus remains unchanged. See verification.json and residual-inventory.csv.

Initial 3983 Pāṇinian execution-evidence IDs inherited, not evidence of independent normative certification. No new Alankar Rule entries; preserve taxonomy, RC5 public API and prior research evidence. No GitHub actions or release changes.
