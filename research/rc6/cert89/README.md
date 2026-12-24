# CERT89 — bridge identity and strict Vedic residual inventory

Parent CERT88 commit 4ce955a252d25d58682c0067627910380cce8df7.
GitHub run 51486197260 succeeded in both jobs; artifact 17727089518
SHA256 dff445baac60ae81af355b19ee0661ae1602f6669b46720ad47189907b1dfbad.
All 13 CERT88 controls passed. 210/220 raw exact (196 enabled, 14 forced),
6 enabled extra-only, 4 enabled nonderivations. Frozen evidence is included.
All 197 CERT87 accounting results remain unchanged.

## Source enum identity

The four nonderivations in 6.4.10 have a shared source-translation defect:
Rust Unadi::ati has label ati~, whereas Unadi::ati_ has label ati.
Lisp resolves the label before the variant name. CERT89 translates exactly
these distinct source enum identities without altering any required stem,
expected form, or original request. On the archived runner the corrected
unpinned mahat derivation and all four unpinned nominal cells succeeded;
this is a localization probe, not a pinned replay. Fresh CI reruns all 220
historical requests, all corrected requests, and verifies the six separate
helper projections. It rejects any historical raw drift or failure of the
four corrected pinned cases. Do not claim 214/220 corrected raw or 220/220
source-helper exact until independently verified in the new CI run.

## Inventory reconciliation

Recovered CERT24's 10,118-row bridge-fixture-results.json (digest pinned in
inventory.py) and the original Rust fixtures from CERT23-base.zip within
the CERT24 checkpoint. The old census reproduces all original coordinates.
Source function bodies are token-identical to current scanned bodies; line
coordinates shifted for 1,848 calls. Source test attributes are not equated.
Match by file/function/helper and within-group ordinal, require equal
multiplicities and cross-check all available expected forms.
The original 8,593 translations plus 24 CERT32, 448 CERT33, 197 CERT87 and
220 CERT88 yield 9,482/10,118 translated; 636 untranslated. The 67 CERT33
accent calls remain outside this denominator. This is expression coverage,
not proof of raw match or full grammatical coverage.

## Vedic strict residuals

The immutable CERT83 strict raw row ledger is 1,430/1,613 exact, with 183
nonmatches: present 82, aorist 61, perfect 40. The exact row ledger cross-links
existing alternative-analysis, preformed-stem proxy, source stem/nonfinite,
segment-hypothesis and encoding evidence. 182 rows have raw-surface
diagnostic evidence and 1 has a distinct encoding counterfactual. Neither
changes the strict score. No source target guided generation is introduced.
Next: root-to-stem derivation for the strict residuals (not preformed stems),
and bounded source helper expansion for the remaining 636 calls.
No new Pāṇinian or Alankar rule identifiers, no public release.

Run locally:
```
python research/rc6/cert89/inventory.py ORIGINAL_BRIDGE_JSON ORIGINAL_KASHIKA_DIR ARCHIVED_EVIDENCE_DIR /tmp/inventory.json
PYTHONPATH=. python -m unittest discover -s research/rc6/cert89 -p test_cert89.py -v
python research/rc6/cert89/replay.py --binary FRESH_RUNNER --output /tmp/cert89.json
```
