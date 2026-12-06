# Sanskrit verbal inflection matrix

This entry point inventories the ten traditional lakāra families, splitting
liṅ into optative and benedictive columns. It is an inflection evidence tool,
not a general Sanskrit parser or a new workflow permission.

    python -B -m grammar.verb_inflection_matrix_rc4 rc4_examples/inflection_matrix.json
    python -B -m grammar.verb_inflection_matrix_rc4 rc4_examples/inflection_matrix.json --surface bhavāni

- **Generated over declared stems:** all three persons and three numbers for
  thematic active and middle present, imperfect, imperative, optative, simple
  future and conditional. Supply the appropriate stem for each voice; missing
  stems yield missing cells. The imperfect and conditional stems must already
  include their augment and any fusion. The present stem is reused by the
  imperative and optative. First person is now available in this matrix; this
  does not replace the older clause analyzers.
- **Passive:** generate present, imperfect, imperative and optative endings on a
  declared passive a-stem. No root-to-passive stem derivation and no automatic
  passive future, perfect or aorist. The workflow still admits only the earlier
  supported singular present passive read; the broader matrix is review-only.
- **Periphrastic future:** generate the nine regular active cells from the
  declared masculine agent-noun nominatives. The matrix recognizer does not
  infer agent nouns or handle free word order around auxiliary phrases.
- **Reference tables:** selected active and middle perfect of nī, active
  root-aorist and benedictive of bhū, and three Vedic subjunctive illustration
  cells of bhū. These are source-table entries, not general rule derivations
  or a corpus-based attestation of every form.
- **Explicit cells:** a lexical registry can supply a specific form with its
  system, voice, person, number and reference. The analyzer labels it
  user-supplied and unverified, never generated or independently attested.
  A cell may contain up to three IAST words for a fixed periphrastic form.
- **Ambiguity:** all listed readings are retained. For example, bhavāni can be
  imperative or Vedic subjunctive in this inventory. The form alone does not
  select a tense or a workflow intent.

The bundled four-root fixture has **219 populated cells and 221 readings**.
A blank matrix slot means the candidate has no evidence for it under that
lexical entry; it does not assert the language licenses or lacks that cell.
This is not full Sanskrit inflection. It does not cover all roots and
non-thematic stem classes, general perfect and aorist formation, Vedic accent,
or general participle/gerund/infinitive derivation and declension.

Reference: Whitney [IX §§733–742](https://en.wikisource.org/wiki/Sanskrit_Grammar_(Whitney)/Chapter_IX),
[X §800c](https://en.wikisource.org/wiki/Sanskrit_Grammar_(Whitney)/Chapter_X),
[XI §§829, 921–925](https://en.wikisource.org/wiki/Sanskrit_Grammar_(Whitney)/Chapter_XI),
[XII §§932–947](https://en.wikisource.org/wiki/Sanskrit_Grammar_(Whitney)/Chapter_XII).
The matrices render unaccented IAST and the established RC4 citation spelling
of final visarga. A declared stem is lexical input, not a certified derivation.

To use a finite reading in a bounded review-only clause, see [Inflection-to-clause review](RC4_INFLECTED_CLAUSE_REVIEW.md).

### Nominal rule boundary

The finite nominal generator selects a reusable surface ending for declared
`a_m`, `a_n` or `ā_f` lexemes. Aṣṭādhyāyī 4.1.2 is the classical
`sup` context, not an implemented full `sup` derivation. The bounded
suffix-only change `n → ṇ` uses 8.4.1 and 8.4.2 with an explicit trigger
and transparent path inside one token; it never rewrites the lexical stem.
An opaque anusvāra path is not treated as a silently inferred `num`: the
8.4.37 citation is an explanatory refusal witness here, not a general rule
engine. The generator and inverse analyzer retain identical surface forms
with different case/number values. See [implementation](grammar/nominal_productive_rc4.py)
and [catalog](docs/RC4_RULE_AND_VOCABULARY_CATALOG.md).
