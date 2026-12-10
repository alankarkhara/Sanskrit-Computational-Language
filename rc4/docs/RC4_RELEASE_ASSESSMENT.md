# RC4 release assessment

> Historical record. The RC5 public-source candidate does not bundle the UFAL excerpt, its per-case result JSON, or the omnibus archive that contains copies. See [the published RC3 record](https://doi.org/10.5281/zenodo.24857216) and [RC4 record](https://doi.org/10.5281/zenodo.24884508) for the untouched historical distributions.

## Preservation and packaging

Only RC4 documentation and validation were added or updated in the cleanup:
no runtime grammar, language predicates, parser, or execution semantics were
changed. The manifest covers the source, docs, tests and historical research
assets required by the inherited gate. Generated run logs, caches, local
environment state and credentials are not package inputs. The original public
[RC1, RC2 and RC3 releases](https://github.com/alankarkhara/Sanskrit-Computational-Language/releases)
were not modified.

- **RC1:** The exact historical research baseline is at `history/RC1_baseline.zip`
  inside `research/history/SCL_RC3_Complete_Research_Package.zip`. Its 357 files
  pass the ZIP integrity check. Its complete archive SHA-256 matches the recorded
  baseline in RC2. This is the pinned experimental baseline, not a claim that
  every separately published RC1 bundle has the same outer ZIP hash.
- **RC2:** The exact historical research baseline is at `history/RC2_baseline.zip`
  inside that same research bundle. All 376 files in its own manifest match; the
  377th file is the manifest. The outer ZIP hash is recorded in the preservation check.
- **RC3:** All 476 files pinned by `RC3_SHA256` match the public RC3 release ZIP
  (release SHA-256 `d0adabdab2a2ba8309b6aedfe503c101115ce85a8a7d4f2cc1129757691b4cf0`).
  The original RC3 README and citation metadata are in `rc3_legacy/`. The
  ordinary RC4 gate reconstructs the RC3 source baseline and runs its verifier.

Run the [preservation audit](../validation_rc4/release_preservation.py)
locally with `python -B -m validation_rc4.release_preservation`. Supply
`--published-rc3 PATH` to compare to the exact RC3 release asset as well.
See [package hygiene](RC4_VALIDATION.md) for the archive audit and reproducibility.

## Which ambiguities are reduced?

| Area | Evidence of useful behavior | What must stay unresolved or be rejected |
|---|---|---|
| Sound and word boundaries | Four documented vowel transitions and selected consonant boundaries can be derived and replayed. Bounded inverse analysis checks its candidates by forward replay. The 6.1.77 / 6.1.101 overlap has a tested local resolution. | Keep admissible alternative segmentations; the declared lexicon and finite boundary operations do not implement unrestricted segmentation. |
| Inflection, voice and tense | A declared paradigm constrains admissible features. Active/passive role tuples can match with explicit roles; a directive, a future statement, a reported approval and an obligation are different forms, not equivalent workflow actions. The vocabulary check replays every registered bounded workflow form and every cell of the declared workflow noun paradigms. | Identical surface forms retain all compatible case/number cells. Missing actors or speakers cannot be manufactured. An approval word cannot produce a signature, and a future statement is not a reservation. |
| Compounds, nonfinite clauses and kāraka | Contrast suites test word-head versus external referent, lexical negation versus action negation, reported desire versus purpose, preceding same-agent action, and teacher/material/first encounter versus a generic source. Event-role ablations isolate gains for four additions, keeping negative controls unchanged. | Predicative, semantic and historical hypotheses are review evidence, not proof of actual causation or an external event. No claim of all compound analyses, derivation or accent. |
| Paragraph reference, time and scope | Text-identical records keep distinct IDs. One question selects the next material difference. Exact equivalent paragraphs can merge; a timing conflict is reported without adjusting the time. Guard scope, deadline scope and actor carry stop at explicit boundaries. A failed share distinguishes order from success dependency. | Unknown facts, stale answers, unclear timing and unsupported prose do not become plans by default. Review is separate from approval and approval from authorized synthetic execution. |
| Mathematical and computational vocabulary | Every registered alias is compared through the public interpreter with its canonical operation using typed examples. The wrong import is rejected. Exact examples distinguish ties, argument order, Boolean operations and numerical shape. | Four reference-only labels cannot execute. Alias agreement is not proof that every mathematical proposition is true or that everyday synonyms can be resolved without context. |
| Host boundaries and evidence | All native RC4 predicates have explicit standalone contrast vectors; end-to-end integration covers synthetic review, signed gates and replay. | Truth of source claims, live permissions, event verification and unsupported speech stress must not be inferred. |

### Reading the strength of the evidence

The aim is to remove interpretations contradicted by explicit evidence, preserve
material alternatives, ask when a choice is actionable, and reject when no safe
reading exists. **Not every addition reduces ambiguity.** Some expand coverage
(a word or inflection can be analyzed), some add evidentiary context only, and
some enforce a downstream validation boundary. These categories are separated in
the [rule and vocabulary catalog](RC4_RULE_AND_VOCABULARY_CATALOG.md). Published
claims should be limited to the bounded contrasts; the suite is developer-authored,
not independent or a guarantee for arbitrary prose or all Sanskrit.

For audit trails and concrete inputs, see the [workflow guide](../RC4_STEPWISE_WORKFLOW_CLARIFICATION.md),
[inflection matrix](../RC4_INFLECTION_MATRIX.md), [control-preserving repair](../RC4_COVERAGE_REPAIR.md),
[event-role contrasts](../RC4_EVENT_ROLE_CONTRASTS.md), [workflow vocabulary](../RC4_WORKFLOW_VOCABULARY.md)
and [math/compute guide](../RC4_MATH_COMPUTE_GUIDE.md).

The added release checks cover **29 native RC4 predicates / 102 expected-result
vectors**, **37 mathematical or computational aliases**, **4 non-executable
math labels**, **19 workflow surface forms**, and **288 nominal cells** over
12 supported workflow entries. The two illustrative phrases and two
reference-only noun entries are documented, not promoted to runnable features.
The 12 frozen paragraph-contract cases and two safe-rejection controls from the
separate milestone check also replay against this unchanged RC4 runtime.
