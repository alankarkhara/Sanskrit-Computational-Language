# CERT47 — bilingual construction review, unreleased development

Parent CERT46 commit c24478105b8bdce62917ff91772c9d47f44535f4.
Implements bounded Sanskrit relative-correlatives, iti content and paired
adverbial subordinates; composes existing C4 nonfinite event relations.
Adds English restrictive descriptions, object control and explicit
discourse ellipsis/reference evidence. Independent bilingual projection
comparison is deliberately lossy and never claims full equivalence.
Ten additive Alankar records, 171 active entries. No new native engine
changes or Pāṇinian normative certification. See the canonical construction
specification and versioned inventory.

Developer diagnostics:
    PYTHONTZPATH='' python -B -m unittest rc6.test_cert47 -v
    PYTHONTZPATH='' python -B -m unittest rc6.test_cert42 rc6.test_cert43 rc6.test_cert44 rc6.test_cert45 rc6.test_cert46 rc6.test_cert47 -v

Full native regression requires the pinned GitHub environment. No official
RC6 release, tags, public RC5 changes or unrestricted coverage claim.
