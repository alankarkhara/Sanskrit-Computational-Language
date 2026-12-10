# RC4: fear-source and motion-destination review
 
Use the existing evidence-only command:

```sh
python -B -m grammar.causal_roles_rc4 'rāmaḥ corād bibheti'
python -B -m grammar.causal_roles_rc4 'rāmaḥ gṛhāt grāmāya gacchati'
python -B rc4_source_destination_check.py --output /tmp/source-destination-ablation.json
```

[1.4.25](https://www.sanskritlibrary.org/grammatical/data/A.1.4.25.html) licenses the
source of fear as *apādāna*; [2.3.28](https://www.sanskritlibrary.org/grammatical/data/A.2.3.28.html)
supplies its ablative surface case in this construction. Review recognizes a bounded
singular *bibheti/cora* frame. Unsandhied `corāt` and the specific contiguous
`corād bibheti` boundary share the morphological analysis; the latter retains
the exact supplied span and an explicit normalization note. Ordinary physical
departure remains distinct. The report never verifies that there was an actual threat.

[2.3.12](https://www.sanskritlibrary.org/grammatical/data/A.2.3.12.html)
licenses the alternate cases for the destination of the admitted physical
motion construction. Accusative remains supported, and dative gets a distinct
case witness. The [Kāśikā's village case pair](https://sanskritdictionary.com/panini/2-3-12)
motivates the bounded singular `gacchati` profile; admitted places are
`grāma`, `gṛha`, and `vidyālaya`. Where present, a distinct ablative
marks departure. This does not extend destination alternation to road/path
words, causatives, transfer recipients, mental motion, or unrestricted prose.
Arrival is not established by the mention of a destination.

The ablation keeps words and morphology fixed: fear-source licenses
**0/3 → 3/3** target readings, dative destination licenses **3/7 → 7/7**.
All **11** controls are unchanged (full report digest for accepted rows,
rejection for unsupported rows). These are controlled examples, not a
generalization estimate. The regression suite additionally covers 48
word orders of two source-plus-goal variants, verb-local negation,
source-span fidelity, ambiguous competitors, and missing participant questions.
The new review output neither creates actions nor changes the workflow parser.
