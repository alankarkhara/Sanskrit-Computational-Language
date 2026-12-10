"""RC3 extension for reviewed, finite, sequential document workflows."""
from copy import deepcopy
from dataclasses import dataclass
from typing import Callable
import re
import unicodedata

from core080 import transfer103, verb_defs
from core080.operational_rules import clarification_value, apply_rule

from core080.grounded089 import canonical, signature_ok


@dataclass(frozen=True)
class Action:
    forms: tuple
    recipient: bool
    denied_status: str
    effect: Callable


def deliver(state, actor, document, recipient, documents):
    state["holds"].add((recipient, document))
    return {"recipient": recipient}


def read(state, actor, document, recipient, documents):
    return {"text": documents[document]}


def archive(state, actor, document, recipient, documents):
    state["archived"].add((actor, document))
    return {"archived_by": actor}


# Versioned semantics. Archive marks the actor's copy and retains access.
ACTIONS = {
    "give": Action(("give", "gives", "dadāti"), True, "failed", deliver),
    "read": Action(("read", "reads", "paṭhati"), False, "denied", read),
    "archive": Action(("archive", "archives"), False, "denied", archive),
}
FORMS = {form: name for name, action in ACTIONS.items() for form in action.forms}


def english_steps(source, forms, verbs):
    """Controlled English: explicit actors, document names or it, periods between clauses."""
    clauses = source.strip().removesuffix(".").split(".")
    steps = []
    for clause in clauses:
        custom = verb_defs.parse_clause(clause.strip(), forms, verbs)
        if custom is not None:
            steps.append(custom)
            continue
        match = re.fullmatch(r"(\w+) (\w+) (\w+|the letter)(?: to (\w+))?", clause.strip())
        if not match:
            raise ValueError("unsupported clause: " + clause.strip())
        actor, verb, obj, recipient = match.groups()
        step = dict(actor=actor, verb=verb, object=obj)
        if recipient is not None:
            step["recipient"] = recipient
        steps.append(step)
    return steps


def sanskrit_steps(source):
    """Reuse RC3 nominal analysis for bounded dadāti / paṭhati clauses."""
    clauses = unicodedata.normalize("NFC", source).strip().removesuffix("।").split("।")
    steps = []
    morphology = transfer103.MorphologyEngine(transfer103.LEXICON)
    for clause in clauses:
        words = ["patram" if w == "patraṃ" else w for w in clause.split()]
        demonstrative = "tat" in words
        if demonstrative:
            pos = words.index("tat")
            if words[pos:pos+2] != ["tat", "patram"]:
                raise ValueError("expected tat patram")
            words.pop(pos)
        if not words or words[-1] not in ("dadāti", "paṭhati"):
            raise ValueError("unsupported Sanskrit verb")
        giving = words[-1] == "dadāti"
        required = {"kartā", "karma", "sampradāna"} if giving else {"kartā", "karma"}
        if len(words) != len(required) + 1:
            raise ValueError("unexpected Sanskrit arguments")
        parsed = transfer103.parse_sentence(" ".join(words), morphology=morphology)
        candidates = []
        for analysis in parsed["payload"]["analyses"]:
            roles = {n["role"]:n for n in analysis["nominals"]}
            if set(roles) != required or any(n["vacana"] != "ekavacana" for n in roles.values()):
                continue
            if roles["karma"]["lemma"] != "patra":
                continue
            actor = transfer103.PEOPLE.get(roles["kartā"]["lemma"])
            recipient = transfer103.PEOPLE.get(roles["sampradāna"]["lemma"]) if giving else None
            if actor and (not giving or recipient):
                row = dict(actor=actor, verb=words[-1], object="it" if demonstrative else "the letter")
                if giving:
                    row["recipient"] = recipient
                candidates.append(row)
        if len(candidates) != 1:
            raise ValueError("expected one supported Sanskrit role assignment")
        steps.append(candidates[0])
    return steps


