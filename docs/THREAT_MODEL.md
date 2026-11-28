# Threat model — SCL v1.0 release candidate

**Protected assets:** task parameters, authorization intent, certificate integrity, agent identities, session ordering, filesystem state, model prompts, and audit records.

**Trust boundaries:** human request → LLM text; LLM text → parsed frame; parsed frame → semantic SCL task; task → human authorization; authorization → bounded executor; executor → results and durable state. None of these transitions is automatically authenticated by JSON schema validation.

| Threat | Current limitation | Required control before production |
|---|---|---|
| Prompt injection / role spoofing | LLM may emit tool-like text | Separate untrusted interpretation from trusted policy enforcement; typed allowlisted operations |
| Forged approval / identity | `approve` is only a message kind | Cryptographic authenticated principal and human grant bound to canonical task digest, scope, expiry, and session |
| Replay / reordered frames | Sequence state is in memory | Durable idempotency journal, authenticated sessions, clock-free nonce/sequence semantics |
| Malformed/crafted parser inputs | Only a bounded decoder fuzz pass was conducted | Independent fuzzing of all decoders, size/time limits, corpus and differential testing |
| TOCTOU / interrupted side effects | Durable guarantees do not extend to arbitrary effects | Explicit commit protocol, recovery design, idempotent tools and rollback/compensation |
| Endpoint compromise / exfiltration | Local-model adapter is not an isolation boundary | Sandbox, network allowlists, filesystem confinement, minimum privilege, secret isolation |
| Protocol confusion | Experimental version has no stability promise | Conformance vectors, schema negotiation rules and fail-closed mismatch handling |

**Out of scope now:** production adversarial multi-tenant deployment; authenticated distributed agent mesh; formally verified arbitrary external actions.
