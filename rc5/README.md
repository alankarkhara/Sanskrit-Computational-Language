# RC5 development snapshot — NOT release certified
Original RC4 files remain unchanged. Local branch rc5-development is based on an archive import, not the upstream Git commit history. RC4 is the compatibility path; no integration into its parser or execution engine has been completed.

Run `python -B -m unittest rc5.test_rc5 -v` and `python -B -m rc5.score rc5/pilot_cases.json rc5/pilot_observations.json` from the package root. With the official pinned tzdata 2026.6 installed, run `python -B verify_rc4.py --output ../rc4-verification` using a new output directory. The full gate timed out after 200 seconds in this environment. Prior RC4 regression log records 1366 tests OK; RC5 inherited replay not rerun in this build.

New SCL policy prototypes (not Pāṇinian rules): RC5-CL-1 bind confirmed answer to named verified dependency digests; RC5-CL-2 invalidate on change or missing evidence; RC5-CL-3 unrelated changes do not invalidate; RC5-CL-4 clarification never grants authority. The caller must supply trusted evidence and complete dependency selection; authenticity and parser integration are open. Run identity must remain stable across agents. The original Pāṇinian catalog is unchanged.

Pilot: zero consented cases, zero reviewers, no held-out set, no comparative results. Case input is a JSON array of objects with unique id and optional reuse_expected (reuse or invalidate). Observations are a JSON array with id, arm, outcome and optional reuse_decision (reuse/reask/hold). Independent scoring protocol, adapters, author confirmation and blinded review remain outstanding. No reliability improvement claim. Other requested feedback regressions, certificate integration, complete compatibility gate and release certification are outstanding.

Expanded synthetic benchmark: `python -B -m rc5.ambiguity_benchmark --output rc5/ambiguity_results.json`. See `rc5/AMBIGUITY_PROTOCOL.md` for candidate-count metrics, comparison controls and independent evaluation requirements. This is one family of controlled deadline/trigger cases, not independent evidence; the native dialogue is inherited from RC4 and the RC5 handoff extension still uses caller-supplied structured facts.

## Expanded development benchmark
Run `python -B -m rc5.expanded_benchmark --output rc5/expanded_results.json`.
Run inherited tests with `PYTHONPATH=/mnt/data/rc4-deps python -B -W error::ResourceWarning -m unittest discover -s tests -q` (adjust dependency path locally; install pinned tzdata 2026.6).
RC5 review adapter: `rc5.workflow.review(source, operations=..., mode='rc4'|'rc5')`.
RC4 mode delegates directly to the unchanged RC4 dialogue. New date-only and status-query representations are review-only, not executable plans.
Native handoff adapter projects candidate paragraphs and referenced object type/state/version from a supplied verified snapshot. This is conservative, not a complete minimal dependency analysis; snapshot authenticity, guard/event evidence and integration with signed review records are outstanding. Ordered selection compares selected prefixes from supplied review/current lists; no signature or provenance is established.
389 synthetic cases passed; 1366 inherited tests passed. Attachment enumeration 288 -> 144 across 120 cases. Not an independent comparison; no efficacy claim.

## Third development expansion

Run `python -B -m rc5.advanced_benchmark --output rc5/advanced_results.json`.
429 synthetic development checks: 293 bounded vinā cases (including 5 unsupported controls), 136 arithmetic/authority/replay cases. Earlier 677 development checks and 4 RC5 unit tests also passed. No independent comparative evaluation. Structured arithmetic adapter is not an unrestricted English parser or a live execution interface. Review permission input must originate in a trusted verifier; this development benchmark uses fictional state. Replay is recomputation, not authentication. The 288 positive vinā cases comprise 12 templates with 24 word-order permutations each; not independent observations.

## Fourth expansion
Run `python -B -m unittest rc5.test_context_review rc5.test_rc5 -v` (10 methods; 6 new). Quantification checks exhaust all 27 three-object truth states and 14 quantifier configurations (378 subtests), using brute-force completions as oracle. Other new checks: 5 compound, 5 reference, 9 guards, 5 signature and 2 inherited negation scenarios (404 total new scenarios, not independent examples). First run exposed an unsupported-token exception, corrected in the new adapter only. Run `python -B -m rc5.context_cli quantity '{"mode":"at_least","members":["a","b"],"facts":{"a":true},"count":2}'`. This is a separate structured review CLI, not integration into the original parser. Signature verifies exact review/context with a trusted key and expected report; does not prove execution or freshness. No independent comparison. Full RC4 gate remains uncertified. See context-tests.log and inherited_rc5.log for latest runs.

## Comparative development contrast
`python -B -m rc5.comparative_development` produces 60 paired component decisions with full traces and all four arms represented in the scoring grid. Only RC4 dialogue replay and RC5 handoff are executed; plan outcomes and other arms remain unevaluated. See `COMPARATIVE_PROTOCOL.md` and `pilot_intake_template.json`.

Four-arm trial infrastructure: `python -B -m unittest rc5.test_trial -v`; see COMPARATIVE_PROTOCOL.md for adapter contract. No four-agent accuracy results are claimed.

## JSON semantic-equivalence control
Run `python -B -m rc5.json_equivalence`. See `JSON_COMPARISON.md` for limits and protocol.

## Canonical compiler development
Run `python -B -m rc5.canonical_benchmark`; see CANONICAL_COMPILER.md and canonical_results.json. New review-only clause codec and workflow candidate round trips; 79 synthetic checks passed. Byte counts are not token counts. No general JSON superiority or release certification claim.

## Compact workflow and extended compiler
Run `python -B -m rc5.transport_benchmark`; see `TRANSPORT_COMPILER.md` and `transport_results.json`. 307 synthetic checks passed, 79 previous canonical checks and 14 RC5 test methods rerun, and all 1366 inherited tests passed. Native compact workflow and shared-codebook JSON round trip through a common reviewer; deterministic codec chains are not AI-agent trials. Offline tokenizer harness supplied but unexecuted. No full release certification or superiority claim.

### Anchored handoff experiment
Run `python -B -m rc5.reliability_benchmark`. See `rc5/RELIABILITY_EXPERIMENT.md` for the matched transport design, limitations and reproduction instructions.

## Model transport development trial
See `MODEL_TRANSPORT_TRIAL.md` for the opt-in API runner and its scope limitations. Fixture results are not model evidence.