def review(request, documents, people, answers=None, *, definitions=()):
    """Resolve a document or request a choice. Step numbers start at one."""
    forms, verbs = verb_defs.catalog(list(definitions), FORMS)
    available = set(documents)
    steps = english_steps(request, forms, verbs) if isinstance(request, str) else request
    if isinstance(request, dict) and set(request) == {"language", "source"} and request["language"] == "sa":
        steps = sanskrit_steps(request["source"])
    if not isinstance(steps, list) or not steps:
        raise ValueError("expected a nonempty sequence")
    if not documents or any(not isinstance(k, str) or not k.isidentifier() or
                            k in ("it", "the letter") or not isinstance(v, str)
                            for k, v in documents.items()):
        raise ValueError("invalid registry")
    choices = dict(answers or {})
    bound = []
    mentioned = set()
    for index, raw in enumerate(steps, 1):
        verb = forms.get(raw["verb"]) or FORMS.get(raw["verb"])
        if verb is None:
            raise ValueError("unsupported verb: " + raw["verb"])
        fields = {"actor", "verb", "object"}
        if verb in ACTIONS and ACTIONS[verb].recipient:
            fields.add("recipient")
        raw = dict(raw)
        for role, question in (("actor","Who performs this action?"),("recipient","To whom?")):
            if role in fields and role not in raw:
                key = f"{index}.{role}"
                candidates = sorted(p for p in people if role=="actor" or p!=raw["actor"])
                value = choices.pop(key,None)
                if value not in candidates:
                    return dict(state="clarifying", step=index, field=role, answer_key=key,
                                question=question, candidates=candidates)
                raw[role]=value
        if "object" not in raw:
            raw["object"]="the letter"
        args = verbs[verb]["arguments"] if verb in verbs else []
        if set(raw) - {a["name"] for a in args} != fields or raw["actor"] not in people:
            raise ValueError("invalid roles at step " + str(index))
        if "recipient" in raw and (raw["recipient"] not in people or raw["recipient"] == raw["actor"]):
            raise ValueError("invalid recipient")
        obj = raw["object"]
        if isinstance(obj, dict) and set(obj) == {"from_step"}:
            ref = obj["from_step"]
            if type(ref) is not int or not 1 <= ref < index:
                raise ValueError("reference must point to an earlier step")
            oid = bound[ref-1]["object"]
        elif obj in ("it", "the letter"):
            candidates = sorted(mentioned) if obj == "it" else sorted(available)
            if not candidates:
                candidates = sorted(available)
            if len(candidates) == 1:
                oid = candidates[0]
            elif choices.get(str(index)) in candidates:
                oid = choices.pop(str(index))
            else:
                return dict(state="clarifying", step=index, question="Which document?", candidates=candidates)
        elif isinstance(obj, str) and obj in available:
            oid = obj
        else:
            raise ValueError("unknown document")
        mentioned.add(oid)
        step = dict(raw, verb=verb, object=oid)
        for arg in args:
            field = arg["name"]
            key = f"{index}.{field}"
            value = clarification_value(raw, field, choices, key)
            if arg["type"] == "enum":
                valid = value in arg["values"]
            else:
                valid = verb_defs.identifier(value) and value not in available and value != "it"
            if not valid:
                return dict(state="clarifying", step=index, field=field, answer_key=key,
                            question=arg["question"], candidates=arg.get("values", []))
            step[field] = value
            if arg["type"]=="new_document":
                available.add(value)
                mentioned.add(value)
        bound.append(step)
    if choices:
        raise ValueError("unused clarification")
    return dict(state="ready", steps=bound)


def approval_message(context):
    version = "SCL declarative workflow v1" if "definitions" in context else "SCL ordered workflow v1"
    return [version, context]


