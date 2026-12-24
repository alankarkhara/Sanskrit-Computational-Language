# CERT46 construction inventory and embedded review

The [paired inventory](../../research/rc6/cert46/constructions.json) seeds
22 construction categories, with separate English and Sanskrit status,
evidence anchors and semantic targets. It is neither exhaustive nor
independently adjudicated. Sanskrit proposals are not certified translations.
No English-subset-of-Sanskrit claim is made.

## Implemented bounded grammar

The standalone source grammar accepts one declarative English sentence:
- Named typed person + says/said/believes/believed/reports/reported + that +
  recursively composed proposition. The content is not independently asserted.
- Named person, who + finite predicate, + matrix predicate; or named document,
  which + named person + finite transitive verb, + matrix predicate.
  A shared head identity is enforced across both binder calls. These are
  nonrestrictive supplements only, not restrictive reference selection.
- If A, then B; Before A, B; After A, B; Because A, B; Although A, B.
  Arguments retain subordinate/matrix order; temporal relation labels state
  direction explicitly. No causation or occurrence verified.
- (A) and (B), (A) or (B). Both inclusive/exclusive alternatives retained.
  Explicit groups disambiguate high/low attachment; ungrouped coordination
  within this profile abstains rather than selecting a precedence.

Leaf interpretations delegate to CERT43. Candidate alternatives are composed
without truncation; only consistent shared relative heads survive. Depth 8,
128 candidates, 4096 source code points; unsupported grammar or evidence
causes whole-profile abstention. No pronoun or ellipsis inference in this
profile. Exact source and token offsets are retained; relative binder inputs
are explicitly marked synthetic. No new Pāṇinian certification.

## API and isolation

    from rc6.runtime import (
        analyze_constructions, compile_constructions,
        verify_constructions, construction_inventory
    )

Use language='english', session, snapshot, and the existing Entity catalog.
SCL-E1 is a standalone review-only transport for a singleton candidate,
not a replacement for SCL-L1/SCL-D1. Verify with the independent source and
same trusted catalog/session/snapshot. A conflicting or missing context
cannot be repaired by an SCL-E1 wire. The unified runtime exposes
construction_review as supplemental evidence only when its legacy context
is empty; it cannot use this as an execution permit or silently promote it
into the prior document schemas. Full cross-profile semantics remain open.

## Next

Restrictive relative and Sanskrit relative-correlative (ya-/ta-), iti
complements, additional finite and nonfinite subordination, unrestricted
attachment and an independently adjudicated corpus. Cross-profile semantic
certification is required before unified wire promotion.

## CERT47: bounded bilingual constructions

The active [24-category inventory](../../research/rc6/cert47/constructions.json)
extends the immutable CERT46 snapshot, with separate evidence per language.
The new API in rc6.runtime is analyze_constructions_v2,
compile_constructions_v2, verify_constructions_v2, construction_inventory_v2,
and compare_constructions. CERT46 APIs remain unchanged. SCL-E2 is a
standalone review wire; unified document analysis supplies construction_review_v2
only as supplemental evidence without promotion into SCL-D1 or SCL-L1.

Sanskrit requires NFC IAST, unsandhied citation forms, a final period or daṇḍa,
and the existing typed catalog. Commas and parentheses are explicit SCL
delimiters, not claims about Classical Sanskrit punctuation. The relative
pronoun table recognizes a singular ya-/ta- pair, keeps each independent
case, checks gender/number agreement, and delegates role licensing to C3.
A temporary synthetic binder is abstracted to a shared variable rather
than pretending a referent is known. Relative/quantificational force stays
unresolved; no wire for a free relative or definite description pending
grounding. No absolute identity between these forms and English relatives.

Examples:
- yaḥ pustakam paṭhati, saḥ patram paṭhati. (bound actor, force unresolved)
- yaḥ pustakam paṭhati, rāmaḥ patram tasmai preṣayati. (subject-to-recipient,
  all three inherited send meanings retained)
- sītā pustakam paṭhati iti rāmaḥ vadati. (report content; bare iti force
  unresolved); explicit double quotes mark direct quotation.
