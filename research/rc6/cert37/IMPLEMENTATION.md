# CERT37 — native typed semantic grammar

## Scope and source
This ports the existing CERT26 bounded relation grammar (not the entirety of
Pāṇini's rule semantics) to a native Rust data-driven selector. The main
selected-edition source remains `vidyut-prakriya/data/sutrapatha.tsv`; the
profile preserves the CERT26 source pointers to individual commentary pages
at Sanskrit Documents. Rule conditions were inherited, not independently
certified in this batch. The SLP1 roots and semantic labels are controlled
research predicates, not a complete lexicon. Original SCL code and generated
profile are governed by the project's Apache-2.0 license; no new external
commentary corpus is packaged.

## Architecture
* `scl-cert-runner/src/relations37.json`: immutable compiled-in mapping of
  domain, conditions, alternative results, exception overrides and source link.
* `relations37.rs`: validates closed typed facts, distinguishes absent and
  null from false, handles explicit gates, collects definite and potential
  rules, suppresses overridden rules, and guards competing interpretations.
* `main.rs`: exclusive `typed_relation` request mode. Morphology request
  behavior is unchanged, and typed results contain no fabricated surface.
* `rc6/native_clause_deriver.py`: native relation and case licensing with
  canonical provenance. `rc6/g3_clause.py`: explicit native route if opted
  into the native backend, otherwise preserves CERT26 compatibility route.
  Each licensed role/case is realized by the selected morphological backend.
  Missing evidence prevents realization; optional branches are retained.

Example:
```json
{"mode":"typed_relation","frame":{"domain":"karaka","facts":{"event_relation":true,"relation":"principal_means","root":"div","event":"play","prefix":"","prefixed":false}}}
```
The single analysis record contains both `karana` and `karman`, and a
status of `ambiguous` (not a unique interpretation). The outer research
transport status is not an authorization or a surface derivation.

## Verification
Native fixture results must match pre-existing CERT26 expected outcomes
and contain the exact rule ID; negative scope fixtures must return no
values and no traces. Tests also exercise missing exception premises,
precedence, optional branches and malformed typed inputs. Native/Python
parity and role→case→surface realization are separately tested.

Count only exact successful native operation witnesses, deduplicated
against the CERT36 ledger. This is **combined native operation evidence**,
NOT complete prakriya coverage or strict independent normative certification.
Neither native nor compatibility route can infer explicit semantic facts
from unrestricted language; no workflow authorization is granted.

## Profile generation and audit
`generate_profile.py` reproduces the exact compiled specification and fixtures
from the inherited CERT26 modules (SHA-256 of `rc6/panini_relations.py`:
`7d442decbccaa0f3506c293d647d6f8c6e7d1615a1d2354b3d4bf05c5c0b5c83`;
`rc6/test_cert26.py`:
`afdf26c38bf4483d78e2e765b8d4610bb024720ae5294a5bef43043629064870`).
`verify_ledger.py` checks the fixed expected fixtures against actual CI probe
records and counts only unique rule IDs absent from the previous ledger.
The checked-in witness index summarizes the actual CI traces; full records
and complete cumulative ledger are retained in the private checkpoint.
