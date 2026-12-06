# RC4 clause interpretation and bounded Pāṇinian expansion

This is **review-only** linguistic analysis, separate from workflow translation. It is designed to return useful structural hypotheses for ordinary English prose even when the workflow grammar appropriately refuses the whole passage. It does not supply an executable plan.

## English: structure before translation

The entry point segments text with evidence spans and preserves quoted speech separately from the surrounding text. An open quote at the excerpt boundary is explicitly marked as incomplete; it does not turn into a present command. The analyzer can flag a question used as an example without classifying the whole paragraph as interrogative. It returns, when recognized:

- assertion candidates, questions, indirect-request alternatives, directive cues, and modal readings such as capability versus permission;
- conditions and exceptions linked to one or more possible governed spans, including candidate scope across interrupted quotations;
- a mentioned duration and event anchor, without making up a timestamp, rule for business days, or evidence that the event occurred;
- bounded next/following day-part references with optional early/late and candidate anchors from a preceding local event condition or an adjacent dated assertion;
- stated overlapping grant precedence and a conditional view-vs-edit contrast, with separate source spans and no permission verification;
- literal actor, predicate, and complement cues in bounded frames; unresolved pronouns and expressions such as “all” are evidence to review, not resolved identities or scopes.

The rule inventory is finite. It does not understand arbitrary metaphors, general semantic antecedents, actual access inheritance, or all time descriptions. Output includes exact source spans, a recomputable digest and an empty executable candidate list. No result is automatically routed to the workflow interpreter.

    python -m core080.clause_interpretation_rc4 rc4_examples/english_clause_review.txt

Day-part evidence lives in `relative_times` (within the current review schema), not in `deadlines`. A time reference can retain a narrative anchor without a date, time zone, hour, or defined window. Such references never yield a timestamp in this reader. When the anchor cannot be found, the output asks for it. A bounded grant example can represent the direct grant falling to view while a conditional group or link grant still allows edit. This is a model of the text’s claim, not proof that a real resource is editable or a recommendation to change anything. The recognized frames are not a general product policy engine or a Sanskrit derivation.

    python -m core080.clause_interpretation_rc4 rc4_examples/english_clause_time_grants.txt

## Scope, attribution and modal force

The clause reader protects balanced parenthetical punctuation and spaced initials when identifying sentence boundaries. A bounded serial antecedent with an explicit final `or` or `and` preserves its arms and the possible consequent. The reader can ask where the condition ends in selected unclear constructions. It does not parse arbitrary coordination, ellipsis, or discourse dependencies.

Direct speech can be linked to an adjacent speech tag or a supported vocative. Conflicting addressee evidence remains unresolved. Bounded hope, belief, supposition and report frames mark who holds or reports a proposition; the proposition is not verified. General attribution, pronoun resolution and stance remain open.

The phrase `shall have power to` is represented as text conferring power, not as an obligation to perform the complement; `shall not have power to` is text denying power. Neither establishes real permission or legal applicability. Quoted or ordinary prose remains review-only.

    python -m core080.clause_interpretation_rc4 rc4_examples/english_clause_scope_attribution.txt

The reader also records bounded litotes, bibliographic cross-references, explicit uncertainty followed by a supposition, and adjacency of a question to a possible self-answer by the narrator. A candidate self-answer does not settle the force of an entire question sequence. These are interpretation cues, not action or fact verification.

See the [code and schema map](docs/RC4_CODE_MAP.md) for the remaining English evidence sections. The schema at this checkpoint is `scl.clause-interpretation.rc4/20`.

## Sanskrit: three explicit sutra checks

