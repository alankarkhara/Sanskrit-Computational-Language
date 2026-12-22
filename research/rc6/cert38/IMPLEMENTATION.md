# CERT38 — native contextual grammatical licensing
## Architecture and scope
The CERT28–30 bounded developer profiles have been ported to the native Rust
engine. This batch covers nominal/feminine/taddhita operations, contextual
affix licensing, nonfinite and linked-clause affixes, and predicate nominalization.
It retains closed typed linguistic conditions, optional alternatives, lexical
scope, explicit exclusions, and precedence. It neither infers semantic
premises from unrestricted prose nor generates a fabricated morphological
surface. An attested lexical item can be returned as a *license attribute*,
not as a new prakriya. Inheritance-only rows are not included.
 
- `rc6-native/scl-cert-runner/src/licensing38/*.json`: compiled immutable
  profiles, exported from `panini_taddhita29.py`, `panini_affix30.py`,
  `panini_clause28.py`, `panini_predicate28.py`. Source pointers identify the
  selected-edition rules and Sanskrit Documents commentary pages. No newly
  imported external prose or text corpus is distributed.
- `licensing38.rs`: closed primitive field typing, missing-fact matching,
  precedence, non-exhaustive branches, scope composition with base/affix
  sequences, and explicit pending exception detection. Rules are selected by
  declared lexical/semantic premises, not by supplied rule ID.
- `main.rs`: exclusive `typed_license` request mode. Existing derivation and
  CERT37 typed-relation modes remain unchanged.
- `rc6/native_clause_deriver.py`: native licensing bridge with canonical IDs.
  `rc6/g3_clause.py`: explicit instance-based routing of nominal, nonfinite,
  contextual-affix and predicate licenses; compatibility path retained.
  Native provisional blocking exceptions prevent morphology realization.
- `tests/cert38.rs`: positive/negative native fixture parity and separate
  interaction tests. `rc6/test_cert38.py`: G3 integration and ambiguity.
 
Example:
```json
{"mode":"typed_license","frame":{"domain":"nominal","facts":{"construction":"feminine","compound":"bahuvrihi","ending":"an","penultimate_a_elided":true}}}
```
The operation returns a provisional license and identifies the missing register
premise; a possible 4.1.29 exception blocks silent realization of 4.1.28.
When Vedic is explicitly supplied, the narrower rule supersedes 4.1.28.
 
## Verification and interpretation
Fixtures export expected positive and negative report values, pending IDs and
blocked IDs from the prior Python specification, and compare them against actual
Rust output. This is a native-versus-compatibility implementation check with
developer-designed inputs, not independent Sanskrit gold. Positive and negative
cases are never sent with rule selectors. Only exact native operation witnesses
from successful tests may be deduplicated into the cumulative native ledger.
Unresolved predicates remain unresolved; no authorization or action execution.
 
Native license evidence and complete normative certification must remain
separate. Some operations specify intermediate affix choices; optional branch
completeness across the entire grammar and independent philological validation
are not established. The return envelope's transport status is not a claim of
surface derivation or permission to act.

## Profile provenance
The exact earlier Python profile hashes are recorded in profile-source-sha256.txt.
The generator is included for reproducibility. It does not generate a new
philological specification and cannot convert a prior diagnostic into independent gold.
The per-domain rule registers will distinguish conditional rows, unique IDs,
positive/negative evidence, and the scope of the native licensing operation.
