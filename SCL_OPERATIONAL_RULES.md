# Language-defined operational rules in RC3

The normative decision functions are in `language/rc3_rules.scl`. They use the existing strict SCL syntax for typed functions, named roles, conditional expressions and function application. Compile and run them with `python core080_cli.py language/rc3_rules.scl`. The two example outputs are false and denied. The engine calls these same functions on the execution paths listed below. Inspect the machine-readable registry through `core080.rc3.operational_rules()`.

Pāṇinian role analysis supplies bindings in the supported Sanskrit fragment. The SCL delivery_binding function then uses karma and sampradāna to require that the receipt name the selected object and recipient. This binding check is an SCL-authored extension. Structured inputs can supply the same roles directly. SCL rule identifiers are independent of sūtra numbering.

The trusted host supplies observations and primitive operations, including registry membership, signature verification, canonicalization, simulated state, and evidence collection. The native functions decide over those inputs. The host enforces the decision and records the effect. For example, holder_after is evaluated for each candidate holder. A share includes the recipient and existing holders; a transfer includes only the recipient. The state predicates are read-only queries available to trusted reviewers.

| Rule | Language function | Operational meaning | Host binding and test |
|---|---|---|---|
| SCL-REF-SELECT | `unique_reference` | A type selector containing multiple registered IDs requires an explicit choice before execution. | `core080.typed_objects.review`, `validate_objects.py` |
| SCL-REF-IDENTITY | `delivery_binding` | Bind the dependent read and any delivery receipt to the selected document ID. | `core080.sequence104.run`, `validation_rc3/reproduce.py` |
| SCL-ROLE-COMPLETE | `needs_role` | Prompt for a required missing recipient in a typed handover. | `core080.typed_objects.review`, `validate_objects.py` |
| SCL-ARG-PRESERVE | `clarification_conflict` | A clarification can supply a missing declarative argument. A change to an explicit argument requires a revised request. | `core080.operational_rules.clarification_value`, `tests/test_rc3_final.py` |
| SCL-AUTH-SIGN | `approved` | Typed execution requires the authority and all acting principals to approve the same context. | `core080.typed_objects.execute`, `validate_objects.py` |
| SCL-AUTH-OBJECT | `authorization` | Typed operations require possession and an exact actor, verb, object and recipient grant. | `core080.operational_rules.denial_reason`, `validate_objects.py` |
| SCL-TYPE-DISPATCH | `supported_effect` | The registered object type selects the operation, custody effect and evidence fields. | `core080.typed_objects.validate_catalog`, `validate_objects.py` |
| SCL-STATE-CUSTODY | `holder_after` | Observe preserves holders, share adds the recipient, and transfer assigns exclusive custody to the recipient. | `core080.operational_rules.apply_custody`, `validate_objects.py` |
| SCL-SEQ-BLOCK | `may_continue` | In a linear workflow the first unsuccessful action blocks following actions and preserves the successful prefix. | `core080.typed_objects.execute`, `validate_objects.py` |
| SCL-SEQ-READ | `read_status` | In the native sequence failed delivery blocks reading. Read denial preserves an already completed delivery. | `core080.sequence104.run`, `validation_rc3/reproduce.py` |
| SCL-COMP-ATOMIC | `publish_output` | A declared document verb publishes a new document only after every primitive succeeds. | `core080.workflow.execute`, `validate_verbs.py` |
| SCL-VERIFY-REPLAY | `replay_matches` | Rebuild the typed execution from the expected context and public keys and compare its canonical record. | `core080.typed_objects.replay`, `validate_objects.py` |
| SCL-PRED-STATE | `is_on` | is_on reads a declared Boolean on field from a verified snapshot. Observation, sharing and transfer preserve its value. | `core080.predicates.evaluate`, `tests/test_rc3_final.py` |
| SCL-PRED-HOLD | `held_by` | held_by uses initial holdings and completed changes through the requested step. A denied or blocked step leaves the relation intact. | `core080.predicates.evaluate`, `tests/test_rc3_final.py` |
| SCL-PREVIEW | `delivery_status` | For the bounded give/read plan compute expected statuses under supplied policy and valid approvals before execution. | `core080.rc3.preview_request`, `tests/test_policy_preview.py` |

## Use the rules in an SCL program

Place `(upayoga rc3_rules)` immediately after `krama` to import the standard rule functions into an ordinary strict-core SCL program. Call them with `āhvāna` and the declared role names. Function names and argument types are checked when the program compiles. Imported example outputs are excluded. Run:

    python core080_cli.py core080/examples/rc3_handover.scl

The first expression returns true for the selected letter and recipient. The second returns false for a receipt naming the other letter.
