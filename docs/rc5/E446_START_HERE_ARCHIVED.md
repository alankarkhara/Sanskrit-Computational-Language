# Sanskrit Computational Language — RC5 E4.46

Private integrated research candidate, not final scientific certification. The release root retains its historical RC4 directory name for reproducibility.

## Current entry points

- `rc5.runtime.analyze_prose(packet)`: accept unrestricted valid Unicode prose, attempt whole-source SCL review, then bounded linked-span review, otherwise ordinary fallback.
- `rc5.runtime.interpret_prose(packet, ordinary_backend, public_context=...)`: return protected formal review and separate ordinary model advisory output for hybrid/fallback routes.
- `rc5.runtime.resume_prose` / `confirm_prose`: authenticated candidate clarification for whole-source communication routes.
- `rc5.runtime.handoff_prose` / `receive_prose`: signed compact source replay, independently reconstruct formal and residual text under trusted context.
- `rc5.runtime.execute_prose`: only whole-source execution-eligible routes may enter inherited independent permit checks; no partial/fallback execution.
- `rc5.runtime.prepare_instruction`, `execute_instruction`, `verify_instruction`: E4.45 controlled English/native computation and transactional execution.
- `rc5.prose_model`: independent standard-library ordinary JSON prose agent, no SCL imports.

The full implementation retains Pāṇinian-inspired grammatical mechanisms, SCL clause/sentence/paragraph constraints, candidate sets, decision trees, clarification, mathematics, transactional execution, authority and certificates. Full formal coverage remains bounded; ordinary prose acceptance is not a formal semantic accuracy guarantee.

## Documentation and verification

Read `rc5/E446_PROTOCOL.md` (current architecture, API and scope), `rc5/E446_PROSE_EXPERIMENT.md` (no-SCL comparison), `rc5/E446_VERIFICATION.md` (actual test results), and `rc5/E446_MANIFEST.json` (current file integrity). Older documents/manifests describe historical snapshots; the E4.44 start page is preserved under `rc5/integration_docs/E444_START_HERE_ARCHIVED.md`. Earlier releases are not modified.

Install pinned `rc5/E443_LOCAL_REQUIREMENTS.txt`, use Python 3.13.5 and set `PYTHONTZPATH=''`. Example:

```bash
python -m pip install -r rc5/E443_LOCAL_REQUIREMENTS.txt
PYTHONTZPATH='' python -B -m unittest rc5.test_e446_hybrid rc5.test_e445_gateway rc5.test_integrated -v
PYTHONTZPATH='' python -B -m unittest discover -s rc5 -t . -p 'test_*.py' -v
PYTHONTZPATH='' python -B -W error::ResourceWarning -m unittest discover -s tests -q
PYTHONTZPATH='' python -B -m rc5.e446_diagnostic ../new_diagnostic
```

Actual fresh regression results: RC5 404/404; inherited RC4 1366/1366. The 116-case diagnostic reproduced all signed handoffs and preserved every source exactly. Ordinary fallback prompts matched the baseline on all 100 ordinary cases. No new external model inference, measured actual model token results, independent accuracy claim or final scientific certification. See separate E4.46 evidence archive for logs and raw records.
