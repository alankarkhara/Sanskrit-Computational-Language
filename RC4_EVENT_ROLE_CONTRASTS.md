# RC4: event-role contrasts for Sanskrit review

These evidence-only profiles distinguish four relations that similar case
endings can express. No reading establishes an observed fact, physical
causation, or authorization. Existing workflow scope and execution are not
extended by these grammar profiles.

- [2.3.66](https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/2/2.3.66.htm):
  In the named eating/drinking verbal-noun frames, preserve an object expressed
  in the genitive and an agent expressed in the instrumental. In the
  rice example, Devadatta and rice belong to the eating, while `me` belongs
  to the matrix evaluation. The first-person identity remains unresolved.
  The shortened, citation-style rice-cooking/Brahmin-appearance contrast
  keeps the two heads separate; it does not activate 2.3.66. The existing
  single-genitive reclining (agent) and creation (object) controls are unchanged.
  This does not decide every derivative-specific exception or optional usage.
- [2.3.19](https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/2/2.3.19.htm):
  The attested father-and-son arrival and a few explicit marker profiles
  distinguish accompanying person from tool. Singular arrival agrees with the
  principal arriver; the companion does not become a separate workflow actor.
  Exact spans preserve the joined `sahāgataḥ` spelling when admitted.
- [1.4.27](https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/1/1.4.27.htm):
  Separate the cow(s), the barley they are kept away from, and the optional
  field where this takes place. An omitted controller remains a question.
  None of these roles implies actual departure or verified success.
- [2.3.42](https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/2/2.3.42.htm):
  In the admitted contrasting Mathurā/Pāṭaliputra group comparison, the
  ablative is the comparison baseline, not the source of wealth or quality.
  The profile retains the comparison dimension and direction without
  verifying the stated ranking.

## Reproduce

```sh
python -B -m grammar.causal_roles_rc4 'rocate me odanasya bhojanaṃ devadattena'
python -B -m grammar.causal_roles_rc4 'putreṇa sahāgataḥ pitā'
python -B -m grammar.causal_roles_rc4 'yavebhyo gā vārayati kṣetre'
python -B -m grammar.causal_roles_rc4 'māthurāḥ pāṭaliputrakebhyaḥ āḍhyatarāḥ'
```

The fixed-profile ablation enables one licensed analysis at a time with the
words unchanged. Each rule scores 0/3 with its profile disabled and 3/3
enabled. All 11 controls are unchanged (exact report or explicit rejection).
The checks establish behavior in a bounded set, not independent validation
of unrestricted Sanskrit or effects.
