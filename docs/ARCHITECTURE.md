# Architecture and scope

SCL experiments with a bounded, checkable intermediate representation between task requesters and task executors, alongside separate Sanskrit grammatical modules.

```text
Human / requesting agent (untrusted language)
          ↓
Interpretation and ambiguity handling (untrusted until checked)
          ↓
Canonical v1.0-rc1 envelope (syntactic validation only)
          ↓
Native SCL / task constraints / certification (bounded implementation)
          ↓
Explicit authorization boundary (no LLM-authored grants)
          ↓
Bounded executor and independent result checks
```

**Implemented**: existing core and grammar experiments, constrained examples, certificates, deterministic simulated conversations, experimental wire codec and local-model adapter. **Not demonstrated**: two real independently hosted models completing authenticated native-SCL authorization-to-execution, arbitrary machine-language compilation, full Aṣṭādhyāyī coverage, distributed restart-safe authorization, or production secure sandboxing.

The Sanskrit grammar modules and agent protocol are related research threads; the presence of either does not prove full semantic integration between them.
