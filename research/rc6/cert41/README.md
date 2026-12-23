# SCL RC6 CERT41 — native contextual integration and corpus recovery
Creator: Alankar Sukhdev Singh Khara. Private cumulative research checkpoint.
Based on CERT40, not RC4 or RC5. The exact prior archive is included.

## Restore and reproduce
Verify SHA256SUMS, then run `python restore.py` in a clean directory with
at least 4 GB free. The script recursively restores the cumulative base and
applies the overlay; a complete restore was executed and all 12 overlay
files compared byte-for-byte. See `evidence/restore-verification.txt`.
Run Python tests in the restored Python project with pinned RC6 dependencies
and the native binary built from the restored Rust project. The GitHub
development workflow provides the exact regression commands.
The ledger remains from CERT40; `audit41.py` generates a review queue using
the source edition, ledger and archived discrepancy inventory.
## Work and limitations
- Native finite tense and modality composition preserves alternatives,
  contributing rule identifiers and missing premises, without falling back
  to Python licensing after selecting native.
- Explicit lexical derivation contexts for 8.2.58–60 (vitta, bhitta, ṛṇa).
  These are bounded kta stems, not unrestricted context-free exceptions.
- Three Vedic corpus TSVs restored under their separate attribution and
  license: 1,613 forms. Fresh diagnostic baseline: 823/1,502 testable match,
  679 mismatches, 111 matcher gaps. No unadjudicated mismatch is claimed fixed.
- All 62 prior forced Kāśikā cases inventoried, in 60 unique rules.
- Native initial rule-ID evidence unchanged at 3,983/3,983. Zero fully
  independently certified rules are recorded in the ledger. The normative
  queue tracks all 3,983, and does not purport to provide a complete normative
  specification. New SCL composition policies are separately registered.
- Unrestricted sentence/paragraph/workflow analysis, clarification and
  authorization, complete source adjudication, native translation bridge,
  and real-world validation remain release gates. No release was published.
## Branch
Development only: `development/rc6-cert23`.
Initial code: `ada1e158323940d845daa799c7ec5f91b45aebe3`.
Compatibility correction: `dbc3f807ea9b510055d56329e732f4b44e0af7b7`.
The original CERT23 through CERT40 commits are ancestors. Main and the public
RC5 release were not changed.

## Fresh verification
Both jobs in [run 51213280231](https://github.com/alankarkhara/Sanskrit-Computational-Language/actions/runs/51213280231) passed at the corrected code commit.
- RC5 candidate 419/419; RC6 287/287 (9/9 CERT41); RC5 immutable public verification job passed.
- CERT6–23 532/532 enabled; CERT24–25 47/47; CERT34–40 36/36 groups; CERT40 paired diagnostics 531/531.
- Supplemental grammar 1,320/1,320 enabled; Kāśikā 2,133/2,133 enabled.
- Forced Kāśikā 2,149/2,211, identical 62 outstanding cases; Vedic diagnostic three groups fail full-match assertions (823/1,502 testable forms match).
- The first CI run exposed an inherited temporal bridge regression, corrected without weakening the existing regression. Both CI runs archived as extracts; no fixture changed.
- Local standalone RC5 run had three errors under the unpinned local environment (416/419); the pinned GitHub workflow passed all 419. Local native binary and vidyut package unavailable; actual native tests ran on CI.
