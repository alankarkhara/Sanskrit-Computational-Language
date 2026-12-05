# SCL RC3 multi-action research prototype

From the extracted directory, run the following with Python 3.12.

    python -m pip install -r requirements-rc2.txt
    python replay_workflow_records.py
    python validate_workflow.py fresh_results
    python replay_workflow_records.py fresh_results
    python -m unittest discover -s tests -q

The first replay uses the two bundled records and their separately saved fixture contexts and public keys. Regeneration creates fresh development signing keys. Compare outcomes across runs. The signatures change. The bundled evidence is a reproducible local experiment and uses synthetic documents.

## Public interface

Use review_workflow, execute_workflow and replay_workflow in core080.rc3. See validate_workflow.py for complete working examples. Review returns the ordered canonical steps or asks which document to use. Supply answers keyed by one-based step number as a string. English accepts period-separated clauses with explicit actors, a supported verb, a document ID, “the letter” or “it”, and a recipient introduced by “to” for giving. For Sanskrit pass a dictionary with language set to sa and source containing danda-separated clauses. The existing nominal analyzer supplies the roles for dadāti and paṭhati. A structured step list can also refer directly to the object of an earlier step using {"from_step": 1}.

## Semantics and scope

All actors approve the versioned workflow context and the authority signs its policy. Each run starts from the explicit holdings and registry in that context. Actors may act on documents they hold when granted the specific permission. Giving delivers a copy. Reading returns its text. Archiving marks the actor's copy and retains their access. These are explicit design choices for this prototype. The first unsuccessful action blocks every later action. Earlier completed actions persist in the shared state. The actors, permissions and initial state are fixed during one run. Replay reconstructs the whole record using separately supplied context and keys.

Action definitions in core080/workflow.py associate verb forms with required recipient roles, permission failure status and effect functions. Adding a verb with a new meaning requires defining its effect and tests. New argument structures need frontend and schema extensions. This version covers sequential document operations. It uses no loops, branching, external side effects or persistent multi-user storage. Grade free-form paragraph comprehension and other verb classes separately.

The historical RC3 release notes and checksums refer to their original baseline. This ZIP is a development extension. Its new evidence is under workflow_results. A zero counterexample count applies to the enumerated checks only.
