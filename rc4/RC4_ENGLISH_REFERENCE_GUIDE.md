# RC4 English roles and clarification (review only)

Run the ordinary English clause reviewer. Its `reference_review` object separates a localized ambiguity from a paragraph with no supported role frame.

    python -m core080.clause_interpretation_rc4 rc4_examples/english_reference_question.txt
    python -m core080.clause_interpretation_rc4 rc4_examples/english_reference_resolved.txt

The first asks “Who could sign: Maya or Priya?” The second returns the explicit local reading and no question. The reported possibility remains a report, not actual permission. Only bounded matching follow-up frames in the next two ordinary sentences can settle this construction; a separate paragraph, quoted statement, differing predicate or incompatible alternatives do not settle it. Identical name spellings are not proof of identity. The other bounded path uses a compatible referent from the immediate prior event and no cross-quote or cross-paragraph inheritance.

- `clarification_required`: two or more concrete readings for a specific source span. View `clarifications` for the question and candidate spans. This is displayable data, not an authorization workflow.
- `context_missing`: supported role frame, but no local evidence for a particular argument. Do not fabricate alternatives.
- `role_evidence`: one or more candidate frames extracted. It does not certify the whole passage. Quoted ambiguities stay reported rather than becoming a present request.
- `unsupported`: no supported role frame. The main clause reviewer may still supply clause-level evidence.

English active and passive frames share the Sanskrit reviewer’s canonical predicate/kartā/karma/sampradāna fields. A missing passive agent stays unknown. A bounded temporal reader retains explicit earlier/later relations and distinguishes a later projection from a completed outcome. These are local SCL rules or surface recognizers, not claimed historical sūtras or an unrestricted English-to-Sanskrit translator. No role, relation or mention is an authenticated identity, permission or executable action.

The 17 separately frozen developer-authored controls check clarification, resolution, missing context, quotation, unsupported text, voice, and time. They do not award credit on the fixed 32-case prose rubric.
