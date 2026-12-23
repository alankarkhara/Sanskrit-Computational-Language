# CERT46 — bounded productive embedded construction development

Based on CERT45 development head 1a92d3a2fc497ac2db7a477d1b0d4808879915a8.
No RC6 release. No native Rust changes, new Pāṇinian evidence or normative
certification. Five additive Alankar records (four sentence, one special),
161 active registered entries, 483 alias keys; old register remains pinned.
The 22-category inventory is deliberately preliminary and language-specific.

See docs/rc6/RC6_CONSTRUCTIONS.md for specification and the limits of the
standalone SCL-E1 review transport. The test suite is developer-designed,
not independent accuracy adjudication. Local reconstruction uses hash-checked
CERT45 archive layers; complete GitHub CI, with pinned dependencies and native
engine, remains the authoritative regression environment.

Reproduce:
    PYTHONTZPATH='' python -B -m unittest rc6.test_cert46 -v
    PYTHONTZPATH='' python -B -m unittest rc6.test_cert42 rc6.test_cert43 rc6.test_cert44 rc6.test_cert45 rc6.test_cert46 -v

Next: restrictive relatives, Sanskrit native relative-correlative and
complement clauses, wider discourse/ellipsis and cross-profile verification.
