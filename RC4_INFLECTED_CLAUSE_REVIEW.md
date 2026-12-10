# Inflection-to-clause review in RC4

The [verbal inflection matrix](RC4_INFLECTION_MATRIX.md) previously reported
forms without binding them to a sentence. The new reviewer connects those
forms to an explicit, local case frame and reports who or what fills each
grammatical role. It does not create a workflow, resolve real people or
objects, authorize an operation, or add to the executable paragraph grammar.

Run from the source root:

    python -B -m grammar.inflection_clause_bridge_rc4 rc4_examples/inflection_matrix.json 'rāmābhyām pustake paṭhyete'
    python -B -m grammar.inflection_clause_bridge_rc4 rc4_examples/inflection_matrix.json 'rāmau bālau ninyatuḥ'
    python -B -m grammar.inflection_clause_bridge_rc4 rc4_examples/inflection_matrix.json 'pustakaṃ paṭhyate'

The first example reads as two books being read by two Rams. In the admitted
passive reading, the verb agrees with the patient (the books), not the
instrumental agent. The second example preserves both possible actor/object
assignments rather than guessing from order. The third keeps the unnamed
reader unresolved and asks who acts. The report gives exact source spans,
the matrix provenance and a digest that can be checked by reanalysis.

## Supported frames and ambiguity

| Root | Local profile |
|---|---|
| paṭh | Active and passive reading. Bounded reading participants, book and letter types, and an optional location. Active reading can also report a supported instrument; this is not a passive instrument pattern. |
| dā | Active giving, with object and dative recipient. Missing recipients remain questions. |
| nī | Selected active and middle leading, with actor and object. This does not reuse the earlier prefixed bringing action. |
| bhū | Selected active and middle subject-only forms. Complements and broader predicate constructions are outside this profile. |

The reading frame deliberately limits eligible actor and patient lemmas.
When a nominal ending is compatible with multiple cases, known lemma roles
can rule out readings only inside this declared profile, not for Sanskrit
generally. The lead example intentionally has no such restriction and
retains both valid assignments. The reviewer does not choose among
syncretic forms with matching agreement, and it records excluded
finite readings with reasons. It will not skip an unknown argument or
choose between separate finite verb spans, and returns no partial result if
the analysis budget is exceeded. Personal pronouns bind grammatical
person and number only, never an authenticated speaker or addressee.

Tests cover 36 word orders across active and passive singular, dual and
plural read clauses, mismatched agreement, a genuine ambiguous case,
competing moods, documented matrix provenance, and the review boundary.
Nominal morphology, unrestricted discourse and the supported workflow
execution profile are unchanged.
