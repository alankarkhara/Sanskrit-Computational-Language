"""Typed object workflows over a signed, finite snapshot."""
from copy import deepcopy
from datetime import datetime
from hashlib import sha256
from math import isfinite

from core080.operational_rules import apply_custody, denial_reason, apply_rule
from core080.grounded089 import canonical, signature_ok

SCHEMA = "scl.typed-objects/1"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def fields(value, names):
    require(isinstance(value, dict) and set(value) == set(names), "invalid fields: "+str(names))


def names(items):
    return all(isinstance(x, str) and x.isidentifier() for x in items)


def unique_list(items):
    return isinstance(items, list) and names(items) and len(set(items)) == len(items)


def valid_value(kind, value):
    if kind == "text":
        return isinstance(value, str)
    if kind == "number":
        return type(value) is int or (type(value) is float and isfinite(value))
    if kind == "boolean":
        return type(value) is bool
    if kind == "timestamp" and isinstance(value, str):
        try:
            return datetime.fromisoformat(value).utcoffset() is not None
        except ValueError:
            return False
    return False


def validate_catalog(types):
    require(isinstance(types, dict) and types and names(types), "invalid types")
    for spec in types.values():
        fields(spec, ("state","operations"))
        layout, ops = spec["state"], spec["operations"]
        require(isinstance(layout, dict) and names(layout), "invalid state declaration")
        require(all(k in ("text","number","timestamp","boolean") for k in layout.values()), "unknown field type")
        require(isinstance(ops, dict) and ops and names(ops), "invalid operations")
        for op in ops.values():
            fields(op, ("effect","evidence"))
            require(apply_rule("supported_effect",effect=op["effect"]), "unknown effect")
            require(unique_list(op["evidence"]) and set(op["evidence"]) <= layout.keys(), "invalid evidence projection")


def review(ctx):
    fields(ctx, ("schema","task","types","objects","people","steps","grants","answers"))
    require(ctx["schema"]==SCHEMA and isinstance(ctx["task"],str) and ctx["task"], "invalid task")
    types, objects, people = ctx["types"], ctx["objects"], ctx["people"]
    validate_catalog(types)
    require(unique_list(people) and people, "invalid people")
    require(isinstance(objects, dict) and objects and names(objects), "invalid objects")
    for obj in objects.values():
        fields(obj, ("type","state","holders"))
        require(obj["type"] in types and unique_list(obj["holders"]) and set(obj["holders"])<=set(people), "invalid object")
        spec=types[obj["type"]]
        fields(obj["state"], spec["state"])
        require(all(valid_value(k,obj["state"][f]) for f,k in spec["state"].items()), "invalid state value")
        if any(op["effect"]=="transfer" for op in spec["operations"].values()):
            require(len(obj["holders"])==1 and all(op["effect"]!="share" for op in spec["operations"].values()),
                    "exclusive custody requires one holder and no share operation")
    require(isinstance(ctx["grants"],list), "invalid grants")
    for grant in ctx["grants"]:
        require(isinstance(grant,list) and len(grant)==4, "invalid grant")
        actor,verb,oid,to=grant
        require(actor in people and oid in objects, "unknown grant participant or object")
        ops=types[objects[oid]["type"]]["operations"]
        require(verb in ops, "unsupported grant")
        require((to is None if ops[verb]["effect"]=="observe" else to in people and to!=actor), "invalid grant recipient")
    require(isinstance(ctx["answers"],dict) and isinstance(ctx["steps"],list) and ctx["steps"], "invalid workflow")
    unused=dict(ctx["answers"])
    bound=[]
    for i,step in enumerate(ctx["steps"],1):
        fields_allowed={"actor","verb","object","recipient"}
        require(isinstance(step,dict) and {"actor","verb","object"} <= step.keys() <= fields_allowed, "invalid step")
        actor,verb,ref=step["actor"],step["verb"],step["object"]
        require(actor in people and isinstance(verb,str), "invalid action")
        if isinstance(ref,dict):
            fields(ref, ("type",))
            require(ref["type"] in types, "unknown object type")
            candidates=sorted(oid for oid,obj in objects.items() if obj["type"]==ref["type"])
            require(candidates, "no matching objects")
            if apply_rule("unique_reference",count=len(candidates)):
                oid=candidates[0]
            else:
                key=f"{i}.object"
                oid=unused.pop(key,None)
                if oid not in candidates:
                    return dict(state="clarifying",key=key,question="Which object?",candidates=candidates)
        else:
            require(isinstance(ref,str) and ref in objects, "unknown object ID")
            oid=ref
        typename=objects[oid]["type"]
        ops=types[typename]["operations"]
        require(verb in ops, "verb unavailable for "+typename)
        recipient=step.get("recipient")
        if apply_rule("needs_role",required=ops[verb]["effect"]!="observe",supplied="recipient" in step):
            key=f"{i}.recipient"
            recipient=unused.pop(key,None)
            if recipient not in people or recipient==actor:
                return dict(state="clarifying",key=key,question="To whom?",candidates=[p for p in people if p!=actor])
        require((("recipient" not in step) if ops[verb]["effect"]=="observe" else recipient in people and recipient!=actor),
                "invalid recipient")
        bound.append(dict(actor=actor,verb=verb,object=oid,type=typename,recipient=recipient))
    require(not unused,"unsolicited clarification")
    return dict(state="ready",steps=bound)


def message(ctx):
    return [SCHEMA,ctx]


def execute(context,proofs,owner_keys,authority):
    ctx=deepcopy(context)
    plan=review(ctx)
    require(plan["state"]=="ready","unresolved workflow")
    msg=message(ctx)
    policy_ok=signature_ok(authority,["policy",msg],proofs.get("policy"))
    actors_ok=all(signature_ok(owner_keys.get(actor),["actor",actor,msg],proofs.get("actors",{}).get(actor))
                  for actor in {s["actor"] for s in plan["steps"]})
    require(apply_rule("approved",authority=policy_ok,actors=actors_ok),"invalid workflow approval")
    grants={tuple(g) for g in ctx["grants"]}
    objects=deepcopy(ctx["objects"])
    events=[]
    proceed=True
    for step in plan["steps"]:
        event=dict(step,status="blocked")
        if proceed:
            oid,actor,verb,to=step["object"],step["actor"],step["verb"],step["recipient"]
            obj=objects[oid]
            op=ctx["types"][obj["type"]]["operations"][verb]
            reason=denial_reason(obj["holders"],grants,actor,verb,oid,to)
            if reason:
                event.update(status="denied",reason=reason)
            else:
                before=sorted(obj["holders"])
                obj["holders"]=apply_custody(op["effect"],obj["holders"],to)
                event.update(status="completed",effect=op["effect"],holders_before=before,
                             holders_after=sorted(obj["holders"]), evidence={f:obj["state"][f] for f in op["evidence"]},
                             state_digest=sha256(canonical(obj["state"])).hexdigest())
        proceed=apply_rule("may_continue",status=event["status"])
        events.append(event)
    return dict(context=ctx,proofs=deepcopy(proofs),events=events,final=objects)


def replay(record,trusted_context,owner_keys,authority):
    try:
        rebuilt=execute(trusted_context,record["proofs"],owner_keys,authority)
        return apply_rule("replay_matches",expected=canonical(rebuilt).decode(),actual=canonical(record).decode())
    except (ValueError,TypeError,KeyError,AttributeError,OverflowError):
        return False
