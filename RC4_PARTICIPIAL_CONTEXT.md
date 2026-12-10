# Participial context and the locative absolute

This bounded addition to the RC4 causal reviewer separates a stated reason,
a purpose, an accompanying circumstance and an independent background
event. All are readings of the source, not verified real-world events.

| Input | Review label |
|---|---|
| śayānāḥ bhuñjate yavanāḥ | Reclining is an accompanying circumstance of eating. |
| harim paśyan mucyate | Seeing Hari is presented as a reason for release. The person is not named. |
| arjayan vasati | Earning is presented as the purpose of staying. |
| saḥ goṣu duhyamānāsu gataḥ | While the cows were being milked, he left. The cows are patients of the background event, not performers or subjects of the departure. The milker and the identity of “he” are not inferred. |
| goṣu dugdhāsu āgataḥ | Return against a completed-in-the-text milking background, not evidence that milking occurred. The participant noun is made explicit here for the bounded fixture. |

The first three illustrate the role of context under
[3.2.124](https://www.sanskritlibrary.org/grammatical/data/A.3.2.124.html)
and [3.2.126 and its commentaries](https://sanskritdocuments.org/~sanskrit/learning_tools/ashtadhyayi/vyakhya/3/3.2.126.htm).
The last two use
[2.3.37](https://www.sanskritlibrary.org/grammatical/data/A.2.3.37.html);
see the [documented cow-milking example](https://sanskrit.uohyd.ac.in/faculty/amba/PUBLICATIONS/Student_Thesis/Preeti_MPhil.pdf#page=52).
These are fixed source-linked participial forms with bounded participants.
For an admitted but unresolved pairing (e.g. `harim paśyan gacchati`),
the tool asks about the relation. The reported alternatives are clarification
options, not proof that both interpretations are attested. Unlicensed pairings,
case mismatches, and mixed constructions are rejected. This is not a
general participle or genitive-absolute grammar.

    python -B -m grammar.causal_roles_rc4 'saḥ goṣu duhyamānāsu gataḥ'
    python -B rc4_context_peer_demo.py --output ../context-peer-transcript.json

In the second command the verifier sends a pinned source digest. A separate
Python process computes the review and responds with the structured evidence.
The verifier independently reruns the same engine on the pinned source and
requires exact agreement. In five honest cases (including one unresolved
reading), the evidence replays. In the negative case, changing a background
event into a stated reason and recomputing the report checksum still fails
replay. The six scenarios use the same SCL engine, not two independent
implementations or two LLMs. This is not authentication or approval to act.
