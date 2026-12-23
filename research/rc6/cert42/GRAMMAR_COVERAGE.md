# SCL grammar coverage audit — CERT42
Creator: Alankar Sukhdev Singh Khara. The Alankar Rules are original SCL
composition/interpretation policies, separate from Pāṇinian identifiers and
integrated third-party grammar operations. These 14 newly registered rules
are bounded, developer-tested, not 14 exhaustive universal linguistic laws.

## English–Sanskrit relationship
A literal subset relation between natural-language grammars is not established:
English relies on constituent order and prepositions for many grammatical
roles that Sanskrit expresses by inflection; Sanskrit word order also has
clause and construction constraints. English auxiliary *do* forms question,
negative and emphatic constructions unlike the Sanskrit morphology licensing
the corresponding semantic intent.
Sources:
- A. M. Ruppel, *The Cambridge Introduction to Sanskrit*, Road Map: Nominals,
  https://www.cambridge.org/highereducation/books/the-cambridge-introduction-to-sanskrit/F582EC3F55C22CFDC95FACAE05C0A5D6/road-map-nominals/66715B3B57CBC89C4D7368D095A79799
- Kulkarni et al., *How free is ‘free’ word order in Sanskrit?*,
  https://sanskrit.uohyd.ac.in/faculty/amba/PUBLICATIONS/papers/sktsynOffprintAKulkarnietal.pdf
- Cambridge English Grammar Today, *Do*, https://dictionary.cambridge.org/grammar/british-grammar/do

Proposed target is a shared typed representation: for each language L, a
validated analyzer maps a source and explicit context to a set of admissible
semantic hypotheses. Language-specific grammar and lexical evidence precede
that mapping. An English grammar coverage claim requires an independent
English construction specification and test suite, not merely Sanskrit
rule-ID coverage. When source evidence cannot distinguish hypotheses, retain
them and ask a question. No universal unique interpretation theorem is claimed.

## Feature family audit
Non-exhaustive audit inventory; no numerical percentage of all natural
grammar is calculated because the denominator is not independently defined.

| Family | Current bounded evidence | Remaining gap |
|---|---|---|
| Pāṇinian identifier inventory | 3,983/3,983 CERT40 native evidence | full normative certification |
| Nominal morphology and case | native bridge and typed kāraka context | exhaustive lexicon, exception and contextual precedence |
| Verbal morphology/TAM | CERT41 native tense/modality composition | all surface and discourse uses, prohibition |
| Phonology/sandhi | native typed and morphological operations | remaining translation, Vedic and matcher discrepancies |
| Compounding/derivation | native bounded licenses | semantic senses and full exception scopes |
| Agreement and gender/number | G3/G4 bounded profiles | unrestricted group and ellipsis |
| Action and non-action predicates | G3/G4 and English C3 | open lexicon and stative/event distinctions |
| English articles/definiteness | bounded definite object patterns | indefinite, zero article, uniqueness, genericity |
| English auxiliary support | CERT42 does-not and does question | do/did, contractions, modal and perfect/progressive interactions |
| Passive and voice | bounded native morphology | unrestricted English and Sanskrit event role mapping |
| Coordination/disjunction | CERT42 bounded all binary associations, inclusive/exclusive | coordination beyond exact lexical connectors |
| Subordination/conditional | CERT42 if, only if, unless and because | relative/complement clauses, counterfactual, indirect speech |
| Temporal order | before/after/Then | calendar anchoring, aspect, discourse temporal relations |
| Quantifier and negation scope | explicit C1 symbolic quantifier frames, CERT42 disjunction | unrestricted scope and variable binding |
| Reference | CERT42 explicit object it, native G4 scoped reference | general pronouns, ellipsis, deixis and group identity |
| Lexical ambiguity | G4 preserves unresolved hypotheses | open vocabulary, world knowledge and idioms |
| Sentence parsing | bounded connectors and exact spans | quotations, abbreviations, questions beyond bounded adapter, syntax |
| Paragraph/discourse | CERT42 adjacent relation markers | non-adjacent dependencies, topic, rhetorical structure |
| Contradiction | CERT42 exact potential opposite assertions | general logic, time/context, inconsistent evidence |
| Clarification | CERT42 scoped questions and authenticated selection | interactive evidence acquisition and replay across broad language |
| Workflow | previous bounded analyzer retained | general plan compilation, authorization, execution |
| Empirical validation | developer diagnostics | matched 40 prompts and 1,000 independent comparative observations |

Current Paninian evidence remains 100%; prior forced Kāśikā 62 failures and
Vedic 679 mismatches / 111 matcher gaps are not closed by this batch.
