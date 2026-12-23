# SCL RC6 CERT40 — native Pāṇinian context grammar
Cumulative private research checkpoint, continuing CERT39. Creator: Alankar Sukhdev Singh Khara.

## Restoration and verification
This archive includes the exact prior CERT39 checkpoint; the overlay contains the new native Rust engine, explicit clause analyzer entry point, CI configuration, profiles and tests. Verify the checksum manifest and invoke `python restore.py` in a clean, sufficiently large directory. The restored Rust source tree and Python project are printed by the script. The reference fixtures come from earlier developer-designed diagnostics and are archived under raw/. Reproduce the exported profiles by using the restored Python project on PYTHONPATH with `python generate_profile.py <runner-root> raw`. The native binary never reads those diagnostic files when selecting rules.

## Research limitations
"Native evidence" counts identifiers with bounded positive/negative derivation or contextual operation evidence, not every permitted or prohibited realization. A native operation is not full normative certification, unrestricted Sanskrit understanding, or workflow authorization. This release candidate remains private research development; the public RC5 release and main branch were not changed. All earlier forced diagnostic failures and corpus dependencies are tracked separately.

## Final verified results
Fresh code commit `f111b54eb67bce165e5301d5be26b3e2609dc71c`.
[CI run 51210384080](https://github.com/alankarkhara/Sanskrit-Computational-Language/actions/runs/51210384080): both jobs succeeded.

- Native evidence: 3,983/3,983 (100%), +374 IDs, zero IDs lacking initial native evidence.
- CERT40: 531/531 paired diagnostics, 396 distinct IDs (22 already covered), 78 operation domains; 3/3 Rust test groups.
- RC5: 419/419; RC6: 278/278; CERT24–25: 47/47; CERT34–39: 33/33 enabled groups (CERT39 418/418 pairs); CERT6–23: 532/532 enabled; supplemental 1,320/1,320 enabled; Kāśikā 2,133/2,133 enabled.
- Forced Kāśikā 2,149/2,211; 62 failures, same exact identifiers as CERT39. Three Vedic TSVs still missing, no fresh full Vedic result.
- Historical audit 27,927 overlaps, 27,865 exact. Native bridge translation residual remains separate.
- Earlier build failed four full-parity pairs in genitive compound exception 2.2.17; corrected scope interaction and reran all tests. Interim evidence retained separately. No complete normative certification claim.
