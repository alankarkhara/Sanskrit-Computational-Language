# CERT46 construction inventory and embedded review

The [paired inventory](../../research/rc6/cert46/constructions.json) seeds
22 construction categories, with separate English and Sanskrit status,
evidence anchors and semantic targets. It is neither exhaustive nor
independently adjudicated. Sanskrit proposals are not certified translations.
No English-subset-of-Sanskrit claim is made.

## Implemented bounded grammar

The standalone source grammar accepts one declarative English sentence:
- Named typed person + says/said/believes/believed/reports/reported + that +
  recursively composed proposition. The content is not independently asserted.
- Named person, who + finite predicate, + matrix predicate; or named document,
  which + named person + finite transitive verb, + matrix predicate.
  A shared head identity is enforced across both binder calls. These are
  nonrestrictive supplements only, not restrictive reference selection.
- If A, then B; Before A, B; After A, B; Because A, B; Although A, B.
  Arguments retain subordinate/matrix order; temporal relation labels state
  direction explicitly. No causation or occurrence verified.
- (A) and (B), (A) or (B). Both inclusive/exclusive alternatives retained.
  Explicit groups disambiguate high/low attachment; ungrouped coordination
  within this profile abstains rather than selecting a precedence.

Leaf interpretations delegate to CERT43. Candidate alternatives are composed
without truncation; only consistent shared relative heads survive. Depth 8,
128 candidates, 4096 source code points; unsupported grammar or evidence
causes whole-profile abstention. No pronoun or ellipsis inference in this
profile. Exact source and token offsets are retained; relative binder inputs
are explicitly marked synthetic. No new Pāṇinian certification.

## API and isolation

    from rc6.runtime import (
        analyze_constructions, compile_constructions,
        verify_constructions, construction_inventory
    )

Use language='english', session, snapshot, and the existing Entity catalog.
SCL-E1 is a standalone review-only transport for a singleton candidate,
not a replacement for SCL-L1/SCL-D1. Verify with the independent source and
same trusted catalog/session/snapshot. A conflicting or missing context
cannot be repaired by an SCL-E1 wire. The unified runtime exposes
construction_review as supplemental evidence only when its legacy context
is empty; it cannot use this as an execution permit or silently promote it
into the prior document schemas. Full cross-profile semantics remain open.

## Next

Restrictive relative and Sanskrit relative-correlative (ya-/ta-), iti
complements, additional finite and nonfinite subordination, unrestricted
attachment and an independently adjudicated corpus. Cross-profile semantic
certification is required before unified wire promotion.
