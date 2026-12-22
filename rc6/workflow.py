"""Whole-request analysis for a bounded English workflow grammar, never execution."""
from dataclasses import dataclass
from datetime import datetime
import re

from rc6.review import Document, LIMIT, label_safe, norm

# Disallow structural keywords as entity tokens: a slot cannot consume a clause.
_WORD = r"(?!(?:and|or|then|if|unless|except|before|after|at|to|now|not|approves|only|please|when|until|once|without)\b)[A-Za-z][A-Za-z0-9'-]*"
_NAME = rf"{_WORD}(?: {_WORD}){{0,4}}"
_TIME = r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:Z|[+-][0-9]{2}:[0-9]{2})"
_STEP = re.compile(
    rf"(?:please )?(?:if (?P<approver>{_NAME}) approves(?P<local_scope> this step)?, )?have (?P<actor>{_NAME}) "
    rf"(?P<verb>review|read|draft|email|share|update) (?:the )?(?P<object>document from step [1-9][0-9]*|{_NAME}|it)"
    rf"(?: to (?P<recipient>{_NAME}))?(?: (?:(?P<bound>before|at) (?P<time>{_TIME})|(?P<now>now)))?",
    re.I | re.ASCII,
)
_GROUP = re.compile(rf"only if (?P<approver>{_NAME}) approves both steps, ", re.I | re.ASCII)
_PROHIBITION = re.compile(
    rf"\.[ \t\r\n]+(?:do not|don't) (?P<verb>send|email|share) (?:the )?(?P<object>{_NAME}|it)\.",
    re.I | re.ASCII,
)
_BREAK = re.compile(r";[ \t]+then | and then |\.[ \t\r\n]+Then |\.[ \t\r\n]+Also |;[ \t]+separately ", re.I | re.ASCII)


@dataclass(frozen=True)
class Person:
    key: str
    label: str
    aliases: tuple[str, ...]
    provenance: str


