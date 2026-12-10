# SCL RC3 typed-object research prototype

This extension executes structured plans over objects in a signed snapshot. From the extracted package root on Python 3.12:

    python -m pip install -r requirements-rc2.txt
    sha256sum -c RC3_SHA256
    python validate_objects.py --replay typed_examples/evidence.json
    python validate_objects.py --save fresh_typed.json
    python -m unittest discover -s tests -q

RC3_SHA256 covers the current release payload except itself. TYPED_OBJECTS_SHA256 records the earlier prototype. Verify before writing new results.

## Define types and verbs

Edit typed_examples/types.json in a working copy, or supply your own registry in the context. Each type declares named state fields using text, number, timestamp with time zone, or boolean. Each verb selects a supported effect and lists the fields to emit as evidence. Observe reads state, share adds a holder, and transfer moves exclusive custody. A type using transfer must have one holder and cannot use share. Aliases and new verbs can use these existing effects. New physical actions and new effect classes require implementations.

The public functions core080.rc3.review_objects, execute_objects and replay_objects take the structured context illustrated by fixture() in validate_objects.py. Review accepts exact object IDs or a type selector such as {"type":"Sensor"}. Multiple matching IDs trigger a clarification even when only one is authorized. Missing recipients trigger a separate question. Supply answers using the keys returned by review. A conflicting answer to an explicit ID or recipient prevents execution.

Execution requires a signed authority approval and each acting principal's approval for this context, including the definitions, observations, grants and clarification answers. Permissions bind actor, verb, object ID and recipient. A denial blocks subsequent steps and preserves prior effects. Replay recomputes the record using the caller's expected context and public keys. In the saved demonstration these are fixtures. Provenance labels and sample values are supplied by the simulator. Hardware origin, physical custody and live device I/O are outside this experiment.

The typed-object interface uses structured action records. The existing Sanskrit/English document workflows and declarative text pipelines remain available through their original APIs. This prototype does not parse sensor instructions in unrestricted natural language. See the earlier capacity audit for the legacy declarative clarification issue.

## Example

The plan gives letterB to Rama, reads it, transfers sensor17 to Rama, then reads it. Both sensors start with the same sample. In the successful case the final read reports value, unit, capture time and source. Removing only Rama's read grant for sensor17 denies the read although the grant for sensor18 still exists. The completed custody transfer persists. The study also defines a third type, Switch, and the inspect operation using data alone. The two stored records can be replayed without generating fresh keys.
