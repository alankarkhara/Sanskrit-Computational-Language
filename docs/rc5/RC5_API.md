# Public API, examples and reproduction

Import `rc5.runtime`. Prefer this facade to historical adapters. The actual signatures and exported names in `runtime.py` are authoritative. `tools/rc5_quickstart.py` is an executable fixture demonstration; it uses fictional declarations and no external model or execution authority.

| Interface | Contract |
|---|---|
| `analyze_prose(packet)` | Valid English packet; returns mode, full original source, protected review/local hypotheses, execution eligibility; no side effects |
| `interpret_prose(packet, ordinary_backend, public_context=...)` | For hybrid/ordinary, call backend(source, public_context, annotations); separate unverified output or unavailable error; full mode no callback |
| `rc5.e446_hybrid.review_for_display(packet)` | Returns the protected analysis unchanged plus a human-facing scope question. For a single cutoff with two candidate scopes, names the competing steps; confirmation still uses the signed options and current state. |
| `evaluate(packet)` | Whole-source bounded English or native semantic review (see prior API for declared context and native fields) |
| `resume`, `confirm`, `amend`, `replay_amendments` | Authenticated candidate/source history with independently held anchors; see prior API |
| `resume_prose`, `confirm_prose` | Full communication only; validate current route then delegate to signed clarification planner |
| `handoff_prose`, `receive_prose` | Signed original-source replay, trusted current context/session/head/expected digest; does not bind arbitrary ordinary outputs or confirmation history |
| `handoff`, `receive` | Earlier full communication with signed amendment and answer histories |
| `prepare_instruction`, `execute_instruction`, `verify_instruction` | E4.45 controlled English/native math or transaction route; independent authority and trusted state required |
| `execute_prose(packet, *args, **kwargs)` | Calls E4.45 execution only when whole-source route is eligible; all hybrid/ordinary refused |
| `execute_authorized_math`, `verify_authorized_math`, `ComputationLedger` | Native P5.16 single-use local mathematical workflow interface |
| `TransactionalAgentLedger` | P5.20 SQLite direct/delegated operation ledger, signed grants and historical replay |

The exact earlier context schema and full history signatures are in `rc5/integration_docs/API.md`. E4.45/46 extend that API; its note about older English execution limitations applies to the historical E4.44 interface. Native profile examples appear in `rc5/test_e420_productive.py`, `test_e421_compute.py`–`test_e427_authority.py`, `test_e434_integrated.py`, `test_e445_gateway.py`, `test_e446_hybrid.py` and `rc4_examples/`. Do not import test keys into a deployment.

```python
from rc5.runtime import analyze_prose, interpret_prose
p = dict(language='english', source='Explain infinity using a story.', context={})
r = analyze_prose(p)
assert r['mode'] == 'ordinary_prose' and r['source'] == p['source']
response = interpret_prose(p, lambda source, facts, annotations: {'echo': source})
assert response['advisory_status'] == 'unverified'
```

A supported controlled example, with the correct typed registry, is `Have Rama read book at 2027-01-02T10:00:00Z.`. The executable quickstart demonstrates full routing and appending a philosophical request to form a hybrid passage. It asserts exact preservation and refusal of hybrid execution, then exercises pure native rational division separately. Real authority must come from a controller; examples deliberately do not issue real permits. For authorized mathematical and transactional execution, run `PYTHONTZPATH='' python -B -m unittest rc5.test_e445_gateway -v`; tests include controlled English computation and local transactional workflow certificate replay.

Model integration is optional and caller-provided. For the matched two-arm experiment use `rc5.e446_trial.trial(case, arm, mode, backend, token_budget=16000, question_budget=2, ask=None)` with `no_scl`/`scl` and `human_to_agent`/`agent_to_agent`. A real backend must return actual input/output token counts and text; mock callbacks are fixtures, not model observations. `python -m rc5.e446_lab cases.json results.jsonl --tokens 16000` uses the pinned Qwen backend with no author answers; see [comparative protocol](RC5_COMPARATIVE_PROTOCOL.md).
