# RC4 declarable Sanskrit morphology, tense, and mood

This revision extends the local RC4 research candidate. It does not replace the frozen RC3 baseline and has not been published.

## What is reusable

- Nominal lemmas may be declared in three supported paradigms: masculine a-stems, neuter a-stems and feminine ā-stems. The analyzer builds case/number slots rather than requiring every surface word to be listed. It retains multiple analyses when cases share a surface form. The new local implementation changes only eligible suffix nasals (for example rāma → rāmāṇām), not stem-internal consonants. This is a finite suffix model, not full sup derivation.
- In the thematic active second- and third-person fragment, a declared present stem produces singular, dual and plural present, imperative and optative forms. A declared imperfect stem (with augment/fusion already supplied) adds the imperfect; a declared sya/ṣya stem adds the simple future. A newly declared predicate names one of the supported local role frames. Root identification, formation of arbitrary stems, endings outside these persons and voices, and unrestricted sandhi are not inferred.
- A trusted registry may bind a declared lemma to a registered actor or object. A new predicate can enter the simulator only with an explicit compatible effect profile, a declared catalog operation, the right custody and grants, and approval. The clause-to-workflow bridge still requires singular referents. Plurals are analyzed or handled separately as explicit structured workflow groups.
- An isolated neuter-singular gerundive fixture illustrates an obligation construction. It is a supplied form and licensed frame, not a productive gerundive analyzer.

## Five finite paradigms, one separate obligation fixture

| Controlled example | Analysis | Action behavior |
|---|---|---|
| rāmaḥ pustakam paṭhati | Present indicative (laṭ) | May be used inside explicit vākyam action-template syntax; not executable as plain text. |
| rāmaḥ pustakam apaṭhat | Past imperfect (laṅ) | Read-only assertion; not a verified fact or an operation. |
| rāmaḥ pustakam paṭhiṣyati | Simple future (lṛṭ) | Read-only prediction; no schedule is created. |
| rāmaḥ pustakam paṭhatu | Imperative (loṭ) | Can enter explicit ājñā syntax as an independently timed action proposal, never as a grant. |
| rāmaḥ pustakam paṭhet | Optative (vidhiliṅ) | Potential/recommendation reading; not automatic obligation or directive. |
| rāmeṇa pustakam paṭhitavyam | Bounded gerundive obligation | Read-only obligation; no execution or permission. |

Where an imperfect and an imperative are surface-identical in the finite model, both readings are returned. The action bridge refuses to use the syntax of the surrounding action template as a shortcut to choose an imperative. Historical sources support the descriptive forms, not the simulator policy: [Whitney, chapter V](https://en.wikisource.org/wiki/Sanskrit_Grammar_(Whitney)/Chapter_V), [chapter IX](https://en.wikisource.org/wiki/Sanskrit_Grammar_(Whitney)/Chapter_IX), [chapter XII](https://en.wikisource.org/wiki/Sanskrit_Grammar_(Whitney)/Chapter_XII), and [Aṣṭādhyāyī 3.1.96 (Katre excerpt)](https://sanskritdictionary.com/panini/3-1-96).

## Second person (madhyama-puruṣa)

Second-person forms use the same declared stems and support singular, dual and plural. Here are the outputs for √gam (“go”); each column is a distinct number.

| Lakāra | Singular | Dual | Plural |
|---|---|---|---|
| laṭ (present) | gacchasi | gacchathaḥ | gacchatha |
| laṅ (imperfect) | agacchaḥ | agacchatam | agacchata |
| lṛṭ (simple future) | gamiṣyasi | gamiṣyathaḥ | **gamiṣyatha (गमिष्यथ)** |
| loṭ (imperative) | gaccha | gacchatam | gacchata |
| vidhiliṅ (optative) | gaccheḥ | gacchetam | gaccheta |

The interface consumes citation-style IAST, not Devanagari or unrestricted sandhi. It checks person and number for the overt nominatives *tvam*, *yuvām* and *yūyam* ([Whitney §491a](https://en.wikisource.org/wiki/Sanskrit_Grammar_(Whitney)/Chapter_VII)); other case uses of these pronouns are not implemented here. With no overt subject, it can report an implicit addressee where the verb frame has all other required arguments. The report leaves the person's identity unresolved. For instance, bare *gamiṣyatha* is a future statement, not a schedule. Both readings of *ānayatam* (imperfect and imperative) are retained. Second-person clauses are review-only in the simulator: even an explicit “you” does not establish who is being addressed or what they may do. The inherited present-only role analyzer is unchanged.

## Run and review

    python -m pip install -r requirements-rc4.txt
    python -m grammar.clause_tam_rc4 'yūyam gamiṣyatha'
    python -m grammar.clause_tam_rc4 'rāmaḥ pustakam paṭhiṣyati'
    python -m grammar.clause_tam_rc4 'śiṣyaḥ patram drakṣyati' --morphology rc4_examples/sanskrit_declared_morphology.json
    python paragraph_rc4_cli.py rc4_examples/sanskrit_directive.scl rc4_examples/snapshot_sanskrit.json
    python verify_rc4.py

The three clause-analysis examples only report readings. The paragraph CLI example returns a reviewable plan, not a completed action. The ZIP's signed replay fixture uses public synthetic keys and no external effects. Do not reuse those keys in real systems.

For all-person thematic generation and the separate reference and gap audit, see the [verbal inflection matrix](RC4_INFLECTION_MATRIX.md). The standalone matrix does not widen this clause analyzer or the workflow action boundary.
