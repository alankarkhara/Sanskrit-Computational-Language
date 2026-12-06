# Pāṇinian prior-action review in RC4

[Aṣṭādhyāyī 3.4.21](https://www.sanskritlibrary.org/grammatical/data/A.3.4.21.html),
*samānakartṛkayoḥ pūrvakāle*, supplies the two conditions modeled here:
a shared **kartā** for two actions and an earlier action. The affix **ktvā**
is [carried forward from 3.4.18](https://www.bhagavadgita.org.in/panini/3/4/21)
by anuvṛtti. This RC4 implementation recognizes those conditions using two
[attested surface forms](https://njaryasamaj.org/docs/SanskritGrammar.pdf#page=51)
rather than implementing a general Pāṇinian derivation.

```sh
python -m grammar.prior_clause_rc4 'pustakam paṭhitvā ; rāmaḥ gacchati'
python -m grammar.prior_clause_rc4 'gatvā ; rāmau pustakam paṭhataḥ'
python -m grammar.prior_clause_rc4 'pustakam paṭhitvā ; rāmaḥ gamiṣyati'
python -m unittest discover -s tests -p test_prior_clause_rc4.py -v
```

The first example represents Rāma reading the book before going. The second
shows a dual kartā; the third shows why the prior action has no **independent
tense**. A future main action does not by itself make the prior action
past relative to speaking time. The report captures only the relative
ordering conveyed by the supported construction.

The semicolon is an **SCL input convention**, not a Sanskrit punctuation rule.
The finite clause requires an overt third-person nominative kartā. The first
clause omits it and uses one clause-final form from the closed table:
**paṭhitvā** (read) or **gatvā** (go). The existing finite-clause role analyzer
is reused with an internal probe to check the arguments, but the probe's
present morphology does not appear as tense evidence for the prior action.
Changing the first example to
`sītā pustakam paṭhitvā ; rāmaḥ gacchati` produces an error rather than
silently transferring the action to Rāma. The fragment likewise does not
support separately stating the same nominative in the prior phrase.

This is **review-only**. The module does not infer time points, assert that
events occurred, infer permission, or provide an executable plan.
It does not support arbitrary roots, lyap, discourse coreference, or accept
general Sanskrit running text. The digest covers exact input bytes encoded
as UTF-8; verification independently regenerates the report and is not
a digital signature or fact validation.
