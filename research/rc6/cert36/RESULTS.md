# SCL RC6 CERT36 — native sentence repetition and morphophonological integration
Private cumulative research checkpoint — Alankar Sukhdev Singh Khara.
Development branch: development/rc6-cert23. Public RC5 and main unchanged; RC6 unreleased.

## Verified results
CERT35 baseline: 2,698/3,983 distinct native rule IDs.
CERT36: 2,723/3,983 = 68.3656%. +25 distinct IDs. 1,260 remaining. 66 further IDs to 70%.
Chapter 6: 517/736 (+11), Chapter 8: 194/369 (+14). Chapter 5 and Chapter 7 retain complete rule-ID initial native evidence. Initial bounded typed coverage remains 3,983/3,983. Independent normative certification is not established.

### Fresh verification
Final code commit: 8b7b48512dda28a56b1ef28e1e3fde83f72ab20.
Final CI: https://github.com/alankarkhara/Sanskrit-Computational-Language/actions/runs/51184549960 — both jobs succeeded.
RC5 419/419; RC6 272/272 (includes 7 new Python bridge tests); CERT24 22/22; CERT25 25/25; CERT34 4/4; CERT35 5/5 groups (29/33 diagnostic probes, unchanged); CERT36 4/4 groups, 35/35 diagnostic probes. CERT6–23 532/532 enabled (10 ignored); supplemental 1320/1320 enabled (37 ignored); Kāśikā enabled 2133/2133 (78 ignored). Forced Kāśikā: 2149 passed, 62 failed out of 2211; exact failure identifiers unchanged relative to CERT23. Forced Vedic suite failed to compile because the three external corpus TSVs are not present in the GitHub checkout; no fresh Vedic pass/fail statistics. The historical audit counted 27,927 comparison records (including overlapping runs), 27,865 exact; five additional historical witnesses corroborated already-counted CERT36 IDs, not additional gains. CERT33 replay: 515 eligible comparisons, 506 unique requests; its independent ledger starts from CERT32 and is not added again.

### Remaining limitations
The old CERT35 causative hlAd probe still fails; CERT36 verifies rule 6.4.95 for the noncausative root + kta/ktavatu, not the earlier causative request. The other three CERT35 diagnostic failures remain. Native sentence repetition requires a supplied semantic context and first-pada scope; it is not an unrestricted sentence analyzer. Recitation contexts handle one explicit token and first eligible unaspirated site; no claim of full accent or phonetic school implementation. Optional variants are preserved, not interpreted as permissions to execute. No automatic semantic interpretation, broader normative certification, complete sentence/paragraph/workflow rule register, or new real-world benchmark claim.

### Provenance
Code commits: 28ea2563077caf1529cc33199cd4a165dc070c55 (first clean batch); 0e2e17208229826aed7539492c0ea6693e70db5a (contextual dependencies, failed build); d2360cd9079fdd4ad0cf905a19576882b0a8c5a2 (compiled, one malformed new test request); 8b7b48512dda28a56b1ef28e1e3fde83f72ab20 (final passing code). Intermediate failures are retained; they receive no final credit independently. Sources, code paths, rule scope, test evidence and limitations are listed in the native rule register and IMPLEMENTATION.md. Existing corpus data and licensing retained in the private base; no Vedic TSVs newly published.

### Restore and reproduce
Extract in a fresh workspace with ample free disk. Run python restore.py. CERT35 base is retained byte-for-byte. Recursive restoration not freshly completed due storage constraints; archive and member hashes verified. The actual native compiler and test runner were executed in CI. Reconcile the ledger using:
python verify_ledger.py <CERT35-ledger.csv> evidence/all-final-witnesses.json evidence
Reconciliation adds distinct verified rule IDs only, including contextual prohibitions and actual execution of previously untraced operations. It does not generate derivations or certify normative completeness. The evidence folder includes the intermediate and final logs, exact rule ledger, remaining IDs, witnesses and test jobs.
