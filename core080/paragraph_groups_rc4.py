"""Resolve finite, snapshot-bound paragraph groups during review.

References to earlier steps mean their planned object IDs, not objects on which
they later run successfully. Guards, dependencies and effects are separate.
"""


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _identifier(value):
    return isinstance(value, str) and value.isidentifier()


def _members(value, available, label):
    _require(isinstance(value, list) and 1 <= len(value) <= 128
             and all(_identifier(member) for member in value),
             f"{label} requires a nonempty list of exact object IDs")
    members = set(value)
    _require(len(members) == len(value), f"{label} contains duplicate object IDs")
    _require(all(member in available for member in members), f"{label} has an unknown member")
    return sorted(members)


def _alternatives(expr, label):
    _require(set(expr) == {"choose"} and isinstance(expr["choose"], list)
             and 1 <= len(expr["choose"]) <= 16, f"invalid {label} alternatives")
    return expr["choose"]


def group_ref(spec, *, objects, prior, choice, key, rule):
    """Return normalized planned IDs, or None if this is not group syntax.

    The group source is an explicit list or a prior resolved step. An optional
    subset names exact members, or lists alternative exact subgroups. The
    quantifier defaults to all; one selects a member. The planner-owned choice
    interface handles uniqueness and records clarification in the reviewed plan.
    """
    if not isinstance(spec, dict) or not ({"group", "group_from"} & spec.keys()):
        return None

    _require(set(spec) <= {"group", "group_from", "subset", "quantifier"}
             and ("group" in spec) != ("group_from" in spec),
             "group expression requires exactly one source and no unsupported fields")

    if "group" in spec:
        members = _members(spec["group"], objects, "explicit group")
    else:
        step = spec["group_from"]
        _require(_identifier(step) and step in prior, "group reference requires an earlier resolved step")
        members = _members(prior[step], objects, "earlier resolved group")

    if "subset" in spec:
        raw = spec["subset"]
        membership = set(members)
        if isinstance(raw, dict):
            subsets = [_members(ids, membership, "subgroup") for ids in _alternatives(raw, "subgroup")]
            members = choice.select(key + ".subset", "subgroup", sorted(subsets),
                                    "Which exact subgroup of the planned objects is intended?")
        else:
            members = _members(raw, membership, "subgroup")

    quantifier = spec.get("quantifier", "all")
    if isinstance(quantifier, dict):
        values = _alternatives(quantifier, "group quantifier")
        _require(all(candidate in ("one", "all") for candidate in values),
                 "invalid group quantifier alternatives")
        quantifier = choice.choice({"choose": sorted(values)}, key + ".quantifier", "quantifier")

    if quantifier == "all":
        return list(members)
    _require(quantifier == "one", "supported group quantifiers are one and all")
    return [choice.select(key, "reference", members, "Which exact member of the planned group?")]
