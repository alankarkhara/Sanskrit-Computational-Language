# CERT40: native context and grammatical rules

Author of SCL: Alankar Sukhdev Singh Khara. Cumulative extension of CERT39, not a new release.

## Interface and architecture
The Rust runner accepts `mode=typed_context`, with a closed frame `domain` and explicit `facts`. It dispatches to real operations in `context40.rs` (sound grade, phoneme classes, augment position, affix series indexing, designation, retention, ordering, compounds, contextual modality, pada, tense, predicate coordination, role selection, derivational visibility). Finite lexical and affix-scope profiles are source-derived from prior CERT26–31 Python modules. The engine computes actual results, including dynamically ordered terms, SLP1 transformations, option sets, affix membership and contextual licenses. It does not read the fixture files at runtime; fixtures are test-only. Some outputs are deliberately bounded historical attestations rather than an unrestricted prakriyā.

The input has no target-rule identifier or caller-supplied expected output. Unknown or mistyped fields are rejected; null and omitted facts cannot be substituted with default facts; domain-specific guard checks and nonexhaustive status govern output. Multiple alternatives remain explicit. A provisional result is not an accepted interpretation. Neither the runner nor the Python adapters authorize or execute real-world action. The explicit native clause entry point is `Grammar.analyze_typed_context`; earlier compatibility functions are not removed.

## Provenance and normative limitations
Rule identifiers are the selected 3,983-identifier Aṣṭādhyāyī edition already used by CERT39. Each execution history includes its rule identifier and existing source-commentary locator. The native context source ports CERT26–31 developer-written profiles (see `generate_profile.py`, `profile-source-sha256.txt`, and inherited source archive). A historical usage designation cannot be applied to a contemporary person or used for social policy. No independently adjudicated philological labels were obtained. Coverage is a count of rule identifiers with bounded positive/negative execution evidence, not complete execution on all lexical, semantic, Vedic, or exception conditions.

## Reproducibility
Run `cargo test --locked -p scl-cert-runner --test cert40 -- --test-threads=1 --nocapture` in the restored Rust workspace. Each diagnostic logs its full positive and negative parity and the targeted rule result. Validate the raw logged records with `verify_ledger.py` against the exact CERT39 ledger. Only fresh verified pairs are promoted; unexecuted/failed pairs are left in the residual inventory. Native bridge translation, forced Kāśikā failures and missing Vedic corpora remain separate gates.
