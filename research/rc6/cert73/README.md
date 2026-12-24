# CERT73 — Vedic lexical routing and exact-match audit

Research continuation by Alankar Sukhdev Singh Khara; not a release.
Parent CERT72 source tree 6d04d1936207cbec95bd1ef95435f5b20f7f7e06;
last deployed commit 9e79fafd20e798edfe4c14d3c01cb4bb1234260f.

## Implementation and evidence

The native corpus harness now adds edition-bound candidate routes (exact
Dhatupatha entry ID plus upadeśa), and fills missing index keys with the
native engine's bare-root derivations. The latter realizes e.g. 7.1.58
(nuM) without guessing from expected forms. All native outputs continue
to be compared with the original immutable surface annotation. No
candidate is itself an exact derivation, and no corpus fixture is altered.
This is a diagnostic matcher extension, not a new Alankar rule or a change
to execution authorization. The native grammar engine and RC5/RC6 runtime
are unchanged. The 172-entry Alankar register and initial 3,983/3,983
Pāṇinian evidence baseline are preserved.

Lexical crosswalk sources (candidate-level, not independent certification):
* pyā: Whitney, Sanskrit Grammar, ch. X §§785–786 (pyā perfect stem);
  Monier-Williams pyai/pyāy, https://sanskritdictionary.com/?q=pyai .
  Candidate IDs 01.0561 and 01.1119, not a claim of universal equivalence.
* tṛ/tṝ and trā/trai: https://sanskritdictionary.com/?q=tr .
  IDs 01.1124 and 01.1120; no global vocalic length collapse.
* pracch/prach: https://sanskritdictionary.com/?q=pracch and
  https://sanskritdictionary.com/?q=prach ; 06.0149.
* vraśc/vrasc: https://sanskritdictionary.com/?q=vrasc ; 06.0012.
* dabh/danbh: Apte, https://kosha.sanskrit.today/word/sa/दभ् ; 05.0026.
* svaj/svañj: Monier-Williams,
  https://sanskrit.uohyd.ac.in/SKT/MW/309.html ; 01.1131.
* bhṛjj/bhrajj: Monier-Williams,
  https://sanskrit.uohyd.ac.in/SKT/MW/190.html ; 06.0004.
* 7.1.58 text and commentary: https://sanskritdictionary.com/panini/7-1-58 .

Whitney ch. IX distinguishes dīdī and dīdhī as Vedic stems; do not
equate them blindly (https://en.wikisource.org/wiki/Sanskrit_Grammar_(Whitney)/Chapter_IX).
The corpus token kﾱp is held rather than silently repaired. Other
unresolved lexical, sanādi and denominative annotations require evidence.

## Native row-by-row closure

Same 1,613 source records:
| Stem | Prior exact | Current exact | Prior gaps | Current gaps |
|---|---:|---:|---:|---:|
| Present |578|589|62|42|
| Aorist |247|255|14|3|
| Perfect |36|36|22|5|
| Total |861|880|98|50|

48 gaps routed: 19 exact, 29 remain mismatches. No baseline candidate
removed; no previously exact match lost. Remaining 683 mismatches and
50 gaps make all three forced full-match group assertions still fail.
The fixed-denominator exact rate rises from 53.38% to 54.56%.
Do not confuse it with candidate coverage (1,563/1,613 = 96.90%).
Retained historical 47 bounded adjudications are not independent fixture
sign-offs. This checkpoint adds no independent scholar review records.

## Reproduction

From rc6-native, build the native `vedic` test (offline when dependencies
are cached); run the same test binary twice using
`SCL_CERT_VEDIC_ROW_AUDIT=/absolute/before.jsonl SCL_CERT_VEDIC_BASELINE=1`
and `SCL_CERT_VEDIC_ROW_AUDIT=/absolute/after.jsonl`, respectively, with
`--ignored --test-threads=1`. Use fresh output paths. Both commands
will return nonzero until every corpus row matches. Then:
```
python research/rc6/cert73/compare_rows.py before.jsonl after.jsonl
python -B -m unittest discover -s research/rc6/cert73 -v
```
The positive and negative matcher tests run without --ignored. The
comparison rejects changed denominators, removed candidates and exact
regressions. This is a local research checkpoint; no GitHub interaction.
