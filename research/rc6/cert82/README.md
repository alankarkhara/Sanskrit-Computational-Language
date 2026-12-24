# CERT82 — productive Vedic ending paradigms and bounded historical alternatives

Research owner: Alankar Sukhdev Singh Khara. Parent CERT81. Local only.

## Implementation
`rc6/vedic_inflection82.py` is a dependency-free, research-only productive
personal-ending transducer. Its explicit input is an already selected SLP1
tense stem, stem class, person, number, voice, inflection profile and terminal-s
orthographic policy. It implements 18 subjunctive cells, athematic versus
thematic and long-a stem-vowel combination, active/middle separation, explicit
primary/secondary/strengthened alternatives, bounded dual and augmentless root
profiles, opt-in metrical and -si imperative hypotheses, a bounded pure optative
middle and thematic indicative/imperative alternatives. Three separate simple
nonfinite suffix constructions return no finite cell. No automatic accent,
root-to-stem derivation, unrestricted sandhi, or lexical acceptance is claimed.

The scope of the audit is the 94 residual rows from CERT81. It uses two
diagnostic lanes: (1) independently described preformed stems and competing
finite/nonfinite analyses, which include *hypotheses* requiring adjudication;
(2) productive inverse segmentation of the retained native output according to
the regular ending table, followed by typed alternate-cell inflection. Native
segments and forms are hypotheses, not independent evidence of the historical
lexeme. Original source tuple, original cell, explicit candidate inputs,
complete generated output and matched lane are retained. Targets are read
only after generation. The route selection is deliberately designed on the
known residual cases, so this is an in-sample diagnostic, not a blind experiment.
A match is not necessarily a correct morphological analysis. No raw row,
existing candidate or strict expectation is changed; no automatic approval.

Examples:
- All 18 regular person/number/voice cells generate from a supplied new stem.
- Thematic mode-a coalescence is applied before orthographic alternatives.
- Source-based root-aorist dual alternatives of dhā and optative/augmentless
  alternatives of sā remain distinct grammatical profiles.
- Kümmel identifies dṛkṣase and bhujam as infinitival alternatives, and Whitney
  identifies sakṣat as a participle. They are recorded without a finite cell.
  The prefixed saṃbhujam route is a preformed-prefix hypothesis.
- Alternate person/number analyses and voice derived from native candidate
  segments are not reannotations; speculative final length/primary masi
  routes are opt-in. Neither competing voice nor cell is silently chosen.

## Frozen results
- Strict raw: 1430/1613, unchanged. All 1613 original row dictionaries and
  all 81 CERT80 alternate dictionaries re-executed and reproduced exactly.
- Prior CERT81 combined diagnostic: 1519/1613.
- 94 residuals assessed, 73 received scoped candidate paths, 280 total paths.
  55 additional source-associated preformed-stem/nonfinite matches
  (52 finite, 3 nonfinite); 18 additional native-segmentation-only matches.
  These include unadjudicated hypotheses. All 21 remaining rows are listed.
- Combined exploratory diagnostic: 1592/1613 (98.70%). This is not strict
  coverage, not proof of normative certification, and not release approval.
- New tests: 39/39 including separate 18-cell subtests, exceptions, interaction,
  precedence, provenance/authority tampering, target independence, exact
  source scope and deterministic replay. Developer-designed diagnostics only.
- Fresh retained native executables: focused Vedic 10/10, supplemental
  1320/1320, enabled Kāśikā 2210/2210, forced Kāśikā 2244/2291; three Vedic
  aggregate assertions still fail.
- Inherited, not freshly run: RC5 419/419; RC6 491/491; source-scoped Kāśikā
  2291/2291; 3983 rule identifiers with initial Pāṇinian execution evidence.
- No new Alankar Rules, no register changes. No native source edits; the
  original runtime facade is untouched because native recompilation and full
  regression dependencies are unavailable. The Python research implementation
  is importable and executable but not yet a certified production runtime route.
  No GitHub actions.

## Sources
- Whitney, Sanskrit Grammar, chapters VIII–XI, particularly §§543–550,
  558–563, 624, 676, 683, 830, 836–837, 893, 897, 906.
  https://en.wikisource.org/wiki/Sanskrit_Grammar_(Whitney)/Chapter_VIII
  https://en.wikisource.org/wiki/Sanskrit_Grammar_(Whitney)/Chapter_IX
  https://en.wikisource.org/wiki/Sanskrit_Grammar_(Whitney)/Chapter_XI
- Whitney, Roots, Verb-Forms and Primary Derivatives, s.v. ṛdh, dabh, mī:
  https://www.wilbourhall.org/pdfs/rootsverbformspr00whitrich.pdf
- Macdonell, Vedic Grammar and Vedic Grammar for Students, reduplicated
  aorist and imperfect/imperative discussions:
  https://www.wilbourhall.org/pdfs/macdonell/vedicgrammarfor00macduoft.pdf
- Kümmel, Vedische Verbliste, relevant lexical entries:
  https://www.gw.uni-jena.de/phifakmedia/5330/kuemmel-vved.pdf
- Monier-Williams, Sanskrit-English Dictionary, digitized PU:
  https://sanskrit.uohyd.ac.in/SKT/MW/96.html
  https://sanskrit.uohyd.ac.in/SKT/MW/217.html
- Apte/Monier-Williams, dictionary entry yu: https://ayi.info/philosophie/woerterbuch/wort/yu
- UZH Atharvaveda edition 1.55.4 and 19.2.4, parallel or morphology discussion:
  https://www.atharvaveda-online.uzh.ch/edition/01/055/04?word=2_05
  https://www.atharvaveda-online.uzh.ch/edition/19/002/04?word=2_05
- Sāyaṇa on RV 3.42.2 and 8.21.16:
  https://indike.org/pramana/in.veda.samhita.rg%21sayana.3.42
  https://indike.org/pramana/in.veda.samhita.rg%21sayana.8.21.16
- Vedic form attestations: Padapāṭha RV 1.165.12, 4.43.1, 8.48.9, 10.2.4;
  dhī lexical annotation RV 3.13.4 and dictionary svar; Vedic-English
  Dictionary s.v. śvi. These are source observations, not independent
  validation of our stem segmentation or adjudication of Hellwig's labels.
  https://indike.org/pramana/in.veda.samhita.rg%21padapatha.1.165.12
  https://indike.org/pramana/in.veda.samhita.rg%21padapatha.4.43
  https://indike.org/pramana/in.veda.samhita.rg%21padapatha.8.48.9
  https://indike.org/pramana/in.veda.samhita.rg%21padapatha.10.2
  https://dhee.apratiratha.in/scriptures/rigveda/excerpts/3.13.4
  https://dhee.apratiratha.in/scriptures/rigveda/excerpts/9.63.21
  https://sri-aurobindo.co.in/workings/matherials/rigveda/dictionary/0504/251807.htm

## Replay from archive root
```bash
python SCL-CERT82/research/rc6/cert82/audit.py \
  evidence/cert82-native-raw.jsonl evidence/cert82-native-alt.jsonl \
  evidence/cert81-proxy.jsonl /tmp/cert82-audit.jsonl

CERT82_RAW=evidence/cert82-native-raw.jsonl \
CERT82_ALT=evidence/cert82-native-alt.jsonl \
CERT82_PROXY=evidence/cert81-proxy.jsonl \
python SCL-CERT82/research/rc6/cert82/test_inflection.py -v
```
The next work is the 21 unresolved diagnostics, then root-to-stem native
implementation and independent adjudication of all strict residuals. Do not
declare 100% by changing the denominator, relaxing acceptance, or conflating
source annotation hypotheses with execution evidence.
