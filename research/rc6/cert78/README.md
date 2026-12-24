# CERT78 — historical root and s-aorist morphology; alternate-analysis replay

SCL RC6 development research. Creator Alankar Sukhdev Singh Khara. Parent CERT77. Local only; not a release.

## Implementation

Native Vedic opt-in expansions in pada selection, root-aorist vikarana/full grade, optional s-aorist iṭ and late iṭ, dual endings, lexical inflection and a separately scoped short-ur perfect-optative preformed stem. The source-bound examples are Whitney §836 (root aorist), §893 (sigmatic formations and endings), and Kümmel's Vedische Verbliste (yam, yā, stṛ, vṛ, sūd, drā, pā, mī, trā); Monier-Williams s.v. yā. The optional yakṣatām dual ending and trāsāthe branch are specific historical alternatives. Some alternatives do not resolve a raw case; their results are retained as research candidates, not licensed production readings.

Seven additive present lexical routes (paś, mī, pramī, āvivās, vivās, vivas, marmṛj) select using lemma/root/prefix only. Preformed inflection does not prove underlying derivation or word sense. For paśya, source root dṛś is suppletive in the present. For vivās, use Macdonell's Vedic Grammar desiderative formation plus the listed stem. Source-stem scopes and identifiers are machine checked. All previous candidate identities and row outputs are retained.

## Independent competing analysis lane (not independent adjudication)

Original tags, row identities, targets and assertions unchanged. A separate native diagnostic uses Whitney §676 for reduplicated present pīpaya and dīdaya (raw perfect-tagged rows), Whitney §849 for a-aorist vid (raw present-tagged rows), Whitney §§808–809 for babhū perfect optative and Lubotsky (1997) for tutur perfect optative. Perfect optative replay uses inflection of a preformed lexical stem, not proof of full perfect derivation. An explicit historical-only optional short-ur branch prevents classical 8.2.77 lengthening for the technical tutur stem; the classical and long variants are preserved. Scope is selected without consulting the target; 45 rows attempted, 35 additional exact surfaces on otherwise failing raw rows. No new adjudication or production authorization. Unresolved person/number discrepancies (e.g. pīpayataḥ) remain in the original data. The alternate lane is excluded from raw match counts and the raw forced group assertions.

## Fixed-row results

| Stem | CERT77 exact | CERT78 exact | Total | Raw remaining |
|---|---:|---:|---:|---:|
| Present | 704 | 716 | 826 | 110 |
| Aorist | 500 | 537 | 605 | 68 |
| Perfect | 125 | 133 | 182 | 49 |
| Total | 1329 | 1386 | 1613 | 227 |

All rows have native candidate outputs. 57 additional exact raw rows; 35 further alternative matches pending adjudication; 192 rows have neither match. The union is diagnostic only (1421/1613); 1386/1613 is the strict raw score. Three aggregate Vedic full-match tests remain failing.

Sources:
- Whitney, Sanskrit Grammar chs. IX §676, X §§808–810, XI §§836,849,893: https://en.wikisource.org/wiki/Sanskrit_Grammar_(Whitney)
- M. J. Kümmel, Vedische Verbliste, 09.05.2024: https://www.gw.uni-jena.de/phifakmedia/5330/kuemmel-vved.pdf
- A. Lubotsky (1997), The Indo-Iranian reflexes of PIE *CRHUV*, Sound Law and Analogy, pp.139–154.
- A. A. Macdonell, Vedic Grammar, desiderative inflection: https://archive.org/details/cu31924023050325
- Monier-Williams dictionary: https://www.sanskrit-lexicon.uni-koeln.de/
- A. M. Ruppel, The Cambridge Introduction to Sanskrit, and Learn Sanskrit Online guide https://www.learnsanskrit.org/static/pdf/guide.pdf (suppletive paśya/dṛś).

Independent normative Pāṇinian certification is not claimed. Initial execution evidence remains 3983/3983. No new Alankar Rules; prior taxonomy intact. Existing RC5 public interfaces unchanged. See verification.json, alternate-result.json and residual-inventory.csv. RC6 release remains blocked by the remaining grammar/source gates, bridge/prose/workflow and real-world comparisons. No GitHub operations.

Reproduction: run Vedic diagnostics with SCL_CERT_VEDIC_ALL_OUTPUTS=1 and SCL_CERT_VEDIC_ROW_AUDIT and SCL_CERT_VEDIC_ALTERNATE_AUDIT paths. The private archive supplies original and resulting evidence, and local regression logs. Run verify_rows.py on the prior and new raw JSONL, and verify_alternates.py on new raw and alternate JSONL. The alternate verifier checks source scope, positive surface match and forbidden authorization, without reclassifying raw results.
