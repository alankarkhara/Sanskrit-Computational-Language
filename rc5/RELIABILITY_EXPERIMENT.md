# RC5 semantic inference and anchored handoff development experiment

Reproduce from the package root: `python -B -m rc5.reliability_benchmark`.

The 110 checks use five manually specified clause-field oracles, three nonunique/unsupported controls, 15 twenty-hop chains, 75 tampering controls and 12 evidence revalidation checks. The expected predicate surface, verbal number and four nominal attributes per role were manually specified for five controlled clauses. They are development oracles, not independent annotations. The three transports encode the same compiled IR. The receiver compares the payload digest and clarification record to independently supplied test-controller anchors. Even coordinated replacement of payload and embedded digest is rejected when the trusted anchor is unchanged. This does not authenticate the anchor, establish external facts, or measure model interpretation drift. No live actions are authorized or executed.

The complete message is canonical JSON wrapping the payload string (including escaping), format label, version, digest, clarification and two review-only flags. These are illustrative matched envelopes, not production wire protocols. A native envelope could be optimized further; JSON can also avoid double serialization. Shared codebook, anchor distribution, signatures, prompts and transport framing are excluded. Report payload and envelope bytes separately. Local timings measure 20 serialization/verification cycles per case and format, with no model or network; they are descriptive, not stable performance claims.

No new Paninian rules. No independent pilot, model/tokenizer results, or full release certification. The actual tokenizer harness remains available separately. Do not publish as a certified RC5 release.
