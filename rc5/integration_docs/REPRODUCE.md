# Reproduction and release boundary

Python 3.13.5, cryptography 46.0.4, CFFI 2.0.0, pycparser 3.0, tzdata 2026.6. Install the preserved `rc5/E443_LOCAL_REQUIREMENTS.txt`. Set `PYTHONTZPATH=''` to use the pinned `tzdata` package, not system zone rules. The new calendar gateway rejects unpinned calendar configuration. The previous freeze did not consistently pin the zone source in P5.21, which is now a known reproducibility issue: the shipped 2026.6 data gives Vancouver UTC−07:00 at the tested November 2026 boundary, but two original tests assume UTC−08:00. The two original tests are preserved verbatim and fail under pinned data; both pass under the host's older timezone rules. The new boundary test expects the date change at 07:00Z using the pinned package. This is a report about the actual database result, not a legal prediction or change to prior evidence.

```bash
PYTHONTZPATH='' python -B -m unittest rc5.test_integrated -v
PYTHONTZPATH='' python -B -m rc5.integrated_regression /path/to/evidence/historical_40_reference.json /path/to/new_output
PYTHONTZPATH='' python -B -m unittest discover -s rc5 -p 'test_*.py' -v
PYTHONTZPATH='' python -B -W error::ResourceWarning -m unittest discover -s tests -q
PYTHONTZPATH='' python -B verify_rc4.py --output ../new_rc4_gate
```

Use new output paths. The original 68-component gate and original RC4 suite were verified on the frozen E4.43 package according to the supplied certification evidence; those historical results are not automatically transferred to this candidate. The current new integration suite and 40-case development regression were freshly executed. The broad RC5 run was interrupted and completed in separate batches; two historical calendar fixtures fail with the pinned data. Consult the evidence package for exact test IDs, logs, the corrected new calendar test and all case records. No full fresh release gate is claimed. Historical logs and manifests remain unchanged.

GPU experiment: install pinned model requirements (`rc5/E443_MODEL_REQUIREMENTS.txt`) and a compatible CUDA-enabled Torch build. Verify the exact model revision and GPU. The no-SCL trial script does not silently use a different model or report simulated token counts. See EXPERIMENT.md. The CPU-only local environment has no Transformers and no verified model weights; actual inference has not been conducted in this cycle.

The source archive preserves all 1,445 entries in the uploaded frozen implementation. New files are additive, with an independent E4.44 source manifest. Do not interpret the historical E4.43 manifest as covering the new files. The original certification evidence archive is retained separately and referenced by checksum. No tags, DOIs, previous releases or original uploads were modified. This integrated candidate is private, bounded and not certified. The archive root retains the original name to preserve paths and checksums; start with RC5_START_HERE.md.

Additional diagnostic replay (no gold or model; preserve unsupported inputs):

```bash
PYTHONTZPATH='' python -B -m rc5.integrated_diagnostic rc5/integration_examples/no_scl_pilot_public.json /path/to/new_diagnostic_directory
```

The recorded diagnostic run recovered 24/24 signed handoffs: 10 candidate-set outcomes, 10 clarification outcomes, one hold and three unsupported outcomes. This establishes replay only. The final new suite passed 17/17; the reconciled recursive inventory contains 378 distinct test identities, 376 successful and two historical calendar fixture failures. The original E4.43 count is retained in its historical evidence, not used as the denominator of this new discovery.
