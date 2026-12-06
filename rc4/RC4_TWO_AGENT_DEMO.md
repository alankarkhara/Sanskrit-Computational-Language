# RC4: two software peers, one checked task

Run from the extracted RC4 source tree with the [pinned runtime](RC4_START_HERE.md):

    python -B rc4_peer_demo.py --output ../rc4-peer-transcript.json

Choose a new output path. Add `--case success` for only the first positive
scenario, or run all cases with the command above. The JSON report includes
the actual exchanged frames, decisions, timestamps and signed simulated
execution records. The full `verify_rc4.py` gate runs the same entry point.

## Exchange

1. **Sita** sends the controlled SCL source and the digest of a frozen snapshot.
   **Rama** has the snapshot separately; the request cannot replace it.
2. Rama asks which steps a deadline governs and which document to use. The
   documents have identical text, but distinct identities. Sita checks each
   question against her own review and replies from configured owner intent.
3. Rama proposes a plan digest. Sita independently recomputes it. Only then does
   she supply her signature and the fictional policy authority's signature.
4. Rama adds his participant signature and runs the local simulator. Sita
   independently replays the returned result using the source, answers, pinned
   snapshot and trusted test public keys.

The requester and worker are separate Python processes exchanging canonical JSON
frames over standard input and output. They use the **same** SCL implementation,
not two independently developed interpreters. The outer harness collects the
requester's transcript, not a prewritten dialogue. The program uses public,
deterministically derived demo keys; this is not a production identity system.
An envelope, a sequence number, or a requester's own text does not confer
execution authority.

## Required cases

| Case | Required result |
|---|---|
| Original intent | Select noteB, deadline on send only, 45-minute dependency; both simulated steps complete and replay. |
| Different supported intent | Select noteA, deadline on both steps, 15-minute dependency; both steps complete and replay. |
| Missing grant | With valid signatures, sharing is denied and the dependent read is blocked; that denial record replays. |
| Answer outside the stated alternatives | Reject before proposing or approving a plan. |
| Mismatching plan digest | Requester rejects before signing. |
| Invalid participant signature | No execution result. |
| Changed record | Requester rejects the returned result on replay. |

No LLMs, unrestricted prose, network calls, real document shares or irreversible
actions were used. The next interoperability experiment can replace either peer
with a separate implementation or model adapter while retaining trusted
clarification, approval and replay checks. These seven cases demonstrate the
bounded workflow, not general agent autonomy.
