# Sanskrit Computational Language — RC6 development architecture
Author and research owner: Alankar Sukhdev Singh Khara. This is a private research checkpoint, not an RC6 release.

## System boundaries
RC5 remains the published compatibility specification. The development branch contains opt-in RC6 modules; do not change RC5 protocol or infer that RC6's bounded routes support all prose. SCL stores source, typed candidates and evidence; it does not convert ambiguity to a guessed unique meaning. No derivation trace is an execution authorization.

| Layer | Implementation | Input / output and contract |
|---|---|---|
| Inventory and textual registry | g1_registry.py, panini_inventory.py, panini_catalog.py, docs/rc6/g1-source | Selected edition IDs and source metadata, not executed grammar. |
| Sanskrit morphological generation | g2_backend.py, native_backend.py, native_clause_deriver.py; rc6-native/scl-cert-runner/src/main.rs | Typed root, prefix, suffix, gender, number, case, tense, person, voice, or closed S-expression; set of surface variants and actual histories. Unsupported or limit exceeded is not an empty successful grammar derivation. |
| Supplemental typed Pāṇinian operations | panini_*.py; test_cert26 through test_cert31 | Bounded feature/lexical/phonological operations with rule labels and cases. Many are developer diagnostics, not native traces or complete normative implementations. |
| Clause candidate lattice | g3_clause.py, g4_ground.py, sanskrit_clause.py, clause_c3.py/c4.py/c5.py | Structural candidate sets from explicit dictionaries, morphological profiles and host inventories; preserve multiple analyses and unresolved evidence. |
| Sentence and paragraph review | analyzer31.py, workflow.py | Source spans, tentative sentence boundaries, local clause hypotheses, explicit whole-source steps, object references, sequencing and restrictions. Unsupported free prose requests restatement; no arbitrary discourse completeness. |
| Clarification | review.py, analyzer31.resume | Host-authenticated choices bound to source/context/session/snapshot/question and occurrence; conflicting or absent choices remain unresolved. |
| Plan lowering | plan32.compile_plan | Recompute review; preserve links, guards, roles and restrictions; unresolved scope holds. Unsupported effects and unspecified times are gaps. |
| Execution | plan32.execute_read_fixture | Read-only in-memory reference operation, separate host permit, clock, approval callback, snapshot and run ID; never an external tool invocation. |
| Research verification | native_audit32/33, bridge_translate32/33, accent_translate33, gap_index33 | Source fixture translation, repeated raw exact comparison, ledger updates, source-location work queue. Not production parse routes. |

## Native closed request
The runner accepts UTF-8 JSON or JSONL (--jsonl) with mode and a closed expression (or two explicitly raw words for sandhi). dhatu_pada is allowed only on tinanta; chandasi and svaras are explicit flags. A source revision, schema, status, variants and histories are returned; authorized and executed must both be false. The source revision refers to the pinned upstream base, not the exact SCL build. Record the binary SHA-256 and, for a fresh build, Git checkout SHA. No unbounded wildcard, arbitrary Rust execution, or automatic correction of unknown roots. Backend errors, invalid requests and no derivation are distinct.

Example: typed nominal-derived finite verb:

    {"mode":"tinanta","expression":"(tiN (:nAmaDAtu (:prAtipadika rAjan) kyac) (Lat kartari Prathama Eka))","dhatu_pada":"Parasmaipada"}

Nested samAsa inputs carry their member case, number and type. The optional arTa is a meaning constraint, not an instruction to guess one. Explicitly forced ignored-source fixtures remain separate, even when they match exactly. A lexical string in source code or a test name cannot certify a rule.

## Workflow contracts
The English workflow route is intentionally limited. "Have Mina read the budget sheet now. Also have Ali read the document from step 1 now." creates a reference without creating a sequencing edge. "Then" creates a sequencing edge. "If Isa approves this step" scopes approval to that step only; unspecified scope requires restatement. If two documents have the same alias, the compiler requests an occurrence-specific selection. Exact approval, time and permit checks occur after compilation. A confirmation token is not an execution permit. Unknown input holds rather than silently choosing.

## Evidence and release gates
- Initial bounded identifier coverage: 3983/3983 at CERT31.
- Native positive/negative evidence: 2669+1 at CERT32, not independent normative certification. Evidence may be limited to one derivation, context or selected example.
- CERT33 archived replay: 448 newly translated existing fixture rows (120 enabled/328 forced), plus 67 newly inventoried accent method calls. Two fresh invocations of the archived binary, not a fresh compilation.
- Raw exact means complete expected surface set equals all returned surfaces; history reproducibility and actual Ashtadhyayi trace ID required. No filtering or credit for nonexact forms. Forced-source results excluded from enabled coverage.
- Full grammar requires adjudicated rule scope, exceptions/precedence, source and corpus licensing; native trace presence alone is insufficient.
- Unrestricted text cannot always be uniquely disambiguated: context, real-world evidence or a user response can be missing. Release criterion must be calibrated ambiguity preservation and safe abstention, not a guarantee of unique meaning for every arbitrary string.

See RC6_PYTHON_CODE_REFERENCE.md for the deterministic AST-generated API map (signatures, source lines, dependencies and existing docstrings). The map is an inventory, not normative documentation of every function. Source-level comments should describe invariants or reasoning, not restate syntax.
