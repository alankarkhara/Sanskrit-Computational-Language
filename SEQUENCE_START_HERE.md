# RC3 give-and-read extension
From this directory install requirements-rc2.txt, then run:

    python demo_sequence.py sequence_evidence/letterA.json sequence_evidence/letterB.json
    python -W error::ResourceWarning -m unittest discover -s tests -q

The two transcripts use the same synthetic registry, permission table, source, task ID and public keys in separate initial worlds. Only the clarification choice differs among the experimental inputs. Each transcript contains a fresh deterministic reconstruction of the sequence, both approvals, a checked transfer receipt, a dependent read result and final mailbox. The selected ID links the clauses. The read policy is keyed by reader and ID. Denial withholds text from the read result even though the simulation's audit evidence contains the synthetic contents. This is a single-run in-memory semantics, with embedded demo trust anchors. The demonstrative is the explicitly licensed phrase tat patram or tat patraṃ. The implementation accepts one giver, one distinct recipient and a matching reader in this two-clause fragment.

The original single-action prototype files are retained. See RC3_START_HERE.md for their independent entry points.
