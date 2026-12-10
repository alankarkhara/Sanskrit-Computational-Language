# RC4 extended paragraph rules

This is a revised local RC4 candidate, not a second public release or an RC5. It adds schedule placement and recurrence, precise quantity guards, group references, and recovery to the same controlled paragraph engine. The native SCL and structured JSON surfaces are equivalent. The examples below are domain-specific workflows, not unrestricted English/Sanskrit parsing.

## Time: bounded windows rather than guesses

A phrase like “around 9” is not permission to invent how wide the window is. A translator must supply explicit bounds or ask for them. For an exact window with no chosen placement, review asks “earliest or latest?”; a translator may instead give finite eligible times for a human to select. A schedule's deadline endpoints are inclusive to whole seconds. The original inherited paragraph validity-window construct is half-open; when both apply, both constrain execution and the entire reserved retry schedule.

| Native SCL | Meaning |
|---|---|
| (kālakrama (kālasīmā "2026-12-07T17:00:00Z" "2026-12-07T18:00:00Z")) | Placement must be clarified. |
| (kālakrama (kālasīmā "2026-12-07T17:00:00Z" "2026-12-07T18:00:00Z" latest)) | Explicitly select the latest permitted instant. |
| (kālakrama (āvṛtti "2026-12-07T17:00:00Z" 3 3600)) | Three occurrences spaced by 3,600 elapsed seconds. |
| (kālakrama (āvṛtti (deśakāla "2026-12-07T09:00:00" "America/Vancouver") 3 1 "America/Vancouver")) | Three occurrences on successive local dates, pinned to civil time. |

The occurrence count is 1–32; an open-ended repeating task is not accepted. Repeated wall times request a fold choice, and nonexistent times are rejected. A single-action time anchor cannot refer to a recurring action without a designated occurrence; this revision rejects that form rather than picking one. Real event timestamps and pins belong in the independently trusted snapshot. The simulator never schedules a real task.

## Quantities: dimensions, comparison, tolerance

Trusted quantities use a tagged literal, e.g. {"kind":"quantity","value":"1.25","unit":"m"}. Values are bounded exact decimals; conversion uses rational arithmetic and never silently rounds. For example, (śarta (parimāṇaśarta depth ge (parimāṇa 125 cm))) accepts 1.25 m against a 125 cm threshold. The operator approx requires an explicit same-dimension tolerance; the boundary is inclusive. Every measurement used in a guard is tied to the signed snapshot. A missing fact asks for trusted evidence; incompatible dimensions or invalid units reject.

Current registry: lengths mm/cm/m/km; durations ms/s/min/h; mass mg/g/kg; volume mL/L; pressure Pa/kPa/bar; ratios 1 and %. Currency, affine units (such as °C), compound units, and externally sourced measurements are not supported in this fragment. The native quantity_matches rule applies the comparison to signs obtained by exact host-side unit normalization.

## Groups: planned members vs. successful members

Use (karma (samūha noteA noteB)) to declare exact group members, (karma (tatsamūha deliver)) to reuse a prior planned group, (karma (tatsamūha deliver (sūcī noteB))) for an explicit subgroup, or (karma (siddhasamūha deliver)) for only members whose prior actions actually completed. A group expression can specify one/all, with a targeted question when a singular member is not identified. The successful-member variant binds the signed set of possible actions up front; terminal outcomes only filter that set, never add an object or bypass that object's own grant. For a recurring source, every occurrence for that object must have completed. A failed member cannot be replaced by a content-identical object.

## Recovery: retry is not compensation

A retry declaration (punarprayatna (punar 3 60)) reserves at most three attempts total, each separated by 60 seconds. Retries are limited to exact, trusted synthetic stamps of known failure before any effect; a stamp includes step ID, object ID, occurrence, attempt, and UTC epoch second. Never retry a denial, ambiguity, unknown outcome, or completed attempt. Each attempt independently checks current simulator custody and the exact signed grant. All potential slots must fit the chosen window, snapshot validity, and dependency ordering.

A clause such as (pratikriyā (nivartana second first)) means: run this separate operation only if second ended in a known pre-effect failure and first completed. The operation must explicitly transfer the same object in the opposite direction; it has its own grant and signature. It skips if a later completed custody action has changed that object, even if custody eventually returned to the same person. No implicit rollback, deletion of previous records, atomic batch transaction, or reversal of an external action is claimed.

## Run it

    python -m pip install -r requirements-rc4.txt
    python paragraph_rc4_cli.py rc4_examples/extended.scl rc4_examples/snapshot_extended.json
    python rc4_demo.py --output /tmp/scl-rc4-demo
    python verify_rc4.py

The prior English pilot and the RC3 deposit remain distinct. Independent bilingual natural-language evaluation is still necessary before claiming coverage outside controlled SCL and user-reviewed translations.
