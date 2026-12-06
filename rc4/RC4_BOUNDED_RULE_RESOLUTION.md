# RC4: bounded rule resolution and traceable exclusions

The resolver checks finite declarations for a single decision target. It
does not implement universal Pāṇinian precedence, Sanskrit free prose,
workflow permissions, or a general proof of semantic correctness.

- **Inheritance:** a child can name only targets already in the parent, and
  uses all ancestral premises. A child is not higher priority just because
  it is more deeply nested. Out-of-scope, false, missing, and not-yet-visible
  premises are distinguishable in evidence.
- **Explicit exceptions:** only a surviving and applicable candidate may
  suppress another applicable candidate via a named edge in its own scope
  or an ancestor. Cross-sibling overrides, cycles and widened target sets
  are rejected. An ineligible rule is not reported as suppressed.
- **Visibility:** each supplied fact has an explicit visibility stage.
  A potentially relevant later fact cannot be used early, even when another
  reading would otherwise survive. Its value is not printed in premise
  evidence before its stage. This is a review convention over supplied test
  data, not a confidentiality mechanism or a substitute for obtaining trusted
  facts at runtime.
- **Unresolved meaning:** exactly equal typed JSON values share their source
  list; distinct surviving values are a clarification menu, not a score or
  a last-declaration default. No surviving reading records a failure, and
  pending relevant evidence blocks a final decision. The request and result
  digests support replay; verified replay does not certify the premises.

## Integration boundaries and evidence

The native RC4 vowel-sandhi adapter now uses the resolver to select its
actual replacement. The existing local rule 6.1.101 overrides the proposed
6.1.77 replacement only in the genuine same-family overlap; there is no
such suppression for `rāma + atra`. The old result and the previously
admitted 144-input vowel matrix remain unchanged; the certificate gains
a structured rule-resolution witness.

The workflow's existing **reference and scope menu** code uses the
resolver for deciding whether one semantic value remains. The actual
reviewer still owns producing the eligible menu, checking explicit
answers, scope, timing and effects, as well as existing grants and
signatures at the applicable stage. A report or a ready proposal cannot
authorize a transfer. The demo compares the resolver with named exceptions
in the existing nested workflow, and with the existing guard rejection
before its fictional producer is terminal. It never executes an action.

Use the installed review-only CLI with a model emitted by the demo:

```sh
python -B rc4_rule_resolution_demo.py --output /tmp/rc4-rule-resolution-demo.json
python -B -c 'import json; print(json.dumps(json.load(open("/tmp/rc4-rule-resolution-demo.json"))["cases"]["sandhi_real_overlap"]["model"]))' > /tmp/rc4-model.json
python -B -m grammar.rule_resolution_rc4 /tmp/rc4-model.json
```

The release records 12 demonstrations and explicit controls for conflicting
rules, inherited scope, typed equality, false suppression, staged
visibility, and forged evidence.

Historical connections: [Aṣṭādhyāyī 1.3.11](https://www.sanskritlibrary.org/grammatical/data/A.1.3.11.html)
on a governed domain, [1.4.2](https://www.sanskritlibrary.org/grammatical/data/A.1.4.2.html)
on conflict, and [8.2.1](https://www.sanskritlibrary.org/grammatical/data/A.8.2.1.html)
on relative inoperativity are useful points of comparison. The SCL design
uses explicit engineering conventions; it does not claim a universal
interpretation or implementation of any of those three sūtras.
