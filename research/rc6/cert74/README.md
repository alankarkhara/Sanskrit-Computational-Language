# CERT74 — Complete candidate routing for the fixed Rigveda leṬ corpus

Research continuation by Alankar Sukhdev Singh Khara. Local research only.
Parent checkpoint CERT73 SHA-256:
`b238b9fc7edc12f101ba3143d73a534cf6bdbddd50b3bbe27700e29d5024e15c`.
Parent source tree: `947fbf3db2bef0a4af0e5621e2454d0b192d10d9`.
No GitHub commit/push or release; public RC5 untouched.

## Claim and limits

All 1,613 original corpus records now have at least one native
derivation candidate AND non-empty native generated forms. This is
100% **finite-corpus candidate/output availability**, not 100% grammar
coverage, etymological accuracy, or exact surface derivation.

The additive Vedic-only test-harness extension routes the 50 CERT73 gaps
using exact lemma/root/prefix annotation tuples. It preserves the prior
index, does not use expected surface, person or number to select lexical
candidates, and cannot change RC5/RC6 runtime or execution authority.
No new Alankar declaration required. The 172-entry register and
3,983/3,983 initial Pāṇinian execution evidence remain unchanged.

The routes include: edition-root candidates, historically attested
Vedic roots outside the selected edition, secondary thematic stems,
typed sanādi (Ric, san, yaN/yaNluk) candidates, explicit upasarga, and
source-character-repair proposals. Synthetic upadeśa technical markers
and class assignments are inflection-model inputs, not newly attested
Dhātupāṭha entries. Particularly for the preformed denominative and
causative stems, exact inflection does not prove the underlying
derivation. Several hypotheses are based on corpus annotation itself,
not independently adjudicated lexical source evidence. The source
review register distinguishes these. No lexical routes are exposed as
production rules, no unrestricted lexical lookup is asserted.

The U+FFB1 token in kﾱp and cīkﾱpāti is not silently overwritten. An
explicitly scoped candidate based on kḷp is tested; the original raw
surface remains the exact-match comparator. The original three
kalpayāti rows match; the malformed aorist target remains an unmatched
raw row. Independent source collation may support a separate corrected
fixture in the future, but it must not replace the historical original.

## Results

| Source group | CERT73 exact | CERT74 exact | Total | CERT74 gaps | Exact mismatches |
|---|---:|---:|---:|---:|---:|
| Present |589|627|826|0|199|
| Aorist |255|256|605|0|349|
| Perfect |36|37|182|0|145|
| Combined |880|920|1613|0|693|

40 newly exact rows, ten newly derivation-testable mismatches. All 880
previous exact rows retained; all previous candidate sets retained.
All 1,613 rows produce nonempty outputs. Raw exact rate 57.04%;
candidate availability 100%. The three forced Vedic all-forms groups
still fail; the 47 historical Kāśikā fixture failures are unchanged.
Independent scholar review is reported by the project author but
new fixture-specific independent sign-off is not asserted here.

## Reproduce

From rc6-native, run `cargo test --locked -p scl-cert-runner --test vedic`
for focused unit tests. Build the binary with `--no-run`, then run twice:
`SCL_CERT_VEDIC_CERT73=1 SCL_CERT_VEDIC_ROW_AUDIT=/abs/before.jsonl`
and `SCL_CERT_VEDIC_ROW_AUDIT=/abs/after.jsonl SCL_CERT_VEDIC_NEW_TRACE=/abs/new-traces.jsonl`
with `--ignored --test-threads=1`. Use fresh paths each time.
Both forced commands return nonzero because exact gaps remain.
From repo root, run:
```
python -B research/rc6/cert74/verify_routes.py before.jsonl after.jsonl
python -B -m unittest discover -s research/rc6/cert74 -v
```
This gate rejects candidate removal, changed row identity, empty
derivations, absent exact-match evidence and extension outside CERT73
gaps. See row-result.json for exact per-row outcomes and scope.

Next research: source-typed Vedic derivations and annotation
adjudication for the 693 remaining mismatches, including root-system,
voice/pada, leṬ ending, reduplication, vowel-grade and source encoding.
Do not infer comprehensive Sanskrit grammar or unrestricted prose
conversion from finite corpus candidate routing.

Fresh local regressions: RC5 419/419; RC6 491/491; supplemental native
1320/1320; enabled Kāśikā 2210/2210; historical forced 2244/2291
(47 failures retained); Vedic native focused 3/3 (three forced groups
ignored in enabled run); CERT74 ledger 6/6. Fresh CERT73 controlled
replay reproduces all 1,613 row statuses and candidate sets from the
saved checkpoint. Native source rebuilt locally. GitHub not accessed.
