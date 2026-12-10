# Security and authority boundaries

This is research software, not production-secure multi-agent infrastructure. The original [SECURITY.md](../../SECURITY.md) remains a historical hashed document; the following is the current RC5 scope supplement. Use the original private vulnerability reporting guidance. Do not connect this runtime to privileged external tools, production credentials or real-world state.

| Trust boundary | Required control | Not established |
|---|---|---|
| Linguistic input / ordinary model | Treat as untrusted; preserve source and segregate advisory output | Author intent proof, truth of reported events |
| Declared identity and facts | Independently maintained typed object versions, predicate registry, evidence, trusted clock | Name-to-person authentication, external receipt proof |
| Confirmation history | Authentic controller, session/head, current anchor and exact signed selection; reject stale/tampered history | Trust bootstrap, identity provider or key rotation service |
| Semantic transport | Ed25519 signature over canonical replay recipe; receiver independently verifies expected source digest, context and current head | Confidentiality, remote delivery, external fact validation |
| Mathematical authorization | Unique reviewed compatible event, exact task/program digest, signed permit and local single-use ledger | Distributed exactly-once, arbitrary execution |
| Transactional authority | Local SQLite registered objects, current grants/delegation scope, expiry/revocation and use limits; atomic transaction and checkpoint replay | Distributed rollback, live services, global access control |
| Hybrid/ordinary path | `execute_prose` refuses all partial/fallback routes; separately clarified controlled source + independent permit required | Ability to safely execute arbitrary prose |
| Reproducibility | Pinned dependencies, archive and per-file hashes, clean tests | Signature of publisher, supply-chain provenance or security certification |

No signature or digest proves author intent or fact truth. A verified sender does not become an authority. Review readiness, a model proposal, a successful computation cache or grammatical truth cannot issue a permit. Test keys are deliberately public fixtures; never use them for authentication. The local ledger and independent trusted checkpoint must be retained to validate historical execution and prevent replay in its supported scope. Unknown evidence must not be silently treated as negative or approved. A compromised controller or trusted registry is outside the model.

Relevant implementations: `rc5/e427_authority.py`, `e432_delegation.py`, `e434_integrated.py`, `e445_gateway.py`, `e446_hybrid.py`, `integrated.py`, `core080/grounded089.py`. Tests include tampering, stale context, single-use permit rejection, incomplete evidence, crash/rollback and hybrid refusal. No external penetration test or security audit is claimed. See `docs/THREAT_MODEL.md` for inherited assumptions.
