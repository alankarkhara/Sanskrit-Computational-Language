# CERT39 native phonology, recitation, and designation
## Scope
Native Rust executes earlier bounded CERT29–30 operations on explicit SLP1
words and primitive linguistic annotations. The port includes actual
substitutions, augment placement, optional variants, phoneme retention,
vowel-position accent and pluta descriptors, duplication and intermediate
compound/anga transformations. Attested-only lexical forms are marked;
these are not unrestricted word derivations. Explicitly supplied semantic
conditions are not inferred from prose; no execution or authorization.
 
`rc6-native/scl-cert-runner/src/phonology39.rs` implements closed field
validation, typed matches, rule action dispatch, actual word adjustment,
precedence and scope composition. JSON profiles contain the bounded
conditions/actions; not rule-ID lookup requests. The native transport
returns per-operation history, pending rules, missing premises and
known potential blockers, without claiming exhaustiveness. G3 exposes
`analyze_typed_phonology(domain, facts)` on the selected native backend;
the existing static compatibility APIs remain unchanged.
 
Chapter 4 scope probes use the actual CERT38 affix compositor; a narrowly
scoped historical tadrāja designation 4.1.174 is added for the paYcAla
example and the aY affix. It is not a modern social classification or
a general designation oracle. See the historical affix definition at
https://vedicreader.com/v/s/4.1.174 and the Sanskrit Documents rule link.
The rule ID is not a caller input.
 
The fixed fixture generator replays prior developer diagnostic cases
from CERT29/30, compares full positive and negative output values, pending
and blocked lists, and captures exact witness history.
In the new historical designation case the positive and negative
expectations are separately hand-specified. No independent philological
adjudication is claimed, including for earlier declarative specifications.
No external copyrighted commentary is packaged. Source profile hashes
are recorded in profile-source-sha256.txt. Independent normative
certification, precedence across all Sanskrit systems, comprehensive
surface derivation and unrestricted-language interpretation remain open.
