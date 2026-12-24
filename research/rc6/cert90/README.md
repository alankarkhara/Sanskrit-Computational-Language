# CERT90 — closed bridge expansion and Vedic root-candidate census

Parent CERT89 8dfc4141b3362561490530e92a225b468f2ea7ee; GitHub run
51490139461 completed successfully in both jobs. Its fresh native replay
established 214/220 corrected raw matches and 220/220 under the documented
source-helper comparison. The original CERT88 raw score 210/220 remains
historical evidence. CERT87 155/197 raw and 197/197 source-scoped remain distinct.

## Bridge expansion

The pinned source census now partitions the CERT89 residual 636 into 320
closed, source-bound request plans (293 enabled, 27 ignored) and 316 remaining
untranslated identities with explicit reasons. This yields 9,802/10,118
source calls with plans (96.88%); this is not a native correctness score.
The 67 separate accent calls remain outside that denominator. Added scoped
constructors for root sanādi replacement, literal semantic options, explicit
Krt imports, restricted closures, compound options and directly stated
negative taddhita assertions. No expected surface is used to choose an input.

An archived executable, SHA256
e7a8e3a24981e747a56495b1ab246e4bbac05df18cb93cfed8caa8d524db53bb,
was used for local diagnostic replay. It predates CERT88; the results are
not fresh CI or evidence that the latest source was compiled. Results:
298 exact (including 280 enabled), 12 extra-only (11 enabled), 6 different,
2 missing-only (all eight ignored), and 2 unsupported (both enabled).
The latter are source Subanta::new constructions with an indeclinable
ktvA kṛdanta inside a tatpuruṣa. The bridge refuses this typed combination;
do not substitute an avyaya constructor and call that exact equivalence.
These two plans are not executable with the archived interface.
The sandhi comparison uses the historical compact surface convention
(removes spaces); it is not a whitespace-sensitive comparison. Three
ignored 8.3.6 assertions specify identical inputs pum + putraH but different
expected second words. They are recorded as nonmatches, not repaired using
their expected targets. Fresh CI reproduces the source census and records
raw classifications independently.

## Strict Vedic residuals

Historical strict matching remains 1,430/1,613, not 100%. The pinned raw
baseline identifies 183 nonmatches (82 present, 61 aorist, 40 perfect),
397 root-candidate occurrences and 184 distinct archived candidate
descriptions. This is a search-space census, not a derivation solution.
The row ledger preserves exact corpus identity and original status; the
remaining routes retain their original lemma, person, number and source
candidate lists. The new CI audit captures the full raw outputs from the
existing ignored native corpus tests and compares fresh row identities,
status transitions and changes to residual root-candidate lists. The
historical denominator and scores remain immutable; a changed result
requires separate grammatical adjudication. The 182 diagnostic alternative
matches and one encoding counterfactual are not strict promotions.
No new grammar-rule identifiers or public release.

## Reproduction

```
PYTHONPATH=. python -B -m unittest discover -s research/rc6/cert90 -p test_cert90.py -v
python -B research/rc6/cert90/replay90.py --binary NATIVE_RUNNER --output /tmp/cert90.json
python -B research/rc6/cert90/vedic90.py freeze ARCHIVED_CERT83_RAW_JSONL /tmp/vedic-baseline.json
python -B research/rc6/cert90/vedic90.py compare FRESH_VEDIC_RAW_JSONL /tmp/vedic-compare.json
```

Next: address the native indeclinable subanta constructor gap, scope and
translate the 316 remaining identities, then separately derive the residual
Vedic root-to-stem constructions with source-conditioned profiles and
negative controls. No release authorization is inferred from these audits.
