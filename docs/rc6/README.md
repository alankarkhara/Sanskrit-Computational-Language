# Sanskrit Computational Language (SCL) — RC6 documentation

Creator and research owner: Alankar Sukhdev Singh Khara. Public RC6 research release candidate. RC5 public specification and API remain unchanged.

[Release notes](RC6_RELEASE_NOTES.md) · [Developer guide](RC6_DEVELOPER_GUIDE.md) · [Public API](RC6_PUBLIC_API.json) · [Pāṇinian register](RC6_PANINIAN_REGISTER.csv) · [Alankar register](RC6_ALANKAR_REGISTER.json).

## Current architecture — read in this order

1. [Architecture](RC6_ARCHITECTURE.md) — rule systems, runtime and authority boundary.
2. [Rule taxonomy](RC6_RULES.md) — five Alankar scopes, identifiers, historical aliases, origin and limitations.
3. [File map](RC6_FILE_MAP.md) — runtime, compatibility code, research and data.
4. [Verification](RC6_VERIFICATION.md) — reproducible tests and release gates.
   [Release acceptance contract](RC6_RELEASE_GATES.md) — mandatory CERT49 gate criteria and evidence review.
   [CERT85 native historical inflection](../../research/rc6/cert85/README.md) — opt-in preselected stem profiles and parity.
   [CERT84 development consolidation and gate replay](../../research/rc6/cert84/README.md) — preserves original strict criteria.
   [CERT83 final residual-case accounting](../../research/rc6/cert83/README.md) — separate strict, exploratory and encoding-counterfactual results.
   [CERT82 productive Vedic ending research](../../research/rc6/cert82/README.md) — bounded inflection and exploratory alternatives.
   [CERT81 historical inflection proxy replay](../../research/rc6/cert81/README.md) — source-conditioned diagnostic lane, no strict claim.
   [CERT80 historical inflection and competing readings](../../research/rc6/cert80/README.md) — strict and diagnostic results kept separate.
   [CERT79 intensive inflection and historical morphology](../../research/rc6/cert79/README.md) — fixed-row preservation and separate competing analyses.
   [CERT78 source-bounded Vedic morphology and alternate-analysis evidence](../../research/rc6/cert78/README.md) — frozen raw audit and separate competing analysis.
   [CERT77 Vedic morphology and fixed-row audit](../../research/rc6/cert77/README.md) — opt-in source-attested routes and residuals.
   [Source-scoped forced regression gate](../../research/rc6/cert76/README.md) — fresh historical replay and bounded corrected obligations, distinct from normative and release gates.
5. [Python code reference](RC6_PYTHON_CODE_REFERENCE.md) — detailed generated inventory, not a public API guarantee.

6. [Construction inventory and bounded embedding](RC6_CONSTRUCTIONS.md) — current CERT48 composition and CERT47 grammar and replay profile, with CERT46 compatibility.

## Machine-readable provenance

- [Alankar taxonomy](ALANKAR_TAXONOMY.json) is the canonical scope index.
- [Original consolidated register](../../research/rc6/cert44/ALANKAR_CONSOLIDATED_REGISTER.json) supplies unchanged specifications, original source locations, evidence, limitations and aliases. The taxonomy binds its SHA-256.
- [Pāṇinian selected source](g1-source/README.md) supplies edition and licensing context. Individual historical inventories (C2–C5) are snapshots, not the current cumulative evidence ledger.
- [Historical research checkpoints](../../research/rc6/) retain the original evidence and reproduction scripts. They are not competing current specifications.

[CERT86 historical token/document review](../../research/rc6/cert86/README.md) — exact-source native historical hypotheses with no semantic or execution authorization.

[CERT87 source fixture bridge](../../research/rc6/cert87/README.md) — closed constructor expansion, separate raw and forced replay evidence.

[CERT88 source-scoped comparison and nested constraints](../../research/rc6/cert88/README.md) — separate strict and conditional evidence, explicit intermediate-base pins.

Public developer entry point: **rc6.runtime**. Existing rc5.runtime calls
remain valid. Do not use test helpers as public application interfaces.

[CERT89 bridge identity reconciliation and Vedic strict residual ledger](../../research/rc6/cert89/README.md) — original denominators retained; source enum identity repair awaits fresh pinned replay.

[CERT90 closed bridge expansion and Vedic root-candidate audit](../../research/rc6/cert90/README.md) — distinct plan, archived replay, and fresh strict-corpus evidence.

[CERT91 explicit source constructors, compound assertions, and Vedic root routes](../../research/rc6/cert91/README.md) — closed native requests; separate archived and fresh verification.

[CERT92 final bridge identity inventory and historical lexical alternatives](../../research/rc6/cert92/README.md) — complete source identity accounting, separate executable-plan and strict evidence.

[CERT93 source reconciliation and bounded trace audit](../../research/rc6/cert93/README.md) — separate strict corpus, diagnostic native replay, and release obligations.

## Additive English intake (CERT94)

Use `rc6.runtime.interpret_unified_prose(packet, ordinary_backend, ...)`
to attempt the RC6 document coordinator before the original RC5 fallback.
The legacy API remains unchanged. New whole-document output requires
replay verification; partial findings remain separately labeled, original
English fallback and callback inputs remain unchanged, and no review grants
authority. See [CERT94 contract and replay results](../../research/rc6/cert94/README.md).

## Typed contextual direct-request review (CERT95)

A host may supply its scoped `Document` and `Person` inventory and a
`context_descriptor(...)` as the exact packet context. The unified English
gateway can then return a replay-verified SCL-CW1 bounded review for supported
direct requests, including version/day qualifiers and explicitly ordered
sentences. Unknown context and ambiguity still use unchanged fallback.
This is an opt-in review representation, never a permit. See
[CERT95 contract and frozen evaluation](../../research/rc6/cert95/README.md).

## Research preview and CERT96

See [RC6 research preview](RC6_RESEARCH_PREVIEW.md) for limited scope,
reproduction instructions and the disposition of all twelve strict release
gates. SCL-CW2 adds explicit nested approvals, negative requests, temporal
conflict review, pinned local-calendar time, and prior-step references.
It is opt-in and non-authorizing. [CERT96 contract](../../research/rc6/cert96/README.md).
