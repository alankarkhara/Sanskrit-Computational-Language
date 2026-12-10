# RC4 source-checked workflow vocabulary

This local candidate adds lexical data and controlled clause readings, not new core keywords. The registry contains ten workflow verbs or phrases, fourteen noun entries, and two source-linked illustrative phrases. Twelve noun entries are in supported declensions; two i-stems remain reference-only. Open the registry for per-form and per-headword citations:

    python -m grammar.workflow_vocab_rc4

| Concept | Bounded Sanskrit example | What the system may do with it |
|---|---|---|
| Send | preṣayati, preṣayatu | May propose an explicit simulated dispatch to a named recipient; timing, custody, grant and signatures remain required. |
| Receive | pratigṛhṇāti | Read-only analysis; receiving does not imply approval. |
| Read | paṭhati | Compatible with an explicitly authorized observation in the typed simulator. |
| Write | likhati, likhatu | Read-only analysis until the model has a distinct, reviewed state-writing operation. |
| Examine/check | parīkṣate | Selected middle-voice form, not a generic middle inflector or proof verifier. |
| Approve | anumodayati | Authority vocabulary only; no effect and no grant. |
| Decline | pratyākhyāti | Authority vocabulary only; no effect and no grant. |
| Fix a time | kālam niścinoti | Locally selected phrase; does not schedule anything or supply a clock value. |
| Withdraw | pratyāharati | Locally narrowed cancellation meaning; no implicit rollback or erasure. |
| Try again | punar yatate | Locally selected phrase; does not create a retry policy. |

For nouns, documented senses cover a written document, message, sender, recipient, temporal boundary or appointed time, permission, approval, decision, and inspection. Contextual choices for software terms are labelled as SCL meanings, not as historical technical definitions. The exact lexical/corpus/teaching sources are per record. Unsupported inflections still fail closed; no general unbounded Sanskrit inference is inferred from these terms.

## Approval boundary

    python -m grammar.clause_tam_rc4 'rāmaḥ patram anumodayatu'
    python -m grammar.clause_tam_rc4 'patram anumoditam'
    python -m grammar.clause_tam_rc4 'patram anumodayitavyam'
    python paragraph_rc4_cli.py rc4_examples/workflow_send.scl rc4_examples/snapshot_workflow.json

The first three phrases are a directive to approve, a reported approval, and an obligation. A reported approval is not a verified fact; none supplies a signature or creates a grant. Both executable clause forms reject all three, even if a custom predicate declares a conflicting operation. The fourth command reviews a synthetic dispatch; signed execution separately checks the exact route and authorization. A future dispatch statement is not a scheduled action.

The [primary Mahābhārata passage](https://enjoylearningsanskrit.com/scriptures/mahabharata/book-5/chapter-192/verse-3/) attests anumoditam; its example says nothing about authorization. The local gerundive example is distinguished from attested surface tokens in the lexicon. See also [Monier-Williams](https://sanskrit-lexicon.github.io/MWS/) and the [Samskrita Bharati verb tables](https://who.rocq.inria.fr/Ramakrishna.Upadrasta/Sanskrit/AVG-WKND-FILES/SamskritaBharatiHandout-1.pdf#page=6). Signed evidence binds the versioned vocabulary digest as well as the underlying reviewed plan.

Nothing here moves data in an actual external service or schedules or cancels a real action.
