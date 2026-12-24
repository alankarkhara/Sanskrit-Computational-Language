# CERT83 — final residual-case accounting, competing analyses and source encoding
Research owner: Alankar Sukhdev Singh Khara. Parent CERT82. Local development checkpoint.

## Scope and implementation

An opt-in Python research implementation, `rc6/vedic_inflection83.py`, adds
three bounded inflection profiles: weak consonant-stem middle third plural,
perfect active dual, and thematic metrical imperative. Prefix realization
is explicit: direct concatenation, sam before consonant with anusvāra as a
candidate, and ud before n with assimilation as a candidate. Orthographic
terminal-s alternatives follow inflection. Prefix selection, preselected
stem, voice and cell are inputs, not inferred from the expected output.
Existing CERT82 behavior is retained outside these profiles.

The CERT83 replay exercises all 21 residual source records. Nineteen give
a form through source-associated historical-stem hypotheses. One gives
the original form vayam through the existing native nominative plural
asmad route (a competing nominal interpretation, not a finite verb).
The final case preserves the raw cīkﾱpāti with U+FFB1, HALFWIDTH HANGUL
LETTER MIEUM. The externally attested cīkḷpāti is tested separately
using a preselected cīkḷpa stem and a thematic ending; it is not a raw
match and no source correction has been approved.

Competing analyses (e.g. aorist vs present or finite vs nominal)
are explicitly hypotheses. Source references justify investigation,
not necessarily the precise proposed stem segmentation or grammatical
category. This is an in-sample diagnostic designed around known failures,
not independent adjudication or an unrestricted Sanskrit grammar test.
No corpus row, expected strict output, or previous candidate is edited.
No new Alankar rule or runtime facade change; new profiles are research
functions, not separately certified normative Pāṇinian rules.

## Measured results

| Metric | CERT82 | CERT83 |
|---|---:|---:|
| Strict native raw matches | 1430/1613 | 1430/1613 |
| Combined raw diagnostic | 1592/1613 | 1612/1613 |
| Case accounting including distinct encoding counterfactual | 1592/1613 | 1613/1613 |
| Raw diagnostic nonmatches | 21 | 1 |
| Strict nonmatches | 183 | 183 |

34/34 new tests; 39/39 CERT82 tests rerun, parent replay byte-identical.
All 1613 raw and 81 alternate native dictionaries independently rerun
against retained compiled executables and identical to CERT82. Native
focused Vedic 10/10, supplemental 1320/1320, enabled Kāśikā 2210/2210,
forced raw Kāśikā 2244/2291; all three forced Vedic aggregates still fail.
The last native build was inherited; no new compilation. RC5 419/419,
RC6 491/491, source-scoped Kāśikā 2291/2291, and initial Pāṇinian execution
evidence 3983/3983 are inherited results, not fresh test runs.
No new independent scholarly approvals claimed. Release remains blocked.

## Sources consulted

- Kümmel, Vedische Verbliste, entries sidh, man, ruj, pruṣ, dhṛṣ, grabh,
  nind, bṛh/barh, viṣ, hvar/hvṛ, yu:
  https://www.gw.uni-jena.de/phifakmedia/5330/kuemmel-vved.pdf
- Whitney, Sanskrit Grammar, chapters VIII–X, verb endings and stem classes:
  https://en.wikisource.org/wiki/Sanskrit_Grammar_(Whitney)/Chapter_VIII
  https://en.wikisource.org/wiki/Sanskrit_Grammar_(Whitney)/Chapter_IX
  https://en.wikisource.org/wiki/Sanskrit_Grammar_(Whitney)/Chapter_X
- Macdonell, Vedic Grammar for Students, Vedic form and metrical morphology:
  https://www.wilbourhall.org/pdfs/macdonell/vedicgrammarfor00macduoft.pdf
- Sāyaṇa, R̥gveda commentary on 10.27.9 (vayam), 3.30.5 (gṛbh),
  1.181.1 (dual), 10.77.1, 7.98.4, 1.131.4:
  https://indike.org/pramana/in.veda.samhita.rg%21sayana.10.27
  https://indike.org/pramana/in.veda.samhita.rg%21sayana.3.30
  https://indike.org/pramana/in.veda.samhita.rg%21sayana.1.181
  https://indike.org/pramana/in.veda.samhita.rg%21sayana.10.77
  https://indike.org/pramana/in.veda.samhita.rg%21sayana.7.98
  https://indike.org/pramana/in.veda.samhita.rg%21sayana.1.131
- R̥gveda padapāṭha, 10.157.2 (cīkḷpāti), 10.74.4 (titṛtsān):
  https://indike.org/pramana/in.veda.samhita.rg%21padapatha.10.157
  https://indike.org/pramana/in.veda.samhita.rg%21padapatha.10.74

## Replay from archive root on a compatible Linux host

```bash
chmod +x evidence/bin/scl-cert-runner
export CERT83_RAW=evidence/cert83-native-raw.jsonl
export CERT83_ALT=evidence/cert83-native-alt.jsonl
export CERT83_PROXY=evidence/cert81-proxy.jsonl
export CERT83_PREVIOUS=evidence/cert82-audit.jsonl
export CERT83_BINARY=evidence/bin/scl-cert-runner
python SCL-CERT83/research/rc6/cert83/audit.py \
  "$CERT83_RAW" "$CERT83_ALT" "$CERT83_PROXY" "$CERT83_PREVIOUS" \
  "$CERT83_BINARY" /tmp/cert83-replay.jsonl
cmp evidence/cert83-audit.jsonl /tmp/cert83-replay.jsonl
python SCL-CERT83/research/rc6/cert83/test_inflection.py -v
```

See `GITHUB-HANDOFF.md` for the next development/release separation.
