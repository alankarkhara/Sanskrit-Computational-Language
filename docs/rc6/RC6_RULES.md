# RC6 rule taxonomy — Pāṇinian grammar and Alankar Rules
Creator: Alankar Sukhdev Singh Khara.

## Rule origins
A Pāṇinian identifier belongs to the selected Aṣṭādhyāyī edition and its
source-backed classical interpretation. An Alankar identifier belongs to SCL
and denotes an extension policy, native function, grouped architectural
policy, local integration policy or assurance record. Classical-linked
adapters describe SCL's local use of classical grammar; the underlying
sūtra remains Pāṇinian. Assurance records are not grammatical transformations.

## Five Alankar families
| Primary family | Taxonomy namespace | Definition | Register entries |
|---|---|---|---:|
| Clause | AL-CLAUSE-* | Typed role binding, local agreement/attachment, predicates, speech force, quantifier binding, local candidate preservation | 24 |
| Sentence | AL-SENTENCE-* | Clause composition, scope, connectives, focus, quantification, polarity, temporal conditions | 31 |
| Paragraph | AL-PARAGRAPH-* | Discourse references, identity and context, cross-sentence scope, whole-document candidate composition | 21 |
| Workflow | AL-WORKFLOW-* | Explicit action/state, ordering/dependency, guarded control, transaction and independent authority | 36 |
| Special | AL-SPECIAL-* | Mathematics, clarification, canonical transport and replay, source/compatibility integration and assurance | 60 |
| **Total** | | One primary assignment per existing record | **172** |

Secondary scopes are lookup tags and do not increase totals. The 172 rows
preserve 128 historical SCL rows and 44 RC6 extensions (five CERT46, ten CERT47 and one CERT71 addition). The origin/record-kind
breakdown is 159 SCL extension records (including inherited native functions
and grouped policies), six classical-linked SCL adapter records and seven
assurance records. This administrative classification is not a count of
independent linguistic laws. An inherited grouped policy can overlap multiple
native functions or other rules. Independent normative certification remains
outstanding.

Example: the local controlled_paninian_person adapter retains reference to
1.4.105/108. Its local SCL implementation is classified under Alankar clause
rules; the referenced classical rules remain in the Pāṇinian register.
Speech identity in discourse, in contrast, is a paragraph-level SCL policy,
not a Sanskrit case ending.

## Identifiers and compatibility
Each canonical taxonomy ID is scope-prefixed and retains the original
identifier in its suffix. Existing CERT44 IDs (AL-LEG-*, AL-SEN-*, etc.),
original RC3/RC4/RC5 identifiers and 11 historical INT cross-references remain
lookup aliases. INT labels can return several related rows, not one proved
equivalent rule. A single row has one primary taxonomy ID. No existing
executable function or SCL expression is renamed.

    from rc6.runtime import list_alankar_rules, resolve_alankar_rule, taxonomy_summary
    counts = taxonomy_summary()
    clause = list_alankar_rules("clause")
    references = resolve_alankar_rule("SCL-REF-SELECT")
    contextual = list_alankar_rules("paragraph", include_secondary=True)

The [machine taxonomy](ALANKAR_TAXONOMY.json) references the exact
[original register](../../research/rc6/cert44/ALANKAR_CONSOLIDATED_REGISTER.json)
by SHA-256. The resolver joins each taxonomy row to original formal
specification, implementation/source anchor, test evidence, dependencies,
limitations and name. A changed historical register fails validation instead
of silently losing classification. No lookup can execute or authorize a rule.

## Maintenance
Run python -B research/rc6/cert45/build_taxonomy.py from project root.
All records need explicit assignment when the register changes. New
grammar operations require separately tested implementation and evidence;
taxonomy edits never increase execution evidence.

CERT46 preserves the frozen 156-row taxonomy and extends the active runtime view with the separately pinned [five-rule register](../../research/rc6/cert46/ALANKAR_CERT46_REGISTER.json). Both canonical and original new IDs resolve.

CERT47 adds a separately pinned [ten-record extension](../../research/rc6/cert47/ALANKAR_CERT47_REGISTER.json); the CERT46 and CERT45 registers remain immutable. The C4 nonfinite integration links to existing 3.4.21 evidence; no new Pāṇinian normative certification.


## Complete RC6 public evidence registers

The [Pāṇinian native evidence register](RC6_PANINIAN_REGISTER.csv) indexes
3,983 distinct ledger identifiers across the eight chapters. The checkpoint
column identifies the first recorded native evidence in the CERT33–40
consolidation rather than the original date of a rule implementation. The
archived Sanskrit Library source-index file contains 8.3.199 where the actual
derivation ledger uses 8.3.119; this exact discrepancy is preserved in the
generator and the published register uses the actual evidence-ledger ID.
No silently substituted source identifier is counted as an exact match.

The [Alankar full register](RC6_ALANKAR_REGISTER.json) contains the 172
active records with their original specifications, implementations, aliases,
evidence and source hashes. Reproduce both and the API inventory with
`python -B research/rc6/cert97/build_public_registers.py --check`.
