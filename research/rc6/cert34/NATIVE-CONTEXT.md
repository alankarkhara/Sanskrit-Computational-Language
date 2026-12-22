# CERT34: contextual native grammar operations

SCL research by Alankar Sukhdev Singh Khara. Development-only; no RC6 release.

CERT33 native baseline: 2,670/3,983 including one negative-only rule. Initial typed evidence is 3,983/3,983 but does not establish native or normative completeness. The following four rules were absent from the CERT33 native evidence ledger.

| Rule | Native preconditions | Operation | Source | Implementation |
|---|---|---|---|---|
| 7.1.51 | kyac; nominal dhatu preparation; aSva/vfza in explicitly supplied maituna sense or kzIra/lavaRa in longing sense | realized asuK at a-final stem boundary, producing -as- before y | [Kāśikā](https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/7/7.1.51.htm) | angasya.rs |
| 7.1.57 | go + genitive plural Am; chandasi; explicit Rigvedic verse-final placement | optional nuT; keep accepted and declined variants | [Kāśikā](https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/7/7.1.57.htm) | angasya/subanta.rs |
| 7.4.38 | kyac; nominal dhatu preparation; deva or sumna; chandasi and Kāṭhaka Yajus | substitute final A, before ordinary 7.4.33 | [Kāśikā](https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/7/7.4.38.htm) | angasya.rs |
| 7.4.39 | kyac; nominal dhatu preparation; kavi, aDvara or pftanA; chandasi and Rigvedic rc | remove final vowel and mark no lengthening | [Kāśikā](https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/7/7.4.39.htm) | angasya.rs |

The linked online commentarial transcription is used for research verification. No source corpus text is redistributed here. Existing engine upstream attribution and license remain unchanged.

## Interfaces and limitations

`SclContext` is an additive Rust builder option propagated into the prakriya stack/config. It defaults to Unspecified, preserving legacy requests. The JSON runner accepts optional `scl_context` with the strings rgveda_verse_final, rgveda_rc, kathaka_yajus, atma_priti_maituna, atma_priti_lalasa. Invalid/incompatible combinations are rejected. Vedic contexts require chandasi explicitly; the runner restricts nominal and verbal contexts by derivation mode. The caller is responsible for establishing context. This is not an unrestricted context parser. The enum models one specialized context per request; co-occurring specialized contexts and unrestricted recursive scopes are not certified. The asuK operation is a bounded processed stem mutation, not a general augment framework. Native tracing uses the actual mutation; the CLI does not fabricate steps.

## Reproducibility

From rc6-native: `cargo test --locked -p scl-cert-runner --test cert34 -- --test-threads=1 --nocapture`. Tests include positive, lexical exclusion, sense mismatch, Vedic mode, register and optionality checks. Evidence is only credited for actual passing tests with emitted rule and term history, not for code presence. The preceding CERT33 native replay, RC5/RC6 and CERT24/25 regressions run in the same CI workflow. No claim of independent normative certification is made. 