- yadi rāmaḥ pustakam paṭhati, tarhi sītā patram paṭhati. (conditional)
- yadā/tadā, yasmāt/tasmāt, yadyapi/tathāpi similarly compose when, stated
  reason and concession without asserting occurrence.
- Existing C4 paṭhitvā, paṭhitum, ādāya, likhitvā, lekhitum profiles can
  appear inside recursive content. Inherited prior/purpose and same-agent
  evidence is retained; no new derivation.

English adds definite restrictive subject/object descriptions, object
control (asks/wants person to read/review/draft/update/own), explicit
positive-present does-too ellipsis, and a two-statement he/she + it
profile. The last requires caller-supplied reference_bindings mapping
source character-offset strings to entity_id and evidence; no gender
inference or independent proof of that caller evidence. Missing bindings
or inconsistent antecedents produce clarification.

Cross-language comparison re-analyzes independent English and Sanskrit
sources, compares only a declared present-active-indicative typed-role
projection for selected operators, and labels equality as
same_declared_projection, not semantic equivalence. It refuses unsupported
or non-singleton projections. Quotation mode, language-specific
morphology, aspect and discourse implications are not equated.

## Source provenance and limits

- W. D. Whitney, Sanskrit Grammar, Chapter VII §§508–509, relative pronoun
  table: https://en.wikisource.org/wiki/Sanskrit_Grammar/Chapter_VII
- Whitney, Chapter XVI §1102, iti: https://en.wikisource.org/wiki/Sanskrit_Grammar_(Whitney)/Chapter_XVI
- Arsha Vidya Center, Basic Sanskrit Grammar, Topic IX, relative/correlative
  identity and independent case: https://arshavidyacenter.org/wp-content/uploads/Sanskrit/SanskritGrammar1BasicStructure.pdf
- Goldman, Devavāṇīpraveśikā, §6.8–6.9, paired markers:
  https://avg-sanskrit.org/avgclasses/Books%26PDFs/TextBooks/Devavanipravesika-ocr.pdf
- Aṣṭādhyāyī 3.4.21, same-agent prior action, existing C4 evidence:
  https://brijs.github.io/ashtadhyayi-explorer/sutra/3.4.21/

These sources motivate the bounded profiles; the developer-created fixtures
do not amount to independent Sanskrit scholarly adjudication. Connected
sandhi, dual/plural relatives, wider case/lexical frames, unrestricted
attachment, arbitrary discourse and cross-profile equivalence remain open.

## CERT48: compose existing grammar rather than duplicate it

`rc6.runtime.analyze_composed`, `compile_composed` and `verify_composed` lift
the existing C5/C4/C3 clause reports into CERT47's four paired Sanskrit
subordinate constructions, including explicitly parenthesized nesting.
Connected sandhi, coordinated role distribution, genitive relation,
compound identity, participles and prior/purpose nonfinites are delegated
to their original clause validators. Each leaf retains its exact source
span and entire analyzer report; explicit premises use the leaf's
`"start:end"` Unicode code-point span, not a guessed global context.
Unused or misaligned premises block compilation. No selection among
ambiguous sandhi readings is made based on downstream parsing.

SCL-E3 binds source, catalog, session/snapshot, scoped premises, candidate and
evidence digest; verification replays the analysis independently. Unresolved
relative force, missing group distribution, locative absolute evidence
or any blocked child prevent a singleton wire. No truth or authority inferred.
Parentheses and punctuation remain controlled SCL delimiters. Pair marker
sandhi, unrestricted relative morphology, arbitrary lexical frames,
unrestricted paragraph conversion and normative certification remain open.

`compile_document_v2` and `verify_document_v2` are opt-in document routing
interfaces. Existing `compile_document` and all 22 RC5 interfaces retain
their contracts. Existing successful old routes are preserved; E2 or E3 may
be transported when there is no competing whole-source candidate, legacy
hybrid, recognized workflow, uncompiled context or unused host premises.
No workflow authorization or schema equivalence is implied. See
[interaction ledger](../../research/rc6/cert48/interactions.json).

## Current unified integration (CERT94–96)

The original construction profiles remain explicit. The additive unified English gateway integrates whole-source replay review and context-bound CW1/CW2 workflow profiles, while preserving ordinary fallback. See the [developer guide](RC6_DEVELOPER_GUIDE.md) for a complete executable example.
