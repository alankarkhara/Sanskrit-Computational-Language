# Bounded Pāṇinian causal grammar

Use the new review-only entry point on separate citation-style tokens:

    python -B -m grammar.causal_roles_rc4 'rāmaḥ bālam grāmam gamayati'
    python -B -m grammar.causal_roles_rc4 'sītā māṇavakaṃ vedaṃ pāṭhayati'
    python -B -m grammar.causal_roles_rc4 'rāmaḥ bālam na gamayati'
    python -B -m grammar.causal_roles_rc4 'pustakam paṭhitvā ; rāmaḥ gacchati'

The first separates the causer (Rāma), the person made to go, and the
destination. The second keeps the reciter distinct from what is recited.
The third records a negated causal claim, not a positive event. The fourth
records relative order and a shared grammatical actor; it does not infer
that reading caused going. The companion ordinary-clause path reports
instrument and source roles without promoting them to causal links.

## Classical basis and local bounds

The implementation links its admitted subcases to Aṣṭādhyāyī 3.1.26
(causative context), 1.4.55 (instigator as hetu and kartā), and 1.4.52
(base actor becomes karman in specified constructions). The two finite
stems are supplied lexical premises. The implementation checks their
third-person present cells and the overt case and number of arguments; it
does not derive arbitrary causative stems or cover every class in 1.4.52.
The recitation frame is specifically bounded to the documented sound-object
example. The role profiles and selected list of people and goals are SCL
decisions. The controls reuse 1.4.42 (instrument), 1.4.24 (source), and
3.4.21 (prior action with a shared actor).

When a role is unsupported or absent, the reviewer rejects the input or
asks for that role rather than guessing. When both readings survive, it
keeps both. The limited explicit negation is `na` directly before the
causative verb; other scopes, quotation, and general causal discourse are
outside this entry point. Causation here is a **relation expressed by a
sentence**. There is no verified event, instrument-to-outcome inference,
mechanism, prediction, counterfactual test, authorization, or execution.

Primary text: [Aṣṭādhyāyī, Sanskrit Library](https://samagra.sanskritlibrary.org/grammatical/data/panini.html).
Construction examples: [1.4.52 with Kāśikā examples](https://sanskritdictionary.com/panini/1-4-52)
and the [Columbia causative handout](https://www.columbia.edu/~aso2101/teaching/causative.pdf)
for the teaching/recitation contrast. These references support restricted
subcases, not an independent completeness claim.

## An external case alternation for kṛ

The bounded mat-making frame admits the documented pair from
[Patel Preeti Khimji, *Vibhakti Divergence*, §3.3 example 4](https://sanskrit.uohyd.ac.in/faculty/amba/PUBLICATIONS/Student_Thesis/Preeti_MPhil.pdf#page=26):
`svāmī bhṛtyaṃ kaṭaṃ kārayati` and `svāmī bhṛtyena kaṭaṃ kārayati`.
Both identify the master as causer, the servant as embedded performer and
the mat as the object made. Original case evidence is retained: the performer
is accusative in the first and instrumental in the second. This frame uses
[Aṣṭādhyāyī 1.4.53](https://www.sanskritlibrary.org/grammatical/data/A.1.4.53.html)
and, when the performer is instrumental, [2.3.18](https://www.sanskritlibrary.org/grammatical/data/A.2.3.18.html),
rather than applying the motion/recitation rule to this verb.

With the new vocabulary and frame held fixed, a test removing only the
instrumental alternative accepts the accusative case and rejects the
instrumental case. Enabling the alternative accepts both. The plain
`bhṛtyaḥ kaṭaṃ karoti` control has one grammatical actor and no separate
causer. Substituting an instrumental lamp does not turn it into a performer,
and the instrumental allowance does not leak into the motion frame. The
model does not handle all kṛ senses, hṛ, general in-stems, or additional
instrumental attachments. This is controlled grammatical evidence, not
verification of a causal mechanism or a broad parser benchmark.

## Distinguishing an expressed purpose from a tool or a causer

[Aṣṭādhyāyī 2.3.23, hetau](https://www.sanskritlibrary.org/grammatical/data/A.2.3.23.html)
now has an additional bounded application in the documented construction
`saḥ adhyayanena vasati` (“He stays in order to study”). The instrumental
nominal is a **stated purpose** in this frame, not the means of staying,
the person who makes him stay, or evidence that study took place.
The pronoun still needs an antecedent. The source is
[Khimji §5.7, example 51](https://sanskrit.uohyd.ac.in/faculty/amba/PUBLICATIONS/Student_Thesis/Preeti_MPhil.pdf#page=51).

A matched feature toggle holding vocabulary fixed changed admission from
0/6 to 6/6 permutations of one documented sentence. It did not change the
three means/causative/temporal classifications or the three rejection
controls. The six permutations are not six independent attested examples.
The rule is not a blanket mapping for instrumental nouns, and no other
purpose verb, implicit reason, or negated purpose construction is admitted
by this addition.

See also [RC4 infinitival relations](RC4_INFINITIVAL_RELATIONS.md), which distinguishes purpose and desire from the existing prior-action path.

See also [participial context and locative absolute](RC4_PARTICIPIAL_CONTEXT.md), including a local two-program evidence exchange.

For the bounded fear-source and physical-motion destination frames, see [RC4_SOURCE_DESTINATION.md](RC4_SOURCE_DESTINATION.md).

For the teacher, material, first-appearance and disregard frames, see [RC4_ORIGIN_BACKGROUND.md](RC4_ORIGIN_BACKGROUND.md).

For the selected compound, inverse vowel sandhi and reusable nonfinite review, see [RC4_COMPOUNDS_SEGMENTATION_NONFINITE.md](RC4_COMPOUNDS_SEGMENTATION_NONFINITE.md).

For distinctions between nominalized events, companions, prevention, and comparison baselines, see [RC4_EVENT_ROLE_CONTRASTS.md](RC4_EVENT_ROLE_CONTRASTS.md).