- [Pāṇini 3.4.21](https://www.sanskritlibrary.org/grammatical/data/A.3.4.21.html): the bounded ktvā reader checks the shared kartā and prior-action relation for the two listed surface forms. The carryover of ktvā from [3.4.18](https://www.sanskritlibrary.org/grammatical/data/A.3.4.18.html) is recorded as inherited context, not a third independent suffix generator. See RC4_PANINIAN_PRIOR_GUIDE.md.
- [Pāṇini 1.4.105](https://www.sanskritlibrary.org/grammatical/data/A.1.4.105.html): the controlled active-frame checker validates madhyama person for an overt, or licensed unexpressed, second-person addressee. It does not identify the real person addressed.
- [Pāṇini 1.4.108](https://www.sanskritlibrary.org/grammatical/data/A.1.4.108.html): the checker validates prathama for a supported overt non-first/non-second nominative. First person is handled in the [separate voice and speaker reviewer](RC4_VOICE_AND_SPEAKER_GUIDE.md). The specialized 1.4.106 construction remains out of scope; this is not a complete tiṅ derivation.

    python -m grammar.prior_clause_rc4 'pustakam paṭhitvā ; rāmaḥ gacchati'
    python -m grammar.person_rule_rc4 'yūyam gamiṣyatha'
    python -m grammar.person_rule_rc4 'rāmaḥ pustakam paṭhati'

The English evidence rules are new SCL rules and local recognizers; they are not claimed as historical Sanskrit sūtras. Sutra numbers above identify the bounded Sanskrit constraints actually checked, not every historical rule consulted.

### Extended speech-tag attachment

The [English speech matcher](core080/english_speech_rc4.py) looks for bounded preposed subjects and postposed direct or inverted tags. Relative clauses, supported reporting complements, and short manner adverbs may intervene. The recorded speaker still refers to a grammatical candidate, not verified identity. The analyzer distinguishes pronoun and role descriptions from names. If it cannot identify the referent, it emits a clarification question instead of substituting an addressee or the nearest preceding name.

### Speaker reference candidates (schema 15)

`speaker_reference_review` records three bounded English constructions: a continuing
named topic with a contrasting participant in a posture phrase; a local,
explicit descriptive apposition; and a strictly adjacent named salutation and
reciprocal form of address tagged with a matching description. A recipient is
not automatically a later speaker. Where these constructions yield a candidate,
the report gives its source span, its syntactic subject, the quotation and the
witness spans. They are defeasible readings, not verified identities. The
original subject and clarification prompts remain in the local clause report.
The new readings cannot certify pronoun identity, establish first-person
binding, or reach the executable workflow. General pronoun and narrative
reference resolution are not implemented.

### Quote boundaries and preceding context (schema 16)

The scanner recognizes typography-separated clitics after a bounded set of
lexical hosts, including across one soft line break, without altering the source or offsets. Balanced nested literal
quotes still prevent direct-scope binding. Supported participial supplements
after speech tags preserve the tag's grammatical subject, including unresolved
descriptions. Contextual candidates additionally cover an explicit narrator's
self-identification within 1,600 preceding characters and a bounded contrast
between adjacent narrative subjects. Chapter or scene breaks, conflicting
narrator identities, and quoted self-identifications do not ground narration.

An embedded fragment can retain a textual reporting label in a narrow complement
construction. This is marked `reported_source`, not direct-speech attribution.
The supplied source may include preceding paragraphs (the 4,096-character
review limit remains). The parser does not search outside that input or invent
the name of an anonymous narrator. No ambiguity can grant execution authority.

### Scene turns and first/second person (schema 17)

The English scene review keeps speaker and addressee roles separate, with
scene-local names and stable anonymous narrator IDs. It can inherit roles over
an adjacent continuation tag (e.g. “she added”) after an explicitly identified
turn. It never assumes strict alternation. A supported overt vocative or
reporting complement can supply the recipient. Only a unique prior explicit
alias in the scene may canonicalize such a candidate. Conflicts, chapter
breaks, intervening narration, generic second person, nested quotations, and
incomplete quotations block the corresponding binding or generate a question.
An unidentified “you” does not inherit an identity from a different turn.

These are English SCL discourse rules. Aṣṭādhyāyī 1.4.54 models the agent
role; 1.4.105 and 1.4.107 constrain Sanskrit person agreement upstream.
The implementation does not attribute paragraph-level coreference or modern
English punctuation rules to Pāṇini. Role anchoring is not proof of identity.
All names, turn links, and pronoun bindings remain separate from execution.

### Compositional reporting frames (schema 18)

The scene reader recognizes bounded reporting clauses after a fronted
circumstance, after an overt comma-delimited coordination, or in a
comparative construction such as “as did NAME, saying softly:”.
The name in the reporting predicate's subject slot is distinguished from
names in the introductory clause. A compatible terminal vocative can
anchor second-person address. A local named activity subject can be offered
as a candidate before an adjacent “then she/he said”; conflicting names
and intervening paragraph changes prevent that inference. These are
review-only English extensions, not new Sanskrit rules or identity proof.

### Optional dependency-parser pilot

Install `requirements-rc4-dependency-pilot.txt` explicitly, then run
`python -m core080.english_dependency_review_rc4 FILE` for a sidecar.
The pinned English spaCy pipeline proposes source-backed subject and
recipient edges. RC4 checks reporting scope, quotation completeness,
conflicts and role separation before surfacing named candidates. It
does not replace existing scene labels, certify identity, infer authority
or enable execution. It does not perform document-wide coreference.
Neither the base reader nor the CLI downloads models at runtime.
The deterministic core report and its replay schema are unchanged.
Run `python -m validation_rc4.test_dependency_model` with the optional
dependencies installed to replay real-model contrast examples.

### Stable reporting roles under layout changes (schema 19)

The scene layer uses one overt-recipient grammar before and after a quote.
It treats speech subject, `to + named recipient` (or a supported indirect
object), and a bounded optional manner phrase or supplement as separate
slots. A supported supplement or a line wrap no longer deletes the
recipient. A comma outside the closing quote retains its original offset.
A competing vocative or coordinated recipient remains ambiguous rather
than choosing a single person. An anonymous subject does not prevent
naming its directly addressed recipient. Native English scene review
requires no NLP dependency for these supported forms.

`validation_rc4.dialogue_invariance` is a strict, model-free regression gate:
it varies names, tag order, punctuation, whitespace and adjuncts while
checking both roles, and tests blocking for ambiguity, open quotations,
subordinate reports and paragraph boundaries. This controlled gate does
not replace held-out literary evaluation.

### Visible names and adjacent turns (schema 20)

The scene report records `contextual_links` with source witnesses.
A shared action/reporting subject, an overt interrupter, and a tightly
bounded “opened her own door and her voice said” frame can supply a
speaker from the text. In a local named-topic-and-meeting frame the named
counterpart is a tentative addressee, not automatically a recipient in
other nearby turns. Two directly adjacent, distinct, overt speakers
exchanging complementary honorifics may supply an addressee candidate
if the previous speaker's title supports it. An intervening scene,
conflicting evidence, or an unnamed participant prevents guessing.
These are review candidates only and never provide executable authority.

### Optional chapter-context comparison

Use
`python -m core080.english_chapter_review_rc4 FILE --quote A B --excerpt L R`.
Supply half-open Unicode character offsets, including the quotation marks
in the target and excluding unrelated chapters. The same target is reviewed
inside the exact supplied excerpt and in up to three bounded paragraph windows.
Explicit narrator self-identification is additionally looked up in the
chapter before the target without crossing an observed scene heading.
A later introduction, a quoted claim or conflicting narrator names are not
used. The old 4,096-character core and its replay schema are unchanged.

To compare published BookNLP small-model output, provide both
`--booknlp-directory` and `--booknlp-stem`. The reader accepts validated
`.tokens`, `.entities` and `.quotes` tables, binds them to the source
digest, verifies offsets and text, and retains the separate model proposal.
A hybrid candidate fills a missing speaker only when the quote matches
and SCL corroborates the exact anonymous reporting mention. A disagreeing
model may not overwrite a local name, and conflicting clusters are not
promoted. BookNLP is not treated as an addressee predictor. The adapter
does not load or download a model. The supplied chapter is never executed,
and every mode is review-only.

### Chapter reporting witnesses (chapter schema 2)

The chapter reader can now retain explicit reporting subjects when a
quotation is introduced by a reporting complement, a vocal onset, a
discourse marker before the subject, a reflexive speech tag, or a
postposed tag next to emphatic punctuation and an ellipsis. Each
candidate still uses the exact local subject span. The hybrid checks
this span against the external reporting mention, never against a name
merely found nearby. Conflicting character clusters and competing
subjects block promotion. An explicit medial vocative may supply a
separate addressee; listing a character or resolving the speaker does
not supply an addressee. The local RC4 parser keeps its existing schema.

### Chapter role binding without guessing identity (chapter schema 3)

The chapter sidecar distinguishes evidence for a speech role from
evidence for a participant's name. Source-aligned clefts, explicit
perception or speech complements, continued subjects, and overt
recipients provide new bounded witnesses. An explicit reflexive
speech complement can make the same named participant speaker and
addressee; other role collisions do not use this exception. A
vocative can ground an addressee even when the speaker is unknown.
Learning that a pronoun is the grammatical reporting subject does
not prove the model's new antecedent suggestion. That suggestion
remains separate where independently supporting evidence is missing.

These are English source-reading enhancements. The local RC4 reader
and its replay schema are unchanged. Full-score literary evaluation
is separate from the technical build gate, and abstentions are not
counted as successful named attributions.

### Optional quote-to-person graph

Run `python -m core080.english_attribution_links_rc4 FILE --quote A B
--excerpt L R` with half-open Unicode source offsets. The review reports
quote-to-role and role-to-person evidence separately. An overt reporting
frame can identify an anonymous or descriptive participant without
supplying a name. A prior explicit description or alias in the same
scene can supply the name. Definition links compose through bounded,
acyclic paths. Conflicting or incomplete paths do not collapse to a
nearest name. External model links remain advisory. The source spans and
rules for each link are exposed for review. The recommendation arm may
retain an existing named native candidate when the graph adds no
conflict; such a retained label is not reported as a new graph proof.

The established clause and chapter reports are left unchanged. The new
layer does not infer authority, certify people or produce action
candidates. It is not unrestricted prompt or literary coreference.

### Quote-to-role witness recovery (link schema 2)

The chapter comparison now preserves existing source-aligned native
attribution spans in the typed graph, even when the independent chapter
frame recognizer does not recreate them. It also reads bounded
postposed reporting heads with a manner adjunct, temporal preposed
reporting clauses, and explicitly signaled speech continuation.
Reflexive phrases and vocatives before addressed questions are
recorded as recipient roles, not automatically assigned identities.
An unverified quote boundary, quoted nesting, incompatible tags, or
unresolved identity still prevents an unsupported name. BookNLP remains
advisory, and the stable local report is unchanged.

For the pilot, separately audit whether a recovered speaker mention
falls within a uniquely source-aligned PDNC reporting expression. This
is expression coverage, not proof of the correct person or a substitute
for exact named speaker and addressee scores.
