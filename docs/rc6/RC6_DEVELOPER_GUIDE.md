# RC6 developer integration guide

## Installation and stable interfaces

Follow the [root README](../../README.md) for the pinned Python environment and Rust build. Use `rc6.runtime` as the additive public facade. The [machine-readable API inventory](RC6_PUBLIC_API.json) identifies all functions and classes and their defining modules. All 22 RC5 objects are identity-preserved; import from either facade without porting existing callers.

## Full context-bound English example

The following uses a synthetic catalog and reads/reviews a document in an explicit two-step request. No external operation is performed.

```python
from rc6.runtime import (
    context_descriptor_v2, interpret_unified_prose,
    verify_contextual_workflow_v2,
)
from rc6.review import Document
from rc6.workflow import Person

documents = [Document("brief", "Brief", ("brief",),
                      "Tuesday", "1", (), "demo:brief")]
people = [Person("nora", "Nora", ("Nora",), "demo:nora"),
          Person("liam", "Liam", ("Liam",), "demo:liam")]
options = dict(session="demo", snapshot="v1",
               clock="2027-02-10T19:00:00Z",
               zone="America/Vancouver")

source = "Nora, read the brief. Then Liam, review it."
packet = dict(language="english", source=source,
              context=context_descriptor_v2(documents, people, **options))

def ordinary_backend(source, context, annotations):
    return {"source": source}

result = interpret_unified_prose(
    packet, ordinary_backend, documents, people, **options
)
assert result["report"]["route"] == "rc6_contextual_review"
assert not result["backend_called"]
assert verify_contextual_workflow_v2(
    result["report"]["wire"], packet, documents, people, **options
)
assert not result["report"]["authorized"]

free = "Explain whether elegance implies scientific truth."
fallback = interpret_unified_prose(
    dict(language="english", source=free, context={}), ordinary_backend
)
assert fallback["backend_called"]
```

The ordinary callback is intentionally an integration stub. Supply your own ordinary backend to process unrestricted prompts. Use exact supplied catalog records rather than inventing missing identities. For temporal requests, supply a trusted clock and IANA zone; elapsed calendar time is normalized deterministically with pinned tzdata. The full review retains source spans, guards, dependencies and explicit identity bindings. Verification independently replays the source and context.

Run the standalone executable version with `python -B research/rc6/cert97/smoke_public.py`.

## Public API families

### RC5 compatibility (22)

`evaluate`, `resume`, `confirm`, `amend`, `replay_amendments`, `handoff`, `receive`, `execute_authorized_math`, `verify_authorized_math`, `ComputationLedger`, `TransactionalAgentLedger`, `prepare_instruction`, `execute_instruction`, `verify_instruction`, `analyze_prose`, `interpret_prose`, `handoff_prose`, `receive_prose`, `execute_prose`, `resume_prose`, `confirm_prose`, `interpret_guarded_prose`.

### Document review (5)

`analyze_document`, `compile_document`, `verify_document`, `compile_legacy_document`, `verify_legacy_document`.

### Rule taxonomy (3)

`list_alankar_rules`, `resolve_alankar_rule`, `taxonomy_summary`.

### Construction review (4)

`analyze_constructions`, `compile_constructions`, `verify_constructions`, `construction_inventory`.

### Bilingual construction review (5)

`analyze_constructions_v2`, `compile_constructions_v2`, `verify_constructions_v2`, `construction_inventory_v2`, `compare_constructions`.

### Composed review (5)

`analyze_composed`, `compile_composed`, `verify_composed`, `compile_document_v2`, `verify_document_v2`.

### Source variants (2)

`analyze_source_variants`, `verify_source_variants`.

### Sandhi profiles (2)

`analyze_sandhi_profiles`, `verify_sandhi_profiles`.

### Historical review (4)

`analyze_historical_token`, `verify_historical_token`, `analyze_historical_document`, `verify_historical_document`.

### Unified English gateway (2)

`analyze_unified_prose`, `interpret_unified_prose`.

### Contextual workflow CW1 (3)

`context_descriptor`, `compile_contextual_workflow`, `verify_contextual_workflow`.

### Contextual workflow CW2 (3)

`context_descriptor_v2`, `compile_contextual_workflow_v2`, `verify_contextual_workflow_v2`.

## Rule lookup and verification

`list_alankar_rules("clause")` lists the active scoped records; `resolve_alankar_rule("SCL-REF-SELECT")` resolves historical aliases; `taxonomy_summary()` provides counts. For native source variants, sandhi profiles and historical review, use the explicit analysis/verification pairs with the exact source and context. See the [architecture](RC6_ARCHITECTURE.md), [construction specification](RC6_CONSTRUCTIONS.md) and [verification dossier](RC6_VERIFICATION.md).

Review wires are not execution permits. For authorized computation or transactional effects, use the inherited RC5 interfaces and their separate permission checks.
