# CERT75 — Source-scoped Vedic subjunctive morphology

Research continuation by Alankar Sukhdev Singh Khara. Parent CERT74 archive SHA-256:
4964a669f640895d8bd4a72d953f92827399f952d21555a8682f32a952538a59.
Local only; no GitHub operations or release.

| Stem | CERT74 exact | CERT75 exact | Total | Residual |
|---|---:|---:|---:|---:|
| Present | 627 | 641 | 826 | 185 |
| Aorist | 256 | 385 | 605 | 220 |
| Perfect | 37 | 83 | 182 | 99 |
| Total | 920 | 1109 | 1613 | 504 |

Candidate and nonempty native output availability: 1613/1613. The union of the
unchanged default path and opt-in research profile retains every prior native
output, every prior exact candidate, and all raw source rows. 189 additional
exact surface candidates, not independently adjudicated interpretations.
All three forced Vedic groups still fail the original all-forms assertions.

## Implementation and scope

These are historical Sanskrit research variants, not additional Pāṇinian
sūtras or new Alankar semantic policy declarations. No Alankar register entries
added; no normative certification status promoted. The initial Pāṇinian
evidence baseline is unchanged (3983/3983). The profile is Rust-only,
explicitly requires chandasi + leṬ, and is not exposed by the bridge.

| Research identifier | Implementation | Evidence dependency | Formal scope / limitations |
|---|---|---|---|
| VED75-01 | angasya.rs: try_sic_vrddhi | Whitney §893–894 | Actual non-Luk sic with no iṭ, non-Nit, aorist leṬ and no FlagAtLopa: replace final ik vowel by guṇa, exclude documented pṛ/dṛś 2sg middle zero-grade cells; no independent claim about all later exceptions. |
| VED75-02 | tin_pratyaya.rs | Aṣṭādhyāyī 3.4.94; Whitney §560e | Optional alternate aṭ/āṭ in the opt-in leṬ profile outside sip-vikaraṇa. Existing native sandhi remains. Alternatives are not independently licensed for every root and cell. |
| VED75-03 | tin_pratyaya.rs | Whitney §561–562 | Optional secondary 3pl middle ending e→a before native ending realization; only matching person, number, voice. |
| VED75-04 | it_agama.rs | Whitney §893 | Non-iṭ actual sic path for yam, nam, man, stu, rā, prior to default rules 7.2.72–73. Not a general change to iṭ or to indicative forms. |
| VED75-05 | angasya/guna_vrddhi.rs | Whitney §§809–811 | Optional strong grade for reduplicated perfect leṬ root with short ik upadhā where 7.3.87 would otherwise block; exclude locked, marked-apavāda and knit paths. Weak grade retained. |

Source: William Dwight Whitney, *Sanskrit Grammar*, ch. VIII §§558–563,
ch. X §§809–815, ch. XI §§893–894:
- https://en.wikisource.org/wiki/Sanskrit_Grammar_(Whitney)/Chapter_VIII
- https://en.wikisource.org/wiki/Sanskrit_Grammar_(Whitney)/Chapter_X
- https://en.wikisource.org/wiki/Sanskrit_Grammar_(Whitney)/Chapter_XI

Historical Rule::Anyatra trace labels are distinct from Aṣṭādhyāyī
citations. Full traces, fixed-row audits, gate tests and source delta
are in the cumulative archive. The gate checks identical source rows,
lexical candidate identity, complete output preservation, and attribution.

## Unresolved

The largest residual groups include aorist man (21), pṛ (21), yam (20),
riṣ (16), śru (13); perfect cit (17), pyā (16), prath (10).
The source also distinguishes some imperative forms (e.g. jujoṣatam,
Whitney §814) from true subjunctives; these must not be relabelled or
forced by changing the historical expected value. Exact coverage alone
does not establish correct morphological analysis, source annotation,
accent, voice or normative validity. Other open tasks: forced Kāśikā,
bridge gaps, independent documentation of the reported scholar review,
unrestricted prose and workflow gates, comparative workplace and 1000
data-point validation. No release gate waived.
