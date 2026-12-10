# RC5 validation and reproducibility

This documentation-only staging cycle preserves E4.46 implementation/test source bytes. The earlier E4.46 recorded 404 RC5 and 1,366 inherited RC4 regression methods, 116/116 transport diagnostic source preservation and replay, 100/100 pure-fallback prompt-byte equality and zero diagnostic authorization/execution. The 116 cases were authored/seeded inputs, not independent human semantic accuracy. The later 10-case component diagnostic is separately retained in the evidence ZIP if available; it also is targeted fixture evidence, not independent performance.

Fresh audit: 54 verbal derivations and 72 positive/negative premise recognition checks succeeded; direct boundary and marker probes established 20 individually emitted sūtra operation IDs. See `RULE_COUNTS.json` and separate raw audit record. The current packaging-cycle test and manifest results appear in `RELEASE_VERIFICATION_STATUS.json` and separate evidence ZIP. Fresh full RC5 regression ran against clean E4.46 source. The unmodified historical RC4 gate ran against the clean E4.46 extraction; original root metadata bytes are preserved for staging reconstruction. The wrapper checks all current manifest hashes, checks inherited RC4 hashes using the retained metadata, runs quickstart and native libraries, then full RC5 tests and the untouched RC4 gate in an isolated reconstruction. `--checks-only` performs integrity, metadata restoration validation and quickstart/native examples without rerunning the full suites.

```sh
python -m pip install -r requirements-rc5.txt
PYTHONTZPATH='' python -B verify_rc5.py --output ../rc5-verification
```

Use a new output directory outside the source tree. GitHub Actions uses the same pinned environment and wrapper. CI is newly authored, not remotely executed here. Local verification is not independent replication, a production security audit or a universal correctness proof. Actual external AI inference, scientific comparison and token measurements were not performed in this packaging cycle. No formal Lean proof run or independent Sanskrit scholarly validation was performed.
