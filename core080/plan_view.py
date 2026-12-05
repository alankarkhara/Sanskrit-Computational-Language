"""Pre-execution, read-only projection of a compiled give-and-read plan."""
from core080.sequence104 import compile_sequence


def describe_plan(plan, documents, policy):
    give = plan["give"]
    rebuilt = compile_sequence(plan["source"], documents, give["task_id"], give["choice"])
    if rebuilt != plan or give["state"] != "proposed":
        raise ValueError("a resolved and reproducible plan is required")
    contract = give["proposal"]["contract"]
    giver, oid = contract["requester"], contract["object_id"]
    recipient, reader = give["recipient"], plan["read"]["reader"]
    return {
        "schema": "scl.give-read.preview/1",
        "give": {"agent": giver, "object": oid, "recipient": recipient,
                 "route_in_delivery_policy": [giver, recipient, oid] in policy["deliver"]},
        "read": {"agent": reader, "object": plan["read"]["object_id"],
                 "reader_object_in_read_policy": [reader, oid] in policy["read"],
                 "requires": plan["read"]["depends_on"]},
    }
