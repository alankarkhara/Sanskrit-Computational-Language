# CERT36 — native sentence repetition and phonological dependency research
Alankar Sukhdev Singh Khara / SCL RC6 development only.

This batch takes a scoped part of Chapter 8 beyond single-word inflection. A caller must supply explicit meaning, register or school. No default grammatical behavior is changed for chapter 8.1 repetition or 8.4 recitation contexts. No claim of complete normative coverage, automatic context identification, or unrestricted language comprehension.

## Implementation
* `vidyut-prakriya/src/ashtadhyayi.rs`: typed first-pada frequency or exhaustivity (8.1.4), exclusion particle (8.1.5), Vedic meter filling (8.1.6), proximity particles (8.1.7); records actual whole-pada duplication (8.1.1), marks duplicate terms as āmreḍita (8.1.2), sets their anudātta accent when accent enabled (8.1.3). 8.1.14 is a bounded lexical respective-allocation form. Applies before boundary sandhi, preserves typed morphology and derived pada archives. Only the initial selected pada in the request is covered; repeated kṛdantas, other permitted loci, interactions, and accent exceptions remain open.
* `core/tag.rs`: separate technical selection flag and traditional designation.
* Explicit recitation operation in `ashtadhyayi.rs`: single unanalyzed SLP1 pada, detected first eligible stable unaspirated consonant only; optional 8.4.46 or 8.4.47 candidate; 8.4.49 sibilant/vowel prohibition, 8.4.50 three-or-more consonant cluster in Śākaṭāyana scope, 8.4.51 Śākalya scope, 8.4.52 long vowel scope. A prohibition is logged only if actual candidate exists. No general claim for multiple sites, aspiration (8.4.53), word-internal boundary analysis, or school-wide phonetics. Ordinary output remains default.
* `dvitva.rs`: trace actual duplication and exclusion at existing native copy-span computation (6.1.1, 6.1.2, 6.1.3), retaining original trigger traces.
* `angasya/asiddhavat.rs`: attempt noncausative hlAd before niṣṭhā (6.4.95); distinct from historical Ric branch.
* `vyakarana.rs` and runner `main.rs`: explicit contexts and compatibility. For typed frequency/distribution, use existing typed vAkya expression; for particle and phonetic cases, closed `mode=vakya, words=[...], scl_context=...` surface request. Wrong scope returns unsupported; optional branches retained. Native output is derivation-only, never execution/authorization.

## Source basis
Edition's rule identifiers and Kāśikā explanation (not shifted headings on certain web pages): https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/8/8.1.1.htm through 8.1.7, 8.1.14; 8.4.46–52; https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/6/6.4.95.htm; existing attributed source fixtures kashika_6_1.rs and kashika_8_2.rs. No new external corpus redistribution.
## Evidence gate
`cargo test --locked -p scl-cert-runner --test cert36 -- --test-threads=1 --nocapture`. Only the exact predeclared surface (or fixed lexical surface plus verified actual accent state) with a native Aṣṭādhyāyī rule event qualifies; failures stay unresolved. Diagnostic group completion does not imply all probes passed. The reconciler adds distinct verified rule IDs to CERT35's ledger, not previously counted IDs or merely newly added source strings. Independent normative certification is separate.
