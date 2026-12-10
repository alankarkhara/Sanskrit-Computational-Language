# RC4 English workflow prose to controlled Sanskrit

This **bounded English front end** is neither an unrestricted English parser, nor a Sanskrit prose translator, nor a multilingual claim. It generates the Sanskrit-keyed native SCL forms that the actual RC4 parser consumes. The roles use Pāṇinian terminology (with role-definition witnesses); the mapping from this English grammar to the roles is local to SCL, not a direct implementation of Sanskrit morphology or a proof of translation fidelity.

## End-to-end path

1. The translator consumes the whole English paragraph under a documented workflow grammar. Every parsed directive has original character spans. A pronoun witness also points to the antecedent's original span. Spaces may be interpreted as token boundaries, but the original text and its UTF-8 SHA-256 are retained exactly. Treat reports as sensitive if their source was sensitive.
2. It emits one or more complete native SCL paragraphs. For example, a step uses **kartā** (actor), **karma** (object), **sampradāna** (recipient), **kriyā** (catalog operation), **kriyāphala** (required effect), and **kāla** (time). **tad** refers to an earlier selected object, **vyāpti** identifies condition scope, **paścāt** orders steps, and **apekṣā** requires successful completion. It does not read the trusted facts, grants or custody to decide what the English meant.
3. It returns targeted questions for distinct antecedents, local versus extended scope, and the effect of *send*. The caller confirms a **complete** reading with the digest of the exact source, translation context, alternatives and witnesses. Even one reading requires confirmation. A digest is not a signature or a substitute for the caller's review. If the grammar cannot represent a clause, the whole paragraph is withheld; no partial executable plan is emitted.
4. The existing RC4 paragraph engine parses and reviews the selected SCL against separate trusted state. It can still request exact object IDs or a repeated local clock occurrence. The explicit effect contract rejects a catalog operation whose effect does not match the English intent. Text such as “If supervisor_confirmed is true” refers to a fact; it cannot set that fact. Signed policy/actor approvals, grants and custody still govern the simulator. The prose CLI has no execution mode or network access.

## Expanded surface grammar

The optional surface recognizer rewrites only complete, explicitly listed constructions. It supports fronted clocks, `please get NAME to …`, explicit `NAME is to …` assignments, polite `could/would you …?` with a separately supplied addressee, `transfer custody of …`, and some `then` chains with `that same memo/file/document/record`. In those chains, a sole earlier named participant may be offered as the candidate for a singular actor pronoun; more than one possible named participant requires identification. No gender or recipient is guessed. `should` asks whether the user intends a recommendation or an action. The exact source, the rewritten text, and original span fragments remain reviewable; no action is selected automatically.

Explicit dates with an a.m./p.m. time and a named city (Vancouver, Toronto, New York, or UTC) map to the existing zone-aware planner. The same clock and explicit city can be used with *today* or *tomorrow*, anchored to the trusted snapshot date in that city, not the model's clock or a fixed 24-hour increment. The front end can recognize an explicit event followed by an elapsed delay, and can preserve scalar Boolean *only if* conditions without silently dropping them. If a directly following *then* chain might be within the condition, the alternatives are still returned. Phrases such as *close of business*, vague zone names, unresolved recipient pronouns, and unresolved modal force yield targeted questions when recognized; unsupported meaning remains unlowered.

## Compositional translation

The bounded front end now also accepts explicit coordination (“and have …” versus “and then have …”), coordinated registered objects in a read, and compound prefix conditions (“if A is true and B is false”, or “unless A is true or B is false”). These lower to existing SCL forms for groups, conjunction, disjunction, negation, ordering and scope. A condition on the first clause of an explicit chain can remain local or extend to reachable following clauses; the proposals preserve both where applicable. Mixed *and/or* asks for grouping instead of imposing precedence. An unknown Boolean is not assumed false, including under *unless*.

A blank line may separate explicit directives. Across these bounded source paragraphs, the translator carries mentioned IDs and exact source spans into later alternatives. It does not insert an order or successful dependency merely because there is a paragraph break. If *it* follows a group of named objects, it yields candidates for each named member, not a guess based on custody or grants.

Run `python -m core080.english_prose_rc4 rc4_examples/english_composed.txt` for a joint example. It returns four readings: two candidate antecedents crossed with two candidate condition scopes. The report never presents any of the four as already authorized.

## What it accepts

- Period- or semicolon-separated directives, up to eight clauses (4,096 characters and at most 16 proposed readings). Specifying *Then* orders the new step after the preceding one, not necessarily after its success.
- `Have Sita read noteB at 2026-12-07T18:05:00Z`, `Have Sita share noteB with Rama at …`, `Have Sita transfer noteB to Rama at …`, and `Have Sita send noteB to Rama at …`. The IDs are exact, not inferred aliases. *Send* yields both sharing access and transferring custody in this local ontology; the system does not silently substitute one if the other is unsupported by the catalog. Use explicit *share* or *transfer* when known. A bare imperative requires a separately supplied addressee ID; otherwise it asks who should act.
- An exact object ID, `a Document` (one object of the exact registered type, never “first permitted”), or `it` referring to earlier singular mentions. All distinct compatible earlier mentions in this finite grammar are presented rather than choosing the nearest. Unresolved definite descriptions such as `the Document` require an exact ID.
- `at` an ISO timestamp with offset, `at` a local ISO time `in` an IANA zone, an elapsed interval after a named observed event, or an interval after the **scheduled** time of an earlier step. `after step N succeeds` independently gates an action on observed simulated success and does not set its time.
- `If FACT is true,` or `If FACT is false,` as a prefix. When an unguarded *Then* chain follows directly, the possible scope endpoints are shown. A new explicit condition or a sentence without *Then* ends this finite attachment domain.

Unrestricted inputs, relative phrases like *soon* or *after review* without an explicit time anchor, unsupported coordination and arbitrary negation, quotes, descriptive statements, cross-paragraph references, arbitrary quantifiers, and other languages are not parsed. Rejection is distinct from a missing referent or unmet existing RC4 planner requirement. An independently annotated natural-prose evaluation is still needed; the bundled tests are developer-authored.

## Reproduce

From the candidate directory, print the proposed translations and copy the value of `translation_digest` once you have reviewed them:

```sh
python -m core080.english_prose_rc4 rc4_examples/english_prose.txt \
  --operations rc4_examples/english_operations.json
```

Then confirm one reading for review against the synthetic snapshot:

```sh
python -m core080.english_prose_rc4 rc4_examples/english_prose.txt \
  --operations rc4_examples/english_operations.json \
  --select reading2 --translation-digest YOUR_REVIEWED_DIGEST \
  --snapshot rc4_examples/snapshot.json
```

Try `rc4_examples/english_natural.txt` in the same command for the expanded English surface (it has a different digest). For the original example, reading 1 applies `supervisor_confirmed` to the share; reading 2 applies it to both steps. Both retain the separate requirement that the read depends on a successful share. To use another catalog, supply a JSON mapping from `observe`, `share`, and `transfer` to operation IDs. Unavailable selected effects fail review. For arbitrary prose, the separate legacy `review_proposals` API can review supplied structured proposals, but it does not infer or prove their faithfulness.

For source-traced actor, deadline and condition carry, see [RC4_WORKFLOW_PARAGRAPH_CARRY.md](RC4_WORKFLOW_PARAGRAPH_CARRY.md).
