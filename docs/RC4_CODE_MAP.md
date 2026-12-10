# RC4 code and schema map

## Three separate paths

| Responsibility | Entry point | Main sources |
|---|---|---|
| Review-only English clause and discourse evidence | `python -m core080.clause_interpretation_rc4 FILE` | [clause reader](../core080/clause_interpretation_rc4.py) and the review modules below |
| Bounded active/passive Sanskrit roles | `python -m grammar.voice_person_rc4 CLAUSE` | [voice and person](../grammar/voice_person_rc4.py), [nominal analysis](../grammar/nominal_productive_rc4.py), [voice guide](../RC4_VOICE_AND_SPEAKER_GUIDE.md) |
| Controlled workflow review and simulation | `python paragraph_rc4_cli.py PROGRAM SNAPSHOT` | [paragraph engine](../core080/paragraph_rc4.py), [typed SCL rule library](../language/rc4_rules.scl), [workflow guide](../RC4_EXTENDED_GUIDE.md) |

The English **workflow translator** [english_prose_rc4.py](../core080/english_prose_rc4.py) proposes structured readings only in its controlled fragment and requires selection and source binding. The newer review evidence below does not flow into its executable path. Its apparently similar terms such as “actor” and “permission” do not establish identity or grant access. English and Sanskrit reviewers share the [role frame](../core080/role_frame_rc4.py) structure; they are not a general translator between the two languages.

## Review report fields

The English reader accepts 1–4096 Unicode characters and a bounded number of clause segments. Offsets are zero-based half-open Python string indices into the unmodified source, not byte offsets. It returns schema `scl.clause-interpretation.rc4/20` and top-level state `review_only`. Missing evidence in a subreport does not imply negation. No section returns an executable candidate.

| Field | Question it helps answer | Code and guide |
|---|---|---|
| `clause_hypotheses`, `quotes`, `issues` | What surface clauses, force, scope and quotations are present? | [clauses](../core080/clause_interpretation_rc4.py), [clause guide](../RC4_CLAUSE_INTERPRETATION_GUIDE.md) |
| `reference_review` | Which roles can be identified; which ambiguity needs a question? | [English reference](../core080/english_reference_rc4.py), [reference guide](../RC4_ENGLISH_REFERENCE_GUIDE.md) |
| `normative_review` | What textual precedence, conditions, duties or exclusions are expressed? | [rule scope](../core080/english_rule_scope_rc4.py), [rule scope guide](../RC4_ENGLISH_RULE_SCOPE_GUIDE.md) |
| `reference_chain_review` | Which bounded mentions, speakers or objects link across clauses? | [reference chains](../core080/english_reference_chains_rc4.py), [reference chains guide](../RC4_ENGLISH_REFERENCE_CHAINS_GUIDE.md) |
| `time_world_review` | Is the statement anchored in narration, reported, conditional or hypothetical? | [time and worlds](../core080/english_times_worlds_rc4.py), [time guide](../RC4_ENGLISH_TIME_WORLDS_GUIDE.md) |
| `argument_review` | Who makes the claim, and is it endorsed or questioned rhetorically? | [arguments](../core080/english_arguments_rc4.py), [argument guide](../RC4_ENGLISH_ARGUMENT_GUIDE.md) |
| `explanation_review` | What cause, exception, purpose, hedge or alternate unit does the source express? | [explanations](../core080/english_explanations_rc4.py), [explanation guide](../RC4_ENGLISH_EXPLANATION_GUIDE.md) |
| `composition_review` | How do reported roles, contrasts, qualifiers, and paired travel distances compose? | [composition](../core080/english_composition_rc4.py), [composition guide](../RC4_ENGLISH_COMPOSITION_GUIDE.md) |
| `relation_review` | What is the scope of dialogue inference, alternatives, timing, and procedure? | [relations](../core080/english_relations_rc4.py), [relations guide](../RC4_ENGLISH_RELATIONS_GUIDE.md) |
| `speaker_reference_review` | Which previously named person might an unresolved speech-tag subject refer to? | [speaker references](../core080/english_speaker_reference_rc4.py), [clause guide](../RC4_CLAUSE_INTERPRETATION_GUIDE.md) |
| `scene_turn_review` | What roles do I and you designate in each bounded speech turn? | [scene turn review](../core080/english_scene_turns_rc4.py) |

`report_digest` binds an exact deterministic report. `verify_report()` recomputes its full content from the supplied source. Agreement with this implementation is a replay check, not evidence that a reported claim is true, that readings are exhaustive, or that a source is authentic. A new schema version need not replay old review reports.

## Maintaining the source

`tests/` contains regression, replay, and negative controls; `rc4_examples/` contains examples and developer-authored frozen fixtures. When adding a review frame, document its supported form, whose context it uses, how it abstains, and the specific test that ensures it remains non-executable. The [validation guide](RC4_VALIDATION.md) describes how to build the ZIP and preserve the inherited RC3 baseline. Older milestone notes, notebooks, and evidence describe historical experiments, not the current RC4 benchmark.
