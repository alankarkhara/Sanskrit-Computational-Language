# CERT77 — source-scoped Vedic morphology and lexical stem inflection

Development research only. Creator: Alankar Sukhdev Singh Khara.
Parent CERT76; no GitHub changes. Original RC5 public interfaces and data unchanged.

## Native implementation

- **Root-aorist and grade:** optional zero-marker branch for attested active juṣ, bhid, rādh, yuj and middle juṣ, yuj, dhā. Whitney §836. Full grade for bhid, juṣ, yuj before the modal vowel. Existing sigmatic branch retained.
- **Personal endings:** optional active first-person plural -mā (Whitney §248c), and riṣ second-person plural -thana (§849a). Meter/verse applicability is not inferred.
- **Aorist iṭ and competing forms:** optional iṭ for pṛ and optional blocking for mad/van (MW s.v. pṛ; Whitney §893). Optional non-modal-vowel parṣi candidate under MW classification; competing imperative interpretation remains unresolved.
- **Pada and reduplication:** active aś present Svādi (Macdonell, Vedic Grammar index); active raṇ/ran and sah perfect, optional long reduplication (Whitney §810).
- **Seven present lexical stem alternatives:** śośuc, jaṅghan, carkir, jalgul, mṛḍay, naś, ucch. Use the corpus lemma/root/prefix tuple and present-stem scope only; never the target surface form. Whitney ch. XIV and Monier-Williams s.v. mṛḍ, naś and vas (dawn). Technical upadeśas model preformed stem inflection, not full derivational certification. Three preformed intensive stems prevent additional guṇa only in the opt-in Vedic present leṬ context. No claim of Dhātupāṭha entry attestation.

All changes restricted to Vedic research profile. Exact form evidence is the union of the unmodified default route and research profile, plus explicitly source-scoped lexical alternatives. Not a proof that each profile candidate is correct or that every individual profile produces a superset of default outputs. No source row, original target, tense, person or number is changed.

## Sources (historical grammatical descriptions, not independent adjudication)

- Whitney, Sanskrit Grammar, chapter III §248c: https://en.wikisource.org/wiki/Sanskrit_Grammar_(Whitney)/Chapter_III
- Whitney, chapter IX §810: https://en.wikisource.org/wiki/Sanskrit_Grammar_(Whitney)/Chapter_IX
- Whitney, chapter XI §§836, 849a, 893: https://en.wikisource.org/wiki/Sanskrit_Grammar_(Whitney)/Chapter_XI
- Whitney, chapter XIV: https://en.wikisource.org/wiki/Sanskrit_Grammar_(Whitney)/Chapter_XIV
- Macdonell, Vedic Grammar: https://archive.org/details/cu31924023050325
- Monier-Williams, Sanskrit-English Dictionary (1899), entries pṛ, mṛḍ, naś, vas: https://www.sanskrit-lexicon.uni-koeln.de/

## Fresh results

| Stem | CERT76 exact | CERT77 exact | Total | Residual |
|---|---:|---:|---:|---:|
| Present | 641 | 704 | 826 | 122 |
| Aorist | 440 | 500 | 605 | 105 |
| Perfect | 118 | 125 | 182 | 57 |
| Total | 1199 | 1329 | 1613 | 284 |

130 new exact matches; zero lost earlier exact rows or row-level outputs. All 1613 rows have nonempty outputs. All three aggregate forced Vedic full-match groups remain failing. In particular parṣi surface evidence is not a final mood adjudication; pyā/pīpaya (16 records), person/number disputes and other annotation discrepancies remain unmodified.

Fresh RC5 419/419, RC6 491/491; supplemental 1320/1320; Vedic focused 5/5; row integrity tests 8/8; enabled Kāśikā 2210/2210; raw forced Kāśikā 2244/2291; CERT76 separate source-scoped obligations 2291/2291 (13/13 gate tests). No independent approvals newly documented for the source-scoped replacement obligations. Full evidence and logs are in the private cumulative archive; reproducible row comparison: python research/rc6/cert77/verify_rows.py ../evidence/cert76-verified.jsonl ../evidence/cert77-verified.jsonl .

Pāṇinian initial execution evidence remains 3983/3983, not independent normative certification. No new Alankar rules (0 across all five families); inherited taxonomy unchanged. Outstanding: remaining Vedic rows, independent source adjudications, bridge gaps, unrestricted prose/workflow evidence, workplace 40 and comparative 1000-point validation. Do not release or merge.
