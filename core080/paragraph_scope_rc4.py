"""Review-time named scopes, targeted default suppression and field witnesses.

All scope targets are explicit planned step IDs. A scope can supply only
inheritable fields; it does not create authority or alter checks at execution.
"""

from collections import defaultdict
from copy import deepcopy

from .grounded088 import canonical


# No caller-supplied whitelist can admit an authority field or an action
# effect. Intersect it with the paragraph's bounded inheritable vocabulary.
_SAFE_FIELDS = frozenset({"actor", "recipient", "at", "schedule", "window", "deadline", "guard"})
_SCOPE_REQUIRED = frozenset({"id", "targets", "set"})
_SCOPE_OPTIONAL = frozenset({"parent", "carry", "except"})
_MAX_SCOPE_MASK_WITNESSES = 4096


def _require(ok, message):
    if not ok:
        raise ValueError(message)


def _id(value):
    return isinstance(value, str) and value.isidentifier()


def _fields(values, allowed, message, *, nonempty=False):
    _require(isinstance(values, list) and (values or not nonempty)
             and all(_id(value) for value in values)
             and len(set(values)) == len(values)
             and set(values) <= allowed, message)
    return values


def _exceptions(value, allowed):
    _require(isinstance(value, list) and len(value) <= 64, "invalid named scope exceptions")
    pairs = set()
    out = []
    for entry in value:
        _require(isinstance(entry, dict) and set(entry) == {"scope", "fields"}
                 and _id(entry["scope"]), "scope exception requires a named source and fields")
        source = entry["scope"]
        fields = _fields(entry["fields"], allowed, "invalid scope exception fields", nonempty=True)
        for field in fields:
            _require((source, field) not in pairs, "duplicate named scope exception")
            pairs.add((source, field))
            out.append((source, field))
    return out


def _mask(record, mode, source):
    record["suppressed_by"].append({"kind": mode, "by": deepcopy(source)})


def collect_scopes(raw_scopes, step_ids, choice, selected, allowed_fields):
    """Return planned scope candidate records ordered by declaration.

    The legacy selector handles target ambiguities with the same dotted key.
    A nested scope can mask the defaults of any ancestor on its own targets,
    either by a field allowlist (carry) or by an exception naming its source.
    Sibling/root defaults are not canceled by a nested scope's ancestor mask.
    An empty resulting field value is never synthesized.
    """
    allowed = set(allowed_fields) & _SAFE_FIELDS
    _require(isinstance(raw_scopes, list) and len(raw_scopes) <= 64, "invalid scope count")
    scopes = {}
    for scope in raw_scopes:
        _require(isinstance(scope, dict) and _SCOPE_REQUIRED <= set(scope)
                 <= (_SCOPE_REQUIRED | _SCOPE_OPTIONAL), "invalid or unsupported scope fields")
        sid = scope["id"]
        _require(_id(sid) and sid not in scopes, "invalid or duplicate scope identifier")
        defaults = scope["set"]
        _require(isinstance(defaults, dict) and set(defaults) <= allowed, "invalid inherited modifier")
        parent = scope.get("parent")
        if "parent" in scope:
            _require(_id(parent) and parent != sid, "invalid parent scope")
        carry = None
        if "carry" in scope:
            _require(parent is not None, "selective carry requires a parent scope")
            carry = set(_fields(scope["carry"], allowed, "invalid selective carry fields"))
        exceptions = _exceptions(scope.get("except", []), allowed)
        _require(defaults or carry is not None or exceptions, "empty scope declares no defaults or masks")
        scopes[sid] = {
            "parent": parent, "carry": carry, "except": exceptions, "defaults": defaults,
            "targets": selected(scope["targets"], step_ids, choice, "scope." + sid),
        }

    lineages = {}

    def lineage(sid, seen):
        if sid in lineages:
            return lineages[sid]
        _require(sid not in seen, "scope parent cycle")
        record = scopes[sid]
        parent = record["parent"]
        if parent is None:
            path = [sid]
        else:
            _require(parent in scopes, "unknown parent scope: " + parent)
            ancestors = lineage(parent, seen | {sid})
            _require(set(record["targets"]) <= set(scopes[parent]["targets"]),
                     "nested scope targets must be contained in parent targets: " + sid)
            path = ancestors + [sid]
        lineages[sid] = path
        return path

    for sid in scopes:
        lineage(sid, set())

    sources = {
        sid: {"kind": "scope", "id": sid, "lineage": lineages[sid], "targets": list(record["targets"])}
        for sid, record in scopes.items()
    }
    # Keep candidate ordering compatible with legacy scopes; containment does
    # not imply precedence between differing active defaults.
    result = defaultdict(lambda: defaultdict(list))
    index = {}
    for sid, record in scopes.items():
        for target in record["targets"]:
            for field, value in record["defaults"].items():
                entry = {"source": deepcopy(sources[sid]), "value": deepcopy(value), "suppressed_by": []}
                result[target][field].append(entry)
                index[target, sid, field] = entry

    # Visit every mask only after the declaration graph and all exact target
    # memberships are fixed. A mask never modifies an underlying scope value.
    mask_count = 0

    def scoped_mask(target, from_scope, field, mode, source):
        nonlocal mask_count
        mask_count += 1
        _require(mask_count <= _MAX_SCOPE_MASK_WITNESSES,
                 "too many named scope suppression witnesses")
        _mask(index[target, from_scope, field], mode, source)

    for sid, record in scopes.items():
        ancestors = lineages[sid][:-1]
        for from_scope, field in record["except"]:
            _require(from_scope in ancestors and field in scopes[from_scope]["defaults"],
                     f"scope exception is not an inherited source/field: {from_scope}.{field}")
            for target in record["targets"]:
                scoped_mask(target, from_scope, field, "scope_exception", sources[sid])
        carry = record["carry"]
        if carry is not None:
            for from_scope in ancestors:
                for field in scopes[from_scope]["defaults"]:
                    if field not in carry:
                        for target in record["targets"]:
                            scoped_mask(target, from_scope, field, "selective_carry", sources[sid])

    return {target: dict(fields) for target, fields in result.items()}


