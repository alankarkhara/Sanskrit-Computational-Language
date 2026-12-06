# RC4: sources of instruction, material, and appearance; disregard background

These four source-linked rules add bounded readings to the existing Sanskrit
grammar review. They do not change the action parser, grant any permission,
or verify that an event, utterance, or causal relation occurred.

| Rule | Controlled positive | Distinction preserved |
|---|---|---|
| [1.4.29](https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/1/1.4.29.htm) | `upādhyāyād adhīte`: the teacher is the source in the admitted teaching/learning construction. | In the Nyāsa's `naṭasya gāthāṃ śṛṇoti`, the performer is genitively linked to the song, not classified as a teacher or the source of a verified claim. |
| [1.4.30](https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/1/1.4.30.htm) | `śṛṅgāc charo jāyate`: horn is the material for the arrow in this frame. | No producer is inferred. This lexical construction does not settle the traditional debate over the full range of causes under the sūtra. |
| [1.4.31](https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/1/1.4.31.htm) | `himavato gaṅgā prabhavati`: Himavat is the site of first encounter under the Kāśikā/Nyāsa reading. | No producer or physical cause is inferred. The lexical genitive/ablative alternatives are retained in the evidence even when the construction selects the ablative. |
| [2.3.38](https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/2/2.3.38.htm) | `rudataḥ prāvrājīt` / `rudati prāvrājīt`: the departure into ascetic life is presented as proceeding despite the crying. The Kāśikā licenses genitive **and** locative in this disregard context. | Disregarded background is different from neutral temporal background (the existing 2.3.37 case) and does not establish a cause. Missing participants remain unresolved. |

The three source examples accept their listed citation-style boundaries only.
Evidence contains the untouched source spans alongside any local morphology
normalization. The recognized `prāvrājīt` pairs do not generalize to arbitrary
participles, uses of a genitive, or unrestricted prose. Negation is outside
these new profiles and intentionally fails closed.

## Reproduce

```sh
python -B -m grammar.causal_roles_rc4 'himavato gaṅgā prabhavati'
python -B -m grammar.causal_roles_rc4 'rāmaḥ putrasya krośataḥ prāvrājīt'
python -B rc4_origin_background_check.py --output /tmp/scl-origin-background.json
```

Fixed-vocabulary rule ablation: 1.4.29 **0/2 → 2/2**; 1.4.30 **0/2 → 2/2**;
1.4.31 **0/2 → 2/2**; 2.3.38 **0/6 → 6/6**. All 12 controls are unchanged
(exact report or rejection with all four rules off versus on). This verifies
bounded implementation behavior, not a held-out estimate of general accuracy.
