# RC4: coordination, genitive roles, lexical negation and ścutva

All four additions produce review evidence, not observation, permissions or
execution. They classify the admitted lexical/case profiles and do not
implement unrestricted Sanskrit.

| Rule | Implemented contrast and boundary |
|---|---|
| [2.2.29, dvandva](https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/2/2.2.29.htm) | Preserves the two or three members of selected enumerative compounds and distinguishes the singular collective profile. In `devadattayajñadattābhyām`, the members remain distinct and the three compatible dual case cells are retained. Collective agreement and coordinated mention do not infer a shared approval or assign effect targets. The compound boundary and final form are supplied for these examples, not generally derived. |
| [2.3.65, kṛt genitive](https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/2/2.3.65.htm) | In the attested `bhavataḥ śāyikā` construction the dependent is the agent; in `apāṃ sraṣṭā` it is the object. A compatible case ending by itself cannot decide the role. Instrumental `śastreṇa bhettā` and an ordinary genitive nominal relation do not acquire that rule. `bhavataḥ` retains its lexical genitive/ablative alternatives, with the bounded construction licensing the genitive reading. The adjacent rule 2.3.66 and arbitrary kṛt formation remain outside this pilot. |
| [2.2.6, nañ compound](https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/2/2.2.6.htm) | Scope is attached to the property expressed by a listed negative compound. In the constructed `apramāṇitaṃ patraṃ` reading clause, the document is described as unverified; the reading action is asserted unless a separate, directly attached `na` negates it. The spelling, by itself, does not determine authorization or whether an actual verification occurred. No general prefix stripping is added. |
| [8.4.40, ścutva](https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/8/8.4.40.htm) | The forward replay and inverse support the selected t/s boundary before unaspirated c. `tat + ca` and `agnicit + cinoti` yield the tested palatal boundary in context. The rule ID follows the Kāśikā numbering in the linked text. The helper implements the net surface change for these admitted inputs, not a full ordered derivation or general consonant assimilation. Other legal splits and declared whole words are retained. |

## Reproduce

```sh
python -B -m grammar.compound_rc4 devadattayajñadattābhyām
python -B -m grammar.causal_roles_rc4 'bhavataḥ śāyikā'
python -B -m grammar.causal_roles_rc4 'rāmaḥ apramāṇitaṃ patraṃ paṭhati'
python -B -m grammar.reverse_sandhi_rc4 tacca tat ca
```

The focused release record includes **19 controlled positive or contrast
cases** plus specific rejection controls in the unit tests. It is not a
random or held-out prose accuracy estimate.
