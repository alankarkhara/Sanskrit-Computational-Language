# RC4 native sandhi and the Sanskrit paragraph bridge

This revised local candidate implements the bounded extensions proposed in the RC4 audit. The released RC3 archive and legacy compiler remain unchanged. No historical rule is credited with modern grants, scope enforcement, cryptographic checks or other execution behavior.

## Native sandhi

The additive native adapter executes 6.1.77 (dadhi + atra → dadhyatra), 6.1.101 (dadhi + indraḥ → dadhīndraḥ), 6.1.87 (rāma + iti → rāmeti), and 6.1.88 (rāma + eva → rāmaiva) through one finite engine. A suppressed rule is reported only when its premises were met. For rāma + atra the false suppression of 6.1.77 is gone. Lateral vowels ḷ and ḹ are quarantined pending source review. The test matrix covers all 144 ordered pairs of the 12 admitted vowel tokens: 96 resolve, 48 reject, with 12 genuine overlaps. This is finite conformance, not unrestricted sandhi.

    python -m grammar.sandhi_native_rc4 certify rc4_examples/four_native_sandhi.scl > /tmp/scl-rc4-sandhi.json
    python -m grammar.sandhi_native_rc4 verify rc4_examples/four_native_sandhi.scl /tmp/scl-rc4-sandhi.json
    python -m grammar.sandhi_native_rc4 run rc4_examples/four_native_sandhi.scl --certificate /tmp/scl-rc4-sandhi.json

The adapter binds exact source, call sites, compiled representation, and checked lowerings. It does not replace the inherited compiler, handle arbitrary runtime strings, or prove general compiler correctness.

## From Sanskrit clauses to reviewable actions

The finite clause analyzer reports actor, object, recipient, instrument (1.4.42), source (1.4.24), and locus (1.4.45), with role-specific morphological witnesses. Case endings do not assign universal roles. In a native step, vākyam binds a supported singular clause to independently supplied participant, resource, place, and operation IDs. Where readings or referents compete the reviewer asks. Instrument use requires custody plus a separate instrument grant. A source checks a frozen object location; a locus checks a frozen actor location. The simulator transfers custody but does not infer physical motion or update location records. Unsupported grammatical acts, e.g. manufacture or intransitive motion without a corresponding simulator primitive, remain review-only.

    python paragraph_rc4_cli.py rc4_examples/sanskrit_nested.scl rc4_examples/snapshot_sanskrit.json

The sample reads with a lamp in a house, gives only one reading a later time window, and transfers an object from a named source only after the designated reading succeeds.

## Cross-clause semantics inspired by grammatical techniques

- Scope and carry: mātṛ declares a parent; a child can apply only within its parent's target set. anuvṛtti restricts the inherited fields. Each selected field retains all equal witnesses, exact targets, and scope ancestry.
- Exception: niṣedha names the exact inherited source and field affected. It does not cancel an unrelated scope, authorize actions, or automatically apply outside the child. Conflicts in the same field ask for clarification; exclusive timing modes require revision instead of “later wins.”
- Order: an unordered same-time write/read or write/write conflict in the closed simulator requires an explicit order. Instrument custody reads are in the conflict footprint.
- Outcome visibility: siddhiśarta reads an earlier terminal simulated outcome, not a draft promise, future event or unsigned source. The simulator enforces readiness through dependency validation and rejects consumers before the producer's full reserved timeline.
- Attribution: anuvṛtti, adhikāra, apavāda and asiddhatva inspire these SCL conventions. They are not claims that the classical text specifies paragraph authorization or production computation.

Primary sources: [Aṣṭādhyāyī text](https://gretil.sub.uni-goettingen.de/gretil/1_sanskr/6_sastra/1_gram/paniniiu.htm), [Kiparsky's rule architecture](https://web.stanford.edu/~kiparsky/Papers/hyderabad.pdf). Independent bilingual annotation and broader morphology remain open.

For replayable bounded premise, exception, and ambiguity decisions, see [RC4_BOUNDED_RULE_RESOLUTION.md](RC4_BOUNDED_RULE_RESOLUTION.md).
