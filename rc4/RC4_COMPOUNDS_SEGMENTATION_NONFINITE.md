# RC4: compound referents, reverse vowel sandhi, and nonfinite review

This fragment adds three evidence-producing interfaces. None authorizes or
executes actions. Successful recovery is limited to the declared vocabulary
and grammatical profiles below.

## Compounds

```sh
python -B -m grammar.compound_rc4 rājapuruṣaḥ
python -B -m grammar.compound_rc4 pītāmbaram
python -B -m grammar.compound_rc4 pītāmbaram --referent-scope external
```

- [2.2.8](https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/2/2.2.8.htm):
  the attested genitive tatpuruṣa `rājapuruṣaḥ` denotes the person (head),
  with a relation to the king. `rāja` is the supplied member realization,
  not a derived stem. 
- [2.1.57](https://www.intratext.com/IXT/SAN0012/_PAK.HTM) (numbering of that
  edition, identifiable by *viśeṣaṇaṃ viśeṣyeṇa bahulam*): the attested
  adjective–noun compound `nīlotpalam` denotes the lotus (head).
- [2.2.24](https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/2/2.2.24.htm):
  the attested `prāptodakaḥ` and `pītāmbaraḥ` profiles denote something outside
  the compound, a village reached by water or a person wearing yellow clothing.
- The surface `pītāmbaram` supports a constructed contrast: the head reading
  denotes the garment (neuter), while the masculine accusative can denote its
  wearer. The report keeps both under the declared profiles. An explicit
  referent-scope filter is caller input, not a conclusion inferred from context.
  The report neither identifies a particular person nor collapses syncretic
  nominal cells when only one construction remains.

The pilot covers two-member, declared compound profiles, not recursive or
arbitrary compounds, coordination compounds, accent, or productive derivation
of internal case deletion. Fusion is replayed for the admitted vowel joins.
Reports preserve the exact full-token span rather than assigning impossible
separate character spans across a fused vowel.

## Reverse vowel sandhi

```sh
python -B -m grammar.reverse_sandhi_rc4 dadhyatra dadhi atra
python -B -m grammar.reverse_sandhi_rc4 rāmātra rāma rāmā atra rāmātra
```

For one boundary, enumerate the ordered pairs from the caller's bounded
vocabulary. A split is evidence only if it reproduces the supplied token
under the existing forward implementation of 6.1.77/87/88/101. The
second command retains both splits and the independently declared whole
token. Spelling alone does not choose among them. This is not a new count
of classical rules, and does not yet implement consonant sandhi, arbitrary
lexicon lookup, or paragraph-wide segmentation.

## Nonfinite prepared bases

```sh
python -B -m grammar.causal_roles_rc4 'rāmaḥ patraṃ likhitum gacchati'
python -B -m grammar.causal_roles_rc4 'patraṃ lekhitvā ; rāmaḥ gacchati'
```

The same prepared-base suffix operation can supply a tumun infinitive or
a ktvā form. The new writing profile admits the [listed √likh variants](https://www.sanskritdictionary.in/shabdkosh?search=%E0%A4%B2%E0%A4%BF%E0%A4%96%E0%A5%8D)
from supplied `likhi` and `lekhi` bases, with evidence of what is generated
and what is declared. Purpose/desire is kept separate from relative
prior time; the controlled ktvā clause still requires an overt third-person
main actor and an explicit semicolon. No absolute tense, successful completion
of a desired action, or physical causal relation is inferred. This is not
a general root-to-nonfinite derivation or automatic iṭ/guṇa selection.

Run `python -B rc4_compound_nonfinite_check.py --output /tmp/scl-compound-evidence.json`
to collect the **18 controlled release demonstrations**, including unsupported
and ambiguous checks. The release verifier retains the earlier review and
workflow tests unchanged except for replacing the obsolete rejected
`likhitvā` fixture with a still-unsupported form.

See [RC4_COVERAGE_REPAIR.md](RC4_COVERAGE_REPAIR.md) for typed declarations, consonant voicing, and the new nonfinite frames.
