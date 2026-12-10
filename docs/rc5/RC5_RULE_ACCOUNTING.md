# Pāṇinian and original SCL rule accounting

## Reproducible source inventory

`PANINIAN_RULE_REGISTER.csv` has one row per distinct literal identifier found by the documented regex in Python/native source and selected grammar/morphology JSON registries in `grammar/`, `morphology/`, `core080/`, `language/`, and `rc5/`. Python test files and general experiment JSON results are excluded. Ranges written only as an abbreviation are not expanded. Source locations are file and line references within this snapshot; the generator is `tools/generate_rc5_registers.py`. Source scan is not an external textual or philological census.

| Classification | Count | Interpretation |
|---|---:|---|
| Bounded direct operations | 20 | Individually observed trace/boundary operation IDs in the fresh direct probes |
| Joint bounded operation attributions | 4 | 1.3.8 (combined śap marking), 8.4.1/2/37 (bounded suffix nasal profile and final blocking); not independently general rules |
| Bounded grammatical constraint profiles | 8 | Local person, accompaniment/exclusion and typed compound constraints; no comprehensive classical implementation |
| Structured-premise recognizers | 36 | Explicit registry input features; recognize stated premises, not infer them |
| Definition/local frame witnesses | 6 | Kāraka definitions used as source witnesses for local role frames |
| Other bounded review witnesses | 34 | Source-linked finite grammatical interpretation profiles; not independent transformation implementations |
| Context/dependency/exclusion | 11 | Contextual references, inherited preconditions or explicitly unsupported cases |
| Total | 119 | Mutually exclusive classification in this register |

The 20 directly exercised IDs are `1.3.3`, `1.3.9`, `3.1.68`, `3.2.123`, `3.4.78`, `6.1.73`, `6.1.77`, `6.1.78`, `6.1.87`, `6.1.88`, `6.1.97`, `6.1.101`, `7.1.3`, `7.3.77`, `7.3.84`, `7.3.101`, `8.2.39`, `8.2.66`, `8.3.15`, `8.4.40`. This is a directly tested minimum of bounded operations, not an exhaustive count of every executable grammatical constraint. The audit verified 54 six-root/nine-cell finite derivations and 72 positive/negative premise checks, plus four vowel boundary operations, two consonant boundary operations and the tiP marker probe. Associated test module entries are evidence pointers, not a claim that each reference was individually tested by every module. The 119 classifications are conservative source-audit assignments, subject to Sanskrit scholarly review. Some source-linked witnesses are used in executable finite profiles, but the witness itself is not claimed as a full sūtra implementation.

## Original SCL policy inventory

`SCL_RULE_REGISTER.csv` contains 128 rows: 45 native function declarations (16 in `language/rc3_rules.scl`, 29 in `language/rc4_rules.scl`), 40 distinct historical literal named policy entries from RC5 rule catalogues, 37 newly indexed architectural policy groups and 6 assurance policy groups. Fifteen original RC3 named operational rules are aliases of functions in the same row. `same_referent` is an additional RC3 predicate. Grouped identifiers are not expanded into inflated independent counts. New identifiers denote existing code profiles and are documentation IDs, not newly implemented native declarations or proofs. The E4.44 `INT-*` integration labels in `rc5/integration_docs/LANGUAGE_RULES.md` overlap these later groups; they are retained as historical aliases, not counted again. Total distinct independent computational language rules is not established by summing these heterogeneous rows. The original source bodies and profile protocols govern their meaning.

## Reproduction

Run from a clean extracted release with the pinned dependencies:

```sh
PYTHONTZPATH='' python -B tools/generate_rc5_registers.py --evidence ../rc5-grammar-audit
python -B core080_cli.py language/rc3_rules.scl
python -B core080_cli.py language/rc4_rules.scl
```

The generator re-executes the direct grammar probes and writes the three register/count artifacts. It is for an audit copy: regeneration can change manifest-listed documentation if source or classifier is edited. Verify integrity before regeneration. `RULE_COUNTS.json` is the authoritative numeric accounting of this audited snapshot. No independent Sanskrit scholarly validation was performed.
