# CERT85 — native historical stem inflection and generated-documentation repair
Research owner: Alankar Sukhdev Singh Khara. Development only.

CERT84 CI compiled its native engine and passed 419 RC5 candidate regressions.
Two RC6 checks failed because the module map and generated API inventory were
not refreshed after adding historical inflection and gate modules. CERT85
regenerates both without changing their regression assertions.

The separate opt-in native runner mode `historical_inflection` executes eleven
bounded finite profiles and three nonfinite endings from explicit preselected
SLP1 stems. It implements stem-mode coalescence, primary/secondary and
metrical endings, explicit prefix boundary alternatives and terminal s/visarga
policies. The generated suffix table derives solely from existing CERT82/83
profile contracts, not corpus target spellings. It must reproduce its generator.

Example:
```json
{"mode":"historical_inflection","chandasi":true,"frame":{"kind":"finite","stem":"paca","stem_kind":"thematic","person":3,"number":1,"voice":"active","profile":"subjunctive","terminal_s":"both"}}
```

Each result is a historical hypothesis, not a new normative Paninian history,
a lexical derivation, an adjudicated source correction, or execution authority.
Unexpected fields, invalid spelling, wrong profile, unsupported cell or
incompatible modes are not silently defaulted. Standard native operations and
the exact RC5 interfaces remain unchanged.

The public parity harness verifies complete native variant lists and status
against existing productive Python contracts on new stems and all supported
cells, including negative requests. The private retained request harness
separately replays the existing CERT82/83 hypotheses without sending source
target spellings to the runner. The corpus denominator, historical expected
forms and strict native score (1430/1613) are unchanged until independently
adjudicated root-to-stem execution permits a revised score. No new Alankar
rule is asserted: this implements existing historical research operations.

Local compiler unavailable; native execution is validated by fresh GitHub CI.
Use `python research/rc6/cert85/parity.py --binary rc6-native/target/debug/scl-cert-runner`.
Add `--private-audit` for each retained CERT82/83 JSONL audit in the private archive.
