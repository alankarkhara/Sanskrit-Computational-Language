# RC5 private research development snapshot — E2.7b, E2.10 and E2.11

Start with `E210_E211_PROTOCOL.md` and `E210_E211_RULE_CATALOG.md`. Earlier README, rule catalogs and all previous experimental files are preserved verbatim.

New modules: `e210_morphology.py`, `e210_minimal.py`, `e210_benchmark.py`, `e211_wire.py`, `e211_pipeline.py`, `e211_audit.py`, `test_e210_e211.py`.

Results: `e210_results.json`, `e211_local_results.json`, `e211_audit.json`, `e211_audit_768.csv`, fresh test logs and `e210_e211_compatibility.json`. The complete original E2.6 evidence copies and preceding development results remain included.

Run with Python 3.12/3.13 and original pinned RC4 requirements. See the protocol for exact commands and the companion Colab notebook for optional actual inference. No model inference in local results. This is not a published or certified RC5 release. The original release gates and independent evaluation remain outstanding.
