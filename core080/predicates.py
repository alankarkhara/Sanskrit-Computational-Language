"""Read-only queries over verified typed-object histories for a trusted reviewer."""
from core080.typed_objects import replay
from core080.operational_rules import apply_rule


def evaluate(record, trusted_context, owner_keys, authority, query, *, after_step):
    """Step zero denotes the initial signed snapshot. Other indices count attempted steps."""
    if not replay(record,trusted_context,owner_keys,authority):
        raise ValueError("unverified history")
    events=record["events"]
    if type(after_step) is not int or not 0 <= after_step <= len(events):
        raise ValueError("unknown step")
    if not isinstance(query,dict):
        raise ValueError("expected predicate")
    oid=query.get("object")
    if not isinstance(oid,str) or oid not in trusted_context["objects"]:
        raise ValueError("unknown object")
    initial=trusted_context["objects"][oid]
    kind=query.get("predicate")
    if kind=="held_by" and set(query)=={"predicate","object","person"}:
        person=query["person"]
        if person not in trusted_context["people"]:
            raise ValueError("unknown person")
        holders=initial["holders"]
        for event in events[:after_step]:
            if event["object"]==oid and event["status"]=="completed":
                holders=event["holders_after"]
        return apply_rule("held_by",member=person in holders)
    if kind=="is_on" and set(query)=={"predicate","object"}:
        schema=trusted_context["types"][initial["type"]]["state"]
        if schema.get("on")!="boolean":
            raise ValueError("predicate requires a declared boolean on field")
        # RC3 effects observe, share and transfer preserve payload fields.
        return apply_rule("is_on",value=initial["state"]["on"])
    raise ValueError("unsupported predicate or arguments")
