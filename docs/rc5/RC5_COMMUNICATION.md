# Universal prose communication and agent handoff

E4.46 accepts arbitrary valid Unicode scalar English source strings as an input/transport contract, not a guarantee of unrestricted grammar or model context capacity. The active router first attempts a whole-source supported parse (outer 16,384-character limit; inner profiles may be smaller). If no candidate is admitted, it proposes punctuation/blank-line boundaries and tries up to 64 local probes across 32 segments, with contiguous supported islands of at most eight sentences. It never asserts a local island is globally exhaustive. Explicit native deadline/metadata declarations prevent isolated probes where scope could be lost. The source remains exact even if no probe applies. See `rc5/e446_hybrid.py` and `rc5/E446_PROTOCOL.md`.

| Route | Formal result | Ordinary model input | Execution |
|---|---|---|---|
| `full_scl` | Whole-source admitted review, including possible ambiguity or hold | Runtime `interpret_prose` returns protected report directly; comparative trial can separately prompt advisory model | Only eligible complete routes with independent permit |
| `hybrid_scl` | Isolated hypotheses, original source and exact offsets/residual spans | Complete source and common public facts plus tentative annotations | Refused |
| `ordinary_prose` | No admitted formal annotations | Same source, public facts and empty annotations as no-SCL ordinary route | Refused |

Hybrid example: “Have Sita read book at 2027-01-03T09:15:00Z. Explain its philosophical implications.” With a declared registry, formal reading is a local hypothesis; the rest and whole source remain ordinary AI content. A following sentence such as “This was only an example; do not carry it out” may qualify the first sentence. The runtime therefore prohibits execution from hybrid material, rather than treating local grammatical compatibility as global intent. Model output is separately unverified; exceptions are recorded as unavailable. Pure fallback prompt parity is conditional on identical input, common facts, answers and ordinary response history. It is not a measurement of model token counts.

## Communication interfaces

`handoff_prose(packet, session, head, sender_key)` signs a canonical JSON-compatible replay recipe containing exact source, session/head, context and report digests, false authorization/execution flags. `receive_prose(wire, context, session, head, sender_pub, expected_source_digest)` requires independently trusted inputs, checks the signature and reconstructs the report. A changed source, stale head or mismatched context fails. It verifies formal replay, not the correctness of initial linguistic assumptions or arbitrary ordinary responses. The earlier full `handoff`/`receive` separately bind source amendments and signed clarification histories. Do not confuse these two schemas.

Native representation can travel through a JSON-compatible envelope; the central research comparison is *system with SCL versus system without SCL*, not merely text syntax. The no-SCL arm may use its own reasoning; it must not import/invoke SCL grammar, receive its candidates or use SCL clarifications. Both arms receive the same factual context. See [comparative protocol](RC5_COMPARATIVE_PROTOCOL.md).
