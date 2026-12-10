# Purpose, desire, and earlier action in RC4

| Input | Review interpretation |
|---|---|
| rāmaḥ pustakam paṭhitum gacchati | Rāma goes in order to read the book. Reading is the stated purpose, not an observed outcome. |
| rāmaḥ pustakam paṭhitum icchati | Rāma wants to read the book. The reading is desired, not observed. |
| pustakam paṭhitvā ; rāmaḥ gacchati | After reading the book, Rāma goes. The shared actor and earlier ordering are grammatical evidence, not an independently observed event. |

Run from the extracted RC4 source directory:

    python -B -m grammar.causal_roles_rc4 'rāmaḥ pustakam paṭhitum gacchati'
    python -B -m grammar.causal_roles_rc4 'rāmaḥ pustakam paṭhitum icchati'
    python -B -m grammar.causal_roles_rc4 'pustakam paṭhitvā ; rāmaḥ gacchati'

The bounded implementation uses the governing verb and case frame, not the
infinitive ending alone. It uses [Pāṇini 3.3.10](https://www.sanskritlibrary.org/grammatical/data/A.3.3.10.html)
for purposeful action, the desire context and shared-actor infinitive in
[3.3.157](https://www.sanskritlibrary.org/grammatical/data/A.3.3.157.html) and
[3.3.158](https://www.sanskritlibrary.org/grammatical/data/A.3.3.158.html), and
keeps the prior-action [3.4.21](https://www.sanskritlibrary.org/grammatical/data/A.3.4.21.html)
path intact. The purpose frame also shares its actor by an explicit local
SCL constraint; this is not a claim that 3.3.10 alone imposes that condition
in all Sanskrit. The lexical forms paṭhitum and dātum are admitted inputs,
not a general tumun or ṇvul derivation. The current governing stems are
present active gaccha and iccha. A selected destination attaches to motion;
a selected recipient attaches to the giving infinitive.

The module preserves exact source spans and asks about unresolved actors,
objects or recipients. A first-person grammatical pronoun is not an
authenticated identity. The local negation control accepts one explicit
`na` immediately before the governing verb; other scopes are rejected,
and the embedded event remains unverified even when the governing action
is negated. The output never licenses an action or verifies causation.
The locative absolute and participial cause comparisons remain separate
future work; no other syntax was broadened here.

Tests include 48 permutations of two fixture sentences, a matched three-way
contrast, a rules-off ablation with the lexicon fixed, first-person
agreement, attachment, negation, and negative controls. The exact
first-person desire example is documented in
[Sanskrit Lessons, §3.3.10 examples](https://njaryasamaj.org/docs/SanskritGrammar.pdf#page=51).
The constructed matched examples are not independent corpus observations.
