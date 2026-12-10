# Language and rules

## Provenance and coverage

The Sanskrit Computational Language integrates Pāṇinian-inspired grammatical mechanisms, original SCL computational rules, and associated review, clarification, execution-authority and verification architecture. It is not simply a transcription or serialization format.

The detailed preserved specification is `rc5/E437_SPEC_SOURCES.md` (43 historical protocol/catalogue sources). `rc5/E437_RULE_INDEX.json` records original source hashes, reference registry entries and recognizer classifications. The classical registry includes 4 entries: 2 bounded executable, 1 dependency-only and 1 contextual-only. The separately catalogued structured-premise recognizers number 36. These categories must not be added to produce a count of fully implemented classical sūtras. The complete package also retains the other historical role, morphology, verbal, nonfinite, sandhi, compound and rule-coverage modules in `grammar/` and their documentation. The registry is an inventory of its particular scope, not an exhaustive inventory of every classical reference in the repository.

### Grammatical mechanisms and SCL extensions

| Mechanism | Contribution | Limits |
|---|---|---|
| Māheśvara/pratyāhāra and sandhi profiles | Bounded phonological transformations and segmentation | Historical profiles retained; no assumption that English bridge invokes every sandhi rule |
| Kāraka role definitions | Actor/object/recipient and other licensed participant relations | Source role references include 1.4.54, 1.4.49, 1.4.32. English surface rules are SCL-local role frames, not Pāṇini's grammar of English |
| Vibhakti, gender, number, tiṅ | Productive nominal suffixes, verbal agreement, licensed role frames | Explicit declared lexical classes and prepared stems; grammatical gender is not a person's real-world gender |
| Nominal modifiers and nonfinite forms | Bounded adjective attachment, purpose and prior action | Unsupported constructions hold; textual relation is not completion evidence |
| SCL discourse rules | Version-bound antecedents, pronouns, implicit actors, group identity | Closed typed domains; do not assume most recent antecedent |
| SCL sentence/paragraph rules | Condition/deadline scope, temporal precision, scheduled order vs success, status-query distinction | Explicit source or documented bounded interpretation; preserve alternatives |
| SCL semantic constraint/review rules | Unknown vs false, permission, finite quantification, identity and version | Trusted evidence required |
| SCL clarification and verification | Exact candidate partitions, minimax questions, source amendments, replay certificates | At most 16 candidates for exact question optimization; no false uniqueness |
| SCL execution and authority | Exact arithmetic, dependencies, control flow, single-use permits, local simulation and delegation | Research runtime; review is not authority |

## New integration mechanism catalogue (E4.44)

These are local SCL mechanism identifiers, not additional Pāṇinian sūtras.

- INT-EN-01: bounded English paragraph-to-native lowering with complete candidate retention.
- INT-GRAM-01: productive nominal generation and native event reconstruction; explicit identity constraints; retain distinct derivations for equivalent projected English semantics.
- INT-DISC-01: exact version-bound actor/object inheritance across connected events.
- INT-TEMPLATE-01: bounded declarative English-to-native discourse adapter; no partial parsing or invented subject.
- INT-FORCE-01: separate mandatory directive, directive, statement and status query; ambiguous obligation scope holds.
- INT-TIME-01: preserve scheduled time, date-only precision and exclusive cutoffs; distinguish scope and ordered-success dependencies.
- INT-EVID-01: bind receipts to full English source, paragraph, event graph, force and schedule; require independently trusted evidence.
- INT-CALENDAR-01: require pinned tzdata 2026.6 for calendar-date review, rather than host zone data.
- INT-CLARIFY-01: finite minimax questions over complete semantic candidates, exact signed answers.
- INT-SOURCE-01: signed source-level amendments for explicit missing information; restart candidate choices after amendments.
- INT-HANDOFF-01: source-replay envelope with independent receiver context and trusted confirmation anchors.

## Examples

English directives:

```
Have Rama share book with Sita at 2027-01-02T10:00:00Z. Then have Sita read it at 2027-01-02T11:00:00Z after the share succeeds.
```

With the declared lexical registry this lowers to native clauses such as:

```
step1: rāmaḥ pustakam sītāyai vibhajati.
step2: sītā pustakam paṭhati.
```

The exact actor/object/recipient roles, scope and verified-completion guard are retained in metadata and the original paragraph. `vibhajati` and `hastāntarayati` are technical registered computational forms for share and transfer in this adapter; no claim of complete classical lexical attestation is made.

Declarative English: `Rama gives book to Sita. She reads it.` lowers to native pronoun inheritance, `sā tat paṭhati`. `Rama gives book to Sita. Then goes.` retains both compatible actors. `Rama reads the new book.` uses the native modifier frame. `Sita goes to read it.` requires a compatible preceding antecedent. `Have Rama read book by 2027-01-02.` retains a calendar date and requests the time zone if missing. `Did Rama read book at 2027-01-02T10:00:00Z?` is a status query, not an instruction to read.

The native API directly exposes broader supported controlled SCL profiles, including dual/plural groups, quantifiers and conditions. The English bridge does not claim to derive every such native construction from arbitrary English prose. An unsupported instruction must be revised or independently translated and confirmed before review; no model-generated translation is automatically accepted as intended meaning.
