"""Bounded exact-count and explicit-policy selection from planned snapshot IDs.

Selection produces object IDs only. Independently checked eligibility supplied
for any is not a substitute for downstream approval or authority checks.
"""

from itertools import combinations
from math import comb

MAX_CANDIDATE_SETS = 16
MAX_OBJECTS = 128
ANY_POLICY = "first_by_id"


def _require(ok, message):
    if not ok:
        raise ValueError(message)


def _identifier(value):
    return type(value) is str and value.isidentifier()


def selection_policy(spec, choice, key):
    """Return a policy named in the request or positively confirmed by the user."""
    if "policy" in spec:
        policy = spec["policy"]
    else:
        # Choice.select would silently accept a singleton. Confirmation is
        # deliberately required even when there is only one supported policy.
        policy = choice.confirm(
            key + ".policy", "selection policy", [ANY_POLICY],
            "Which explicit selection policy should choose one independently eligible object?",
        )
    _require(type(policy) is str and policy == ANY_POLICY,
             "unsupported any policy; only first_by_id is supported")
    return policy


def _matching_ids(objects, kind):
    _require(isinstance(objects, dict) and len(objects) <= MAX_OBJECTS,
             "invalid bounded object registry")
    matches = []
    for oid, row in objects.items():
        _require(_identifier(oid) and isinstance(row, dict) and _identifier(row.get("type")),
                 "invalid object registry ID or type")
        if row["type"] == kind:
            matches.append(oid)
    return sorted(matches)


def _id_set(ids, *, required_type, label):
    _require(type(ids) in required_type and len(ids) <= MAX_OBJECTS
             and all(_identifier(oid) for oid in ids),
             f"{label} must be a bounded collection of exact object IDs")
    members = set(ids)
    _require(len(members) == len(ids), f"{label} contains duplicate object IDs")
    return members


def select_cardinality(spec, *, objects, choice, key, eligible_ids=None):
    """Return exact object IDs, or None for any other reference syntax.

    exactly: choose one fixed-size subset. If more than 16 subsets are
    possible, require explicit IDs rather than enumerating or truncating.
    any: choose one object only under a named or explicitly confirmed
    policy using the independently established candidate eligibility pool.
    """
    if not isinstance(spec, dict) or spec.get("quantifier") not in ("exactly", "any"):
        return None

    quantifier = spec["quantifier"]
    if quantifier == "exactly":
        _require({"type", "quantifier", "count"} <= set(spec)
                 <= {"type", "quantifier", "count", "ids"},
                 "exactly requires a type and count, with optional explicit IDs")
    else:
        _require({"type", "quantifier"} <= set(spec) <= {"type", "quantifier", "policy"},
                 "any requires a type and only an optional explicit policy")

    kind = spec["type"]
    _require(_identifier(kind), "cardinality selection requires a valid type identifier")
    matches = _matching_ids(objects, kind)

    if quantifier == "any":
        selection_policy(spec, choice, key)
        _require(eligible_ids is not None, "any requires independently established eligibility")
        eligible = _id_set(eligible_ids, required_type=(list, tuple, set, frozenset), label="eligible IDs")
        _require(eligible <= objects.keys(), "eligibility contains an ID outside the reviewed registry")
        matched = [oid for oid in matches if oid in eligible]
        _require(matched, "no independently eligible objects match the requested type")
        return [matched[0]]

    count = spec["count"]
    _require(type(count) is int and 1 <= count <= MAX_OBJECTS,
             "exactly count must be a strictly positive bounded integer")
    _require(count <= len(matches), "exactly count exceeds matching objects")
    if "ids" in spec:
        chosen = _id_set(spec["ids"], required_type=(list,), label="exactly selection")
        _require(len(chosen) == count, "exactly selection does not match the requested count")
        _require(chosen <= set(matches), "exactly selection contains an ID outside the requested type")
        return sorted(chosen)

    _require(comb(len(matches), count) <= MAX_CANDIDATE_SETS,
             "too many exactly selections; provide explicit IDs of the requested count")
    variants = [list(s) for s in combinations(matches, count)]
    selected = choice.select(
        key, "cardinality", variants,
        f"Which exact set of {count} distinct objects is intended?",
    )
    _require(selected in variants, "exactly answer is not an offered set")
    return list(selected)
