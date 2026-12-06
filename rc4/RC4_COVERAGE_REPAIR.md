# RC4: lexical transfer, scoped consonant voicing and nonfinite coverage

The eight valid inputs left unsupported in the earlier 30-case evaluation
are now regression cases. These changes are review-only and preserve the
distinction between no licensed reading and competing licensed readings.

## Typed compound pairs

```sh
python -B -m grammar.compound_rc4 raktotpalam
python -B -m grammar.compound_rc4 gurugṛham --declarations my-compounds.json
```

A declaration names a relation, two members, an inflection class and a referent
kind. For example `my-compounds.json` can contain:

```json
[{"construction":"genitive","left":["guru","guru","person"],"right":["gṛha","gṛha","place"],"paradigm":"a_n","referent":"house"}]
```

Each member is [surface realization, lemma, semantic type]. The implementation
checks that the types match the relation, derives the stem through an admitted
vowel join or eligible concatenation, and inflects the result. Supplied lexical
claims remain labeled as such. A spelling does not prove a semantic type or
identify an actual referent. The bundled lexical declarations include
`raktotpalam`, `brāhmaṇakambalaḥ` and `ūḍharathaḥ`; they use the same interface
as new user declarations, except for source labeling. The rules do not implement
arbitrary compounds or resolve every possible lexical reading.

## A forward consonant rule and its inverse

```sh
python -B -m grammar.reverse_sandhi_rc4 vāgīśaḥ vāk īśaḥ
```

The forward helper models a bounded part of
[8.2.39](https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/8/8.2.39.htm):
declared final `t, k, ṭ, p` before a vowel surface as `d, g, ḍ, b`.
The inverse only accepts a pair if the forward result matches the surface.
This does not model the general rule in all contexts, connected-text
segmentation or arbitrarily many boundaries.

## Nonfinite clause types and objects

- A bounded middle `ārabhate` family reports onset, not desire, purpose or
  completion. Added as a local frame, not credited as a newly implemented
  Pāṇinian sūtra.
- A declared prepared base `bhok` supplies `bhoktum` (to eat), with a food
  object frame rather than the writing/document frame.
- The declared prefixed base `ādā` supplies `ādāya` (having taken) with
  [7.1.37](https://sanskritlibrary.org/grammatical/data/A.7.1.37.html) as a local
  lyap witness. The existing 3.4.21 frame still checks a shared actor and
  reports only relative time. These lexical declarations do not claim
  general root-to-stem or prefixed absolutive derivation.

As before, reports cannot authorize or execute actions or verify event truth.

For the bounded coordination, lexical negation, genitive roles, and further consonant boundary review, see [RC4_COORDINATION_SCOPE.md](RC4_COORDINATION_SCOPE.md).
