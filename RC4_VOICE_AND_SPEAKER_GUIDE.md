# RC4 voice, inflection and scoped speakers (review only)

## Sanskrit

    python -m grammar.voice_person_rc4 'rāmaḥ pustakaṃ paṭhati' --against 'pustakaṃ rāmeṇa paṭhyate'
    python -m grammar.voice_person_rc4 'pustakaṃ paṭhyate'
    python -m grammar.voice_person_rc4 'ahaṃ pustakaṃ paṭhāmi' --quoted --speaker Sita

The new entry point is a bounded present-indicative model for the lexical frames paṭh (read), likh (write) and pac (cook), with supplied active and passive stems. The active uses nominative actor agreement and accusative object. The passive uses nominative patient agreement and allows an overt instrumental agent in the supported lexical frame. A passive may omit its agent; the system does not impute one. The cited voice and case constraints are [3.4.69](https://www.sanskritlibrary.org/grammatical/data/A.3.4.69.html), [2.3.1](https://www.sanskritlibrary.org/grammatical/data/A.2.3.1.html), [2.3.2](https://www.sanskritlibrary.org/grammatical/data/A.2.3.2.html) and [2.3.18](https://www.sanskritlibrary.org/grammatical/data/A.2.3.18.html). The 2.3.18 instrumental is not inherently an agent; the closed role frame licenses only listed human-denoting lemmas in this position. Lexical input is not a claim to derive every passive stem or to implement all uses of these sūtras.

Active first-person forms cover singular, dual and plural (for example paṭhāmi, paṭhāvaḥ, paṭhāmaḥ). [1.4.107](https://www.sanskritlibrary.org/grammatical/data/A.1.4.107.html) supplies the person-selection witness. Present endings operate on known stems, not on unknown strings guessed to be roots. The passive model supports third-person patient agreement in all three numbers. No general middle, impersonal bhāva, other passive tenses, or sandhi splitting is supplied here. Token spans preserve the source exactly, including a final anusvāra variant where the nominal model indexes m. The older controlled clause grammar remains unchanged.

## SCL rules beyond what inflection tells us

- `first_person_reference`: bind a linguistic candidate only when that specific speech scope has one nonconflicting speaker. Person and number alone are not an identity. For dual/plural, the speaker is a candidate member and companions remain unknown. For a missing scope, do not fill the gap from the nearest name.
- `same_voice_role_tuple`: compare a transitive active and passive only when both have an explicit compatible actor signature, same root and same patient signature. This matches linguistic role tuples, not an event verified to have occurred, a real-world identity, or authority. No match is inferred for an unexpressed passive actor or a deictic actor.

    python -m core080.clause_interpretation_rc4 rc4_examples/english_speaker_scope.txt

The English report now records clause-initial I/we in supported frames. An attributable complete direct quote can link it to an adjacent literal speaker tag; narrative I remains separate. Nested, unclosed, missing, pronoun-only, and conflicting tags abstain. This extension does not identify all pronouns or translate English to Sanskrit. All outputs remain review-only.

## Bounded passive read in a controlled workflow

The standalone comparative reviewer stays review-only. An explicit `vākyam`
workflow template can now use the listed singular present passive
`paṭhyate` for reading. The nominative patient stays the object. An overt
singular instrumental agent requires an independent participant mapping;
an optional locative requires a trusted location. Additional instrument
phrases, other passive predicates and plural passive readings are not
admitted to this workflow bridge. An assertion outside a template still
does not create an action.

`rāmaḥ pustakam paṭhati` and `rāmeṇa pustakaṃ paṭhyate` can yield the same
typed workflow roles, regardless of word order in the supported frame.
They retain different source evidence and require separately signed plans.
The bridge preserves the written token while accepting final `m` and
`ṃ` in the supported nominal form; this is not a general sandhi pass.

In the admitted singular third-person workflow forms of reading, giving,
sending and bringing, the bridge asks about a supported omitted actor or
recipient rather than selecting from grants, scope defaults, or even a
singleton registry. It binds the exact human answer and labels that role
as clarified, not as supplied by the grammar. Plural, second-person, and
unadmitted voices or moods still cannot enter through this extension.
An explicit time, compatible catalog operation, valid approvals, custody
and grants remain separate requirements. The engine performs only local
synthetic effects.

    python -B paragraph_rc4_cli.py rc4_examples/sanskrit_passive_workflow.scl rc4_examples/snapshot_sanskrit.json
    python -B paragraph_rc4_cli.py rc4_examples/sanskrit_passive_workflow.scl rc4_examples/snapshot_sanskrit.json --answers rc4_examples/answers_passive_actor.json

The first command must ask for the reader; the second returns a plan for
review. It does not execute the read.
