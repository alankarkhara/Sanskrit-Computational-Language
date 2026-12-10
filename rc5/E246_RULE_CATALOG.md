# Additive RC5 rule catalog — E2.4–E2.6

These are SCL computational policies, not new Paninian sutras. The original RULE_CATALOG.md and all inherited grammar implementations are preserved.

| Rule | Bounded requirement | Evidence |
|---|---|---|
| RC5-W-CLARIFICATION-CHAIN | Ordered explicit confirmations; replay verified prefix only | e24_dialogue.py; 72 checks |
| RC5-W-PENDING-CHALLENGE | Pending reply must bind current relevant facts, native question and trusted head | test_pending_reply_evidence_binding |
| RC5-W-CLARIFICATION-SIGNATURE | Verify signature and independent current head; reject replay/tamper | e24_dialogue.py; test_signature_not_just_digest |
| RC5-W-REVIEW-EDITION | Require document type, version, text; relevant verified changes reopen question; missing evidence holds | e24_dialogue.py |
| RC5-W-ORDERED-PREFIX | Bind the reviewed selected identities and editions, not irrelevant suffix reorder | 16 selection checks |
| RC5-W-PROTECTED-REVIEW | Recompute against trusted context and verify signed, canonical record | e26_pipeline.py |
| RC5-W-PROPOSAL-ISOLATION | AI output is diagnostic; no silent formal decision mutation | test_model_conflict_diagnostic_only |
| RC5-W-CANDIDATE-COLLECTION | Preserve all admitted clause meanings, with exact M5.1 or explicit fallback | test_morphology_and_explicit_fallback |

The modifier agreement ablation concerns the existing bounded RC5-G-AGREEMENT policy based on gender, case and number; both arms retain the inherited Paninian role analyzer. The dialogue candidate reduction relies on inherited RC4 grammar/workflow clarification, not a newly claimed grammar implementation. Existing three-valued quantification is a bounded SCL workflow extension. No new sutra count is claimed. References are not represented as full implementations. No rule grants authorization or proves an external event.
