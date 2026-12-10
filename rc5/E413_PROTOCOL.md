# E4.13 P5.3 native grammatical event integration
Private additive research profile, review only. One labeled IAST clause per line, compiled with G5.2. Uses explicit entity registry, predicate role signatures, and separately declared links, guards and deadline metadata. Links constrain existing grammatical readings by exact identity/version, never overwrite roles. Singular nominal readings only; unsupported readings (including address/participant extensions or unmapped role signatures) cause a hold, not silent removal. Full grammar/source retained in events. No automatic pronoun or cross-sentence identity resolution, no inferred deadlines or causal relations. Present statements are not event receipts or directives. No new Paninian sutras claimed. Predicate mappings are finite and only give/read exercised end-to-end; other mapped roots require supported inherited grammar and registry signatures. Typed registry correctness and source authenticity assumed; fictional test keys. Guards depend on earlier event digests, and permissions never confer authority in this profile.

Seven new regression methods; combined E4.10–E4.13 30 passed. Six nominal permutations, linked/unlinked version ambiguity, 27 permission/completion/clock combinations, replay and tamper controls, modifier integration and candidate cap. Benchmark: five sizes (2,4,8,16,32), 27 states each, three arms, 405 exact signed replays. Full named JSON includes grammar records; recipe uses source and shared replay engine. Both recipe formats identical. Count full canonical input context per state, excluding network framing, retries, initial profile/key provisioning. 135 cached vs fresh comparisons; one initial derivation per size plus 27 dynamic states, no rederivation. These are node counts not CPU time. Synthetic repeated read sequences, no independent holdout or actual model calls. No independent JSON solver or full release gate run in this cycle.

Reproduce with pinned RC4 dependencies (tzdata 2026.6):
```
python -B -m unittest rc5.test_e413_native -v
python -B -m unittest rc5.test_e410_graph rc5.test_e411_paragraph rc5.test_e412_events rc5.test_e413_native -q
python -B -m rc5.e413_benchmark
```