def execute(context, proofs, owner_keys, authority):
    """One invocation, one synthetic state. All steps require prior success."""
    ctx = deepcopy(context)
    required = {"task_id","request","documents","people","answers","initial_holders","grants"}
    declarative = "definitions" in ctx
    if declarative:
        required.update(("definitions","primitive_grants","translations"))
    if set(ctx) != required or not isinstance(ctx["task_id"], str) or not ctx["task_id"]:
        raise ValueError("invalid workflow context")
    docs, people = ctx["documents"], ctx["people"]
    plan = review(ctx["request"], docs, people, ctx["answers"], definitions=ctx.get("definitions",[]))
    if plan["state"] != "ready":
        raise ValueError("unresolved document")
    message = approval_message(ctx)
    if not signature_ok(authority, ["policy", message], proofs.get("policy")):
        raise ValueError("invalid authority signature")
    for actor in {s["actor"] for s in plan["steps"]}:
        if not signature_ok(owner_keys.get(actor), ["actor", actor, message], proofs.get("actors", {}).get(actor)):
            raise ValueError("invalid actor approval")
    _, verbs = verb_defs.catalog(ctx.get("definitions",[]), FORMS)
    known = set(docs)
    for step in plan["steps"]:
        if step["verb"] in verbs:
            last = verbs[step["verb"]]["body"][-1]
            known.add(step[last["output"]])
    primitive_grants = set()
    for op,actor,source,arg in ctx.get("primitive_grants",[]):
        if op not in ("lookup_translation","create_document") or actor not in people or source not in known or not verb_defs.identifier(arg):
            raise ValueError("invalid primitive grant")
        primitive_grants.add((op,actor,source,arg))
    tables=ctx.get("translations",{})
    if not isinstance(tables,dict) or any(not isinstance(t,dict) or
            any(not isinstance(x,str) or not isinstance(y,str) for x,y in t.items()) for t in tables.values()):
        raise ValueError("invalid translation table")
    working_docs=dict(docs)
    holds = set()
    for actor, oid in ctx["initial_holders"]:
        if actor not in people or oid not in docs:
            raise ValueError("invalid initial holding")
        holds.add((actor, oid))
    grants = set()
    for verb, actor, oid, recipient in ctx["grants"]:
        if (verb not in ACTIONS or actor not in people or oid not in known or
            (recipient not in people if ACTIONS[verb].recipient else recipient is not None)):
            raise ValueError("invalid grant")
        grants.add((verb, actor, oid, recipient))
    state = {"holds": holds, "archived": set()}
    events = []
    proceed = True
    for number, step in enumerate(plan["steps"], 1):
        verb, actor, oid = step["verb"], step["actor"], step["object"]
        recipient = step.get("recipient")
        event = dict(step, step=number, status="blocked")
        if proceed:
            if verb in verbs:
                if (actor,oid) not in holds:
                    event.update(status="denied",reason="missing holding")
                else:
                    result=verb_defs.invoke(verbs[verb],step,working_docs,grants,primitive_grants,tables)
                    event.update(result)
                    if apply_rule("publish_output",status=result["status"]):
                        created=result["result"]
                        working_docs[created["document"]]=created["text"]
                        holds.add((actor,created["document"]))
                proceed=event["status"]=="completed"
            elif (actor, oid) not in holds or (verb, actor, oid, recipient) not in grants:
                event["status"] = ACTIONS[verb].denied_status
                event["reason"] = "missing holding" if (actor, oid) not in holds else "missing permission"
                proceed = False
            else:
                event.update(status="completed", result=ACTIONS[verb].effect(state, actor, oid, recipient, working_docs))
        events.append(event)
    final = {k: [list(pair) for pair in sorted(v)] for k, v in state.items()}
    if declarative:
        final["documents"] = working_docs
    return dict(context=ctx, proofs=deepcopy(proofs), events=events, final=final)


def replay(record, trusted_context, owner_keys, authority):
    try:
        rebuilt = execute(trusted_context, record["proofs"], owner_keys, authority)
        return canonical(rebuilt) == canonical(record)
    except (ValueError, KeyError, TypeError, AttributeError):
        return False
