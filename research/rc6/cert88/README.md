# CERT88 — source-scoped discrepancy replay and explicit nested constraints

Parent CERT87 c2811e6d08d6c01c20b52102f05bae8695a6e8fc, both GitHub jobs successful (run 51484940806).

The unchanged CERT87 raw comparison is 155/197 exact, 39 extra-only, 3 no derivation.
Fresh archived-runner replay of all 197 retains every raw form; source helper
projection exactly reproduces pinned test_utils predicates for those helper
signatures (accepted 8.4.59, noisy cS, and bad final where applicable).
193/197 match the upstream helper view; 38 were raw extra-only.
One remaining historical extra form is the source-separated compound alternative
under 5.4.154, distinct from 6.4.11. Three historical nonderivations are
source-conditioned CERT66 alternatives: two explicitly distributive feminine
forms (dvipadikA, tripadikA) and the explicit Resemblance/Gotra yaY construction
(vEyAGrapadya); all rederived with expected artha and rule history 6.4.130,
with 7.3.3 for the final case. Thus 197/197 are accounted for under these
different evidence lanes, not 197/197 raw matches or independent adjudications.

New native Lisp syntax: explicit nested (:kft ... (require TEXT)),
(:tadDita ... (require TEXT)), (:strI ... (require TEXT)). It binds a source
constructor's required intermediate form to the existing Rust require API.
Literal unaccented SLP1 (1–80 characters), exactly one constraint per node,
no top-level require. An explicit taddhita pin cannot be replaced by automatic
per-form pinning. The engine's inherited pinned-base implementation can use the
first matching derivation path, so this is a bounded source-conditioned fixture
operation, not exhaustive analysis of alternative histories. No authorization.

An additional 220 exact source constructor translations (206 enabled, 14 ignored)
are enumerated relative to the previous narrow bridge profiles. These are
translation plans, not executed native matches yet. Fresh build runs 13
native positive/negative constraint probes and records all 220 raw outputs.
No Rust compiler in local workspace; the previous binary cannot accept require.
Do not claim the new native results until CI completes. Existing corpus and
source-scoped gate scores unchanged; no new rule identifiers, no release.
