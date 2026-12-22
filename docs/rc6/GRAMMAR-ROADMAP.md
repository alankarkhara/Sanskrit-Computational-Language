# RC6 grammar roadmap and release boundary

## Two related goals, measured separately

1. **Pāṇinian coverage:** work toward a complete, edition-specific inventory of the
   Aṣṭādhyāyī. Track reference, formal specification, executable scope, tested
   dependencies and expert review separately. The RC5 register has 119 sources,
   including 20 directly verified bounded operations, not 119 complete implementations.
2. **SCL workflow coverage:** parse an entire instruction, preserve explicit alternatives,
   resolve references against a permitted snapshot, and never turn a parse into authority.
   Test sentence rules (roles, negation, coordination and scope) and paragraph rules
   (reference carry, approvals, order and timing) on both native SCL and prose adapters.
   Do not label English workflow rules as implementations of Sanskrit sūtras.

## Edition and verification

Start by crosswalking numbered source references against a declared edition
(e.g. [GRETIL Aṣṭādhyāyī](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_pANini-aSTAdhyAyI.htm)).
Keep the edition, normalized identifier, original variant or split, corpus terms,
and unresolved numbering alongside each entry. A source count is not executable
coverage. Do not redistribute source text without checking terms.

Start executable work with technical definitions and inherited conditions
(saṃjñā, anuvṛtti, adhikāra), rule precedence, blocking and exceptions
(including applicable asiddha scoping). Then work by tested families such
as sandhi, inflection, compounds and kāraka relationships. Each increment
needs a source-backed specification, positive and negative tests, interaction
and exception tests, and coverage accounting. Lexica, auxiliary lists,
commentarial variants and genre-specific analyses need separate scope declarations.
Complete derivational coverage would still not recover missing facts or
guarantee a unique interpretation of real discourse.

Run the read-only numeric census:

```sh
python -m rc6.panini_inventory
python -m rc6.panini_inventory --gretil-html path/to/local/reference.html
```

## What this candidate adds

The bounded English review layer consumes the full supported input. It can
record a named approval clause, explicit offset-aware times, an explicit
"then" dependency, an independent "also" clause, and constrained pronoun
carry. It reports exact source spans, grounded candidates and evidence gaps.
The private follow-on supports an explicitly shared two-step approval,
explicit immediate timing, and trailing send/email/share prohibitions.
A positive step that might conflict with a prohibition is held for review;
the comparison is deliberately conservative.
The target of an underspecified approval is not inferred. Other forms of
negation, nested or implicit shared guards, conversational time, untyped
alternatives, other pronouns and unrestricted language fall back; no side effects are exposed.

```sh
python -m rc6.workflow_cli < docs/rc6/workflow-demo.json
python -m unittest rc6.test_review rc6.test_workplace rc6.test_workflow rc6.test_panini_inventory
```

Before release, compare with frozen RC5 and an equally structured non-SCL
baseline with the same evidence and opportunity to clarify. Measure whole-task
representation separately from correct reference binding, final intent,
unnecessary questions, and unresolved requests. Keep the original 40
fictional workplace cases diagnostic; use permission-cleared, independently
adjudicated field requests for a later claim about real-world accuracy.
Dr. Bell's manuscript and any submission remain unchanged until RC6 is ready.

### Verified starting point

The referenced GRETIL transcription yielded 3,951 distinct numbered markers.
All 119 RC5 register IDs matched by number; 3,832 were absent from that
register. This is an ID crosswalk, not verification of the attribution
or implementation of any individual rule. See `gretil-census.json`.

On the original 40 simulated workplace prompts, this increment added no
fully grounded workflow under the original evidence conditions. One raw
clear control gained a structured step but remained pending because the
raw packet lacked the record and person bindings; its registered RC5
control was already fully parsed. The two existing RC6 document questions
were preserved with the transcribed companion catalog. An offline
multi-step demonstration and focused unit tests verify supported behavior,
not natural-prose accuracy. No manuscript change or release.


### Scoped workflow increment

```sh
python -m rc6.workflow_cli < docs/rc6/scoped-review-demo.json
```

This example keeps review and checklist update under one explicitly shared
approval, attaches "now" only to the update, and retains the no-share clause
as a prohibition, not an action. If a positive sharing or sending step
could conflict with a prohibition, it must be clarified. Do not infer the
target of a trailing "it" after two steps.

The public RC5 runtime and tag are unchanged. The scoped increment adds
four focused tests and does not change the original 40-case replay outcomes.
