# E4.46 — Universal prose compatibility

## Architecture and scope

This private release consolidates E4.45 (previously workspace-only) and E4.46 on E4.44. It preserves the full historical source tree and all inherited RC4 bytes. Five E4.44 code/test files were already revised in E4.45; the public runtime is extended again here. Root RC5_START_HERE.md is updated and its predecessor archived. Consult the current manifest for exact changed paths. Historical manifests describe old releases, not current hashes.

| Layer | Implementation |
|---|---|
| Unrestricted text acceptance | `e446_hybrid.analyze`; lossless Unicode scalar strings, empty text and strings beyond the formal parser budget are admitted for ordinary processing |
| Whole instruction derivation | `e445_gateway.prepare` / `integrated.evaluate`, older English paragraph translation plus native typed review |
| Pāṇinian and SCL mechanisms | preserved productive grammar, roles, morphology, references, agreement, subordinate, quantification and scope profiles; `e420_productive`, `e417_unified`, `e440_review` and historical grammar modules |
| Hybrid enrichment | bounded contiguous sentence/paragraph islands, exact original source offsets and full document preserved |
| Clarification | `e445_clarification` exact minimax up to 16 candidates; balanced strict partitions up to 256, not globally optimal; signed `integrated.resume`/`confirm` on full communication routes |
| Ordinary fallback | `prose_model`, caller-supplied ordinary model callback, no native rules added in pure fallback |
| Authorized execution | `e445_gateway`, `e427_authority`, `e434_integrated`; exact supported math and transactional routes, separate permits |
| Communication verification | signed compact source-replay envelope, trusted context/session/head and expected source digest; independent recomputation |

Full mode means whole-source grammar admission with a candidate set, not proof that the author intended a particular reading. An ambiguous or held full review stays ambiguous or held. The full mode preview invokes the existing signed clarification planner with empty history, not a fabricated controller answer. A whole-source supported execution route can be eligible without being authorized. Hybrid annotations are local hypotheses, NOT globally established constraints. Quotation, negation, hypothetical framing, later restrictions and scope may change the interpretation. An ordinary model sees the complete original prose, not just residual fragments. There is no general English clause parser and no guarantee of recognizing all applicable rules in arbitrary prose.

## Applicability and resource boundaries

Whole-source review uses the inherited 16384-character outer budget (some inner parsers have smaller limits). On failure to admit a candidate set, propose boundaries after punctuation or blank lines. Prefer linked contiguous islands up to eight proposed sentences, within 32 boundary segments and 64 local probe attempts. Preserve all unprobed or unsupported text verbatim. A recognized action with missing temporal/source information may supply a tentative local question. A general statement ending in “soon” is not sufficient evidence for formal applicability. External native deadline/metadata declarations prevent isolated local probing, since otherwise their scope may be lost. The entire original source is always retained. UTF-8-invalid surrogate strings and non-JSON-compatible context are outside the transport contract. Model context windows, memory and deployment limits remain; universal acceptance is not unlimited computational capacity.

## API

`packet = {'language':'english', 'source':str, 'context':dict}`. Context for formal review follows the E4.44 API. Arbitrary factual context can be given explicitly as `public_context` to the ordinary callback; by default `prose_model.factual_context` retains ordinary fields and projects registered entities and predicates, removing native lexicons, opaque receipts and reserved native metadata/deadlines. For experiments, supply complete common public evidence explicitly when native context includes those fields. Never include private reference labels. The callback contract is `ordinary_backend(source, public_context, annotations) -> advisory`. Full admitted instructions return the formal report without a callback; ordinary/hybrid invoke the callback. Exceptions are recorded as unavailable rather than fabricated output. Advisory results are separate and cannot mutate protected records or authorize execution.

`resume_prose(packet, session, records, anchor, controller_pub)` and `confirm_prose(..., answer, controller_key)` delegate full communication clarification to the verified existing planner. The controller must independently maintain the history anchor. Existing `amend`, `replay_amendments`, `handoff` and `receive` support authenticated source amendments and confirmation history for supported full communication. Mixed-prose clarification must consider the whole passage, and its ordinary suggestions remain unverified. Math/operation execution cannot be granted by a semantic confirmation alone.

`handoff_prose(packet, session, head, sender_key)` returns a signed JSON-compatible replay recipe binding original source, full report digest and context digest; `receive_prose(wire, context, session, head, sender_pub, expected_source_digest)` checks the signature and reconstructs the report. This recipe verifies the unamended analysis, not an arbitrary ordinary model answer or controller history. The original full-communication handoff API separately binds signed amendments and confirmation histories. All keys in test fixtures are public fictional keys; not production key management.

`execute_prose(packet, *args, **kwargs)` requires a whole-source execution-eligible review and delegates to `e445_gateway.execute` with separate authority. It refuses every hybrid and ordinary route. The prior runtime supports exact controlled English arithmetic, dependencies and transactional operations; advanced native math and delegated workflows remain available. Unrestricted prose is never automatically executable. A separately clarified, explicitly confirmed controlled instruction and independently authorized permit are necessary before executing supported operations. No live external operation integration or arbitrary mixed math/transactional execution is claimed.

## Migration and reproducibility

E4.45 corrected two historical Vancouver boundary assertions for pinned tzdata 2026.6 (07:00Z rather than 08:00Z at the tested date), retaining previous E4.44 archive and evidence. Run with `PYTHONTZPATH=''` and pinned local requirements. New E4.46 tests exercise full, mixed and fallback routing, linked islands, temporal false positives, context isolation, model unavailability, tamper rejection, signed clarification and no-SCL baseline engine isolation. Full RC5 and inherited RC4 regression batches were executed on this source. The original 68-component release gate was not freshly rerun; its E4.43 evidence is historical. No actual external model calls in this cycle.
