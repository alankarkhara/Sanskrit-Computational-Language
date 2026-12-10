"""Public interface for an isolated give-and-read execution and trusted replay."""
from copy import deepcopy
from core080.operational_rules import apply_rule
from core080.english_rc3 import review_english
from core080.sequence104 import compile_sequence, run
from core080.grounded089 import canonical, signature_ok


def submit(source, documents, task_id, *, choice=None, policy=None, signatures=None,
           owner_keys=None, authority=None, language="sa", answers=()):
    """Return a clarification or an execution record. Callers supply signed approvals."""
    if language == "en":
        if choice is not None:
            raise ValueError("select English document IDs through the request or clarification")
        review = review_english(source, documents, task_id, answers)
        if review["state"] != "pending_approval" or signatures is None:
            return review
        giver = review["bindings"]["giver"]
        if not owner_keys or not signature_ok(owner_keys.get(giver), ["English review", review],
                                               signatures.get("english_review")):
            raise ValueError("invalid signed English review")
        record = submit(review["native_source"], documents, task_id, choice=review["plan"]["give"]["choice"],
                        policy=policy, signatures=signatures, owner_keys=owner_keys, authority=authority)
        return dict(record, english_review=review)
    if language != "sa" or answers:
        raise ValueError("unexpected language or clarification answers")
    pending = compile_sequence(source, documents, task_id)
    if choice is None and pending["give"]["state"] == "clarifying":
        return {"state": "clarifying", "candidates": pending["give"]["candidates"]}
    plan = pending if choice is None else compile_sequence(source, documents, task_id, choice)
    _check_approvals(plan, policy, signatures, owner_keys, authority)
    result = run(plan, documents, policy, signatures, owner_keys, authority)
    return deepcopy(dict(plan=plan, pending=pending, documents=documents, policy=policy,
                         signatures=signatures, owner_keys=owner_keys, authority=authority,
                         result=result))


def _check_approvals(plan, policy, signatures, owner_keys, authority):
    giver = plan["give"]["proposal"]["contract"]["requester"]
    if not signatures or not owner_keys or giver not in owner_keys:
        raise ValueError("missing approvals")
    for purpose, key, message in (
        ("owner", owner_keys[giver], ["owner", plan["give"]]),
        ("grant", authority, ["grant", plan["give"]]),
        ("sequence", owner_keys[giver], ["sequence approval", plan]),
        ("policy", authority, ["sequence policy", plan, policy]),
    ):
        if not signature_ok(key, message, signatures.get(purpose)):
            raise ValueError("invalid " + purpose)


def verified_report(event, *, owner_keys, authority, documents, policy, task_id, source, choice=None, language="sa", answers=()):
    """Re-execute against caller-supplied trust context before reporting outcomes."""
    failed = {"verification": "failed"}
    try:
        rebuilt = submit(source, documents, task_id, choice=choice, language=language,
                         answers=answers, signatures=event["signatures"],
                         policy=policy,
                         owner_keys=owner_keys, authority=authority)
        if "result" not in rebuilt or canonical(rebuilt) != canonical(event):
            return failed
        result = rebuilt["result"]
        return dict(verification="verified", document=rebuilt["plan"]["read"]["object_id"],
                    delivery=result["give"]["status"], read=result["read"]["status"])
    except (KeyError, ValueError, TypeError, AttributeError, IndexError):
        return failed


def preview_request(source, documents, task_id, *, policy, language="sa", choice=None, answers=()):
    """Read-only agent tool. Outcomes assume valid approvals and an isolated mailbox."""
    if language == "en":
        review = submit(source, documents, task_id, language="en", choice=choice, answers=answers)
        if review["state"] != "pending_approval":
            return review
        plan = review["plan"]
    elif language == "sa" and not answers:
        plan = compile_sequence(source, documents, task_id, choice)
        if plan["give"]["state"] == "clarifying":
            return {"state": "clarifying", "candidates": plan["give"]["candidates"]}
    else:
        raise ValueError("unexpected language or answers")

    def entries(field, size):
        rows = policy[field]
        if not isinstance(rows, list) or any(
            not isinstance(row, list) or len(row) != size or
            not all(isinstance(item, str) for item in row) for row in rows
        ):
            raise ValueError("invalid permission entries: " + field)
        return {tuple(row) for row in rows}

    give = plan["give"]
    contract = give["proposal"]["contract"]
    oid = contract["object_id"]
    delivery_key = (contract["requester"], give["recipient"], oid)
    read_key = (plan["read"]["reader"], plan["read"]["object_id"])
    deliver = delivery_key in entries("deliver", 3)
    read = read_key in entries("read", 2)
    return dict(state="conditional_preview", document=oid,
                delivery_key=list(delivery_key), read_key=list(read_key),
                delivery=apply_rule("delivery_status",permitted=deliver),
                read=apply_rule("read_status",delivered=deliver,permitted=read))

# Finite, explicitly ordered multi-action workflows.
from core080.workflow import review as review_workflow, execute as execute_workflow, replay as replay_workflow

from core080.typed_objects import review as review_objects, execute as execute_objects, replay as replay_objects

from core080.predicates import evaluate as evaluate_predicate
from core080.operational_rules import list_rules as operational_rules
