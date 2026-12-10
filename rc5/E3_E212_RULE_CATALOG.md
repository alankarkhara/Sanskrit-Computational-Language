# Additive review and transport catalog

These are SCL implementation policies, not additional Paninian sutra implementations. Earlier rule catalogs and legacy profiles remain unchanged.

- `RC5-W-CANDIDATE-SOURCE-REPLAY`: replace complete admitted candidate collection with source-replay recipe only if exact status and ordered candidate semantics are reconstructed.
- `RC5-W-CANDIDATE-SUBSET-PRESERVE`: no reconstruction recipe may merge selected/confirmed subset with a larger unconfirmed collection.
- `RC5-W-INDEPENDENT-CONTEXT`: verify reconstructed signed body against independently provided current expected body and source.
- `RC5-W-REVIEW-SCOPE-DISPATCH`: route truth-only and generic guard confirmation through different revalidation policies; scope/schema mismatch holds.

E3 intake, blinding, dataset freezing and scoring are experimental infrastructure, not grammar rules or independent experimental findings.