def analyze(source, documents, people, *, session, snapshot):
    """Ground complete parses in a trusted, requester-scoped host snapshot.

    An approval phrase states a dependency; no evidence of approval is inferred.
    Unrecognized structure gets no complete result, and evidence gaps never pick
    an entity. Returned source spans use Python string offsets.
    """
    def result(status, reason=None, steps=(), unresolved=()):
        return {"status": status, "reason": reason, "steps": list(steps),
                "unresolved": list(unresolved), "authorized": False, "executed": False}
    if not (isinstance(source, str) and 0 < len(source) <= LIMIT
            and label_safe(session) and label_safe(snapshot)):
        return result("unsupported", "invalid_input")
    if not source.endswith(".") or not source.isascii():
        return result("unsupported", "outside_workflow_grammar")
    group = _GROUP.match(source)
    matches = []
    start = group.end() if group else 0
    restriction = _PROHIBITION.search(source, start)
    if restriction and restriction.end() != len(source):
        return result("unsupported", "restriction_not_at_end")
    end = restriction.start() if restriction else len(source) - 1
    link = None
    for sep in [*_BREAK.finditer(source, start, end), None]:
        stop = sep.start() if sep else end
        match = _STEP.fullmatch(source, start, stop)
        if not match:
            return result("unsupported", "outside_workflow_grammar")
        fields = match.groupdict()
        if group and fields["approver"]:
            return result("unsupported", "nested_approval_scope")
        transfer = fields["verb"].lower() in ("email", "share")
        if bool(fields["recipient"]) != transfer:
            return result("unsupported", "recipient_scope")
        if fields["time"]:
            try:
                datetime.fromisoformat(fields["time"].upper().replace("Z", "+00:00"))
            except ValueError:
                return result("unsupported", "invalid_timestamp")
        if fields["object"].lower() == "it" and not (matches and link == "then"):
            return result("unsupported", "unbound_pronoun")
        explicit = re.fullmatch(r"document from step ([1-9][0-9]*)", fields["object"], re.I)
        if explicit and int(explicit[1]) > len(matches):
            return result("unsupported", "invalid_explicit_antecedent")
        matches.append((match, fields, link))
        if not sep:
            break
        link = "then" if sep.group().strip().strip(";.").strip().lower() in ("then", "and then") else "independent"
        start = sep.end()

    if group and len(matches) != 2:
        return result("unsupported", "expected_two_steps")
    # There is no safe default antecedent for "it" after multiple steps.
    if restriction and restriction["object"].lower() == "it" and len(matches) != 1:
        return result("unsupported", "unbound_prohibition_target")

    inventories = {"person": tuple(people), "document": tuple(documents)}
    valid = {}
    for kind, records in inventories.items():
        cls = Person if kind == "person" else Document
        valid[kind] = all(isinstance(r, cls) and isinstance(r.aliases, tuple)
                          and r.aliases and all(label_safe(v) for v in
                          (r.key, r.label, r.provenance, *r.aliases))
                          for r in records)
        valid[kind] = valid[kind] and len({r.key for r in records}) == len(records)
    unresolved = []
    steps = []

    def bind(kind, field, match, stepid):
        val = match[field]
        if not val:
            return None
        ref = re.fullmatch(r"document from step ([1-9][0-9]*)", val, re.I) if kind == "document" else None
        if kind == "document" and (val.lower() == "it" or ref):
            return {"inherits_from": int(ref[1]) if ref else stepid - 1,
                    "span": {"start": match.start(field), "end": match.end(field), "text": val}}
        choices = [{"id": r.key, "label": r.label, "provenance": r.provenance}
                   for r in inventories[kind]
                   if norm(val) in map(norm, r.aliases)] if valid[kind] else []
        out = {"span": {"start": match.start(field), "end": match.end(field), "text": val},
               "choices": sorted(choices, key=lambda x: x["id"])}
        if len(choices) != 1:
            unresolved.append({"step": stepid, "field": field,
                               "reason": "multiple_matches" if choices else "missing_evidence"})
        return out

    if group:
        covered_steps = (1, 2)
        group_guard = {
            "kind": "approval", "by": bind("person", "approver", group, 1),
            "scope": "both_steps", "steps": list(covered_steps), "state": "unverified",
            "span": {"start": group.start(), "end": group.end(), "text": group.group()},
        }
    else:
        group_guard = None
    for stepid, (m, f, link) in enumerate(matches, 1):
        approver = bind("person", "approver", m, stepid)
        guard = group_guard or ({"kind": "approval", "by": approver, "scope": "step_only" if f["local_scope"] else "not_specified",
                                "steps": [stepid] if f["local_scope"] else [], "state": "unverified"} if approver else None)
        steps.append({"id": stepid, "action": f["verb"].lower(),
                      "actor": bind("person", "actor", m, stepid),
                      "object": bind("document", "object", m, stepid),
                      "recipient": bind("person", "recipient", m, stepid),
                      "guard": guard, "time": {"kind": f["bound"].lower(), "value": f["time"]}
                      if f["time"] else ({"kind": "immediate", "value": None} if f["now"] else None),
                      "after_step": stepid - 1 if link == "then" else None,
                      "span": {"start": m.start(), "end": m.end(), "text": m.group()}})
    restrictions = []
    if restriction:
        restricted_action = restriction["verb"].lower()
        target = bind("document", "object", restriction, len(steps) + 1)
        restrictions.append({
            "kind": "prohibit", "action": restricted_action, "object": target,
            "span": {"start": restriction.start() + 1, "end": restriction.end(), "text": restriction.group()[1:]},
        })
        # Avoid treating overlapping granting and prohibiting language as resolved,
        # even when grounding is incomplete or the two phrases are paraphrases.
        affected = {"email", "share"} if restricted_action == "send" else {restricted_action}
        for step in steps:
            if step["action"] in affected:
                unresolved.append({"step": step["id"], "field": "restriction",
                                   "reason": "possible_action_prohibition_conflict"})
    return dict(result("needs_clarification" if unresolved else "represented",
                       steps=steps, unresolved=unresolved), session=session, snapshot=snapshot,
                restrictions=restrictions)