def resolve_fields(step, candidates, choice, allowed_fields):
    """Return (resolved step, per-field witness) without changing inputs.

    When active sources disagree, use the original field scope clarification
    key. Retain every canonically equal matching source, including a local
    literal agreeing with an inherited default. Legacy override still requires
    an explicit local replacement and at least one active inherited source.
    Suppressed candidates remain explicit in the witness.
    """
    allowed = set(allowed_fields) & _SAFE_FIELDS
    step_id = step["id"]
    local = {"kind": "step", "id": step_id, "lineage": [], "targets": [step_id]}
    resolved = deepcopy(step)
    candidates = deepcopy(candidates)
    overrides = _fields(resolved.pop("override", []), allowed, "invalid explicit override")
    _require(set(overrides) <= step.keys(), "invalid explicit override")
    exceptions = _exceptions(resolved.pop("except", []), allowed)

    for sid, field in exceptions:
        matches = [entry for entry in candidates.get(field, []) if entry["source"]["id"] == sid]
        _require(len(matches) == 1 and not matches[0]["suppressed_by"],
                 f"step exception is not an active inherited source/field: {sid}.{field}")
        _mask(matches[0], "step_exception", local)

    for field in overrides:
        active = [entry for entry in candidates.get(field, []) if not entry["suppressed_by"]]
        _require(active, "override requires inherited value")
        for entry in active:
            _mask(entry, "legacy_override", local)

    for field, value in resolved.items():
        if field in allowed:
            candidates.setdefault(field, []).append({"source": deepcopy(local),
                                                    "value": deepcopy(value), "suppressed_by": []})

    provenance = {}
    for field, entries in candidates.items():
        active = [entry for entry in entries if not entry["suppressed_by"]]
        witnesses = {
            "status": "cancelled",
            "selected_sources": [],
            "candidates": entries,
        }
        if active:
            if field in overrides or not any(entry["source"]["kind"] == "scope" for entry in active):
                selection = active[-1]["value"]
                status = "overridden" if field in overrides else "explicit"
            else:
                values = [entry["value"] for entry in active]
                selection = choice.select(
                    "step." + step_id + "." + field + ".scope", "scope conflict", values,
                    "Which active constraint applies to " + step_id + "?",
                )
                status = "resolved" if len({canonical(value) for value in values}) > 1 else "inherited"
            resolved[field] = deepcopy(selection)
            witnesses["status"] = status
            witnesses["value"] = deepcopy(selection)
            witnesses["selected_sources"] = [
                deepcopy(entry["source"]) for entry in active
                if canonical(entry["value"]) == canonical(selection)
            ]
        provenance[field] = witnesses
    return resolved, provenance
