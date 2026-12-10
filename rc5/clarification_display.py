"""Render a human question without changing the protected clarification packet."""
from datetime import date, datetime
import json
import re


_STEP = re.compile(r"step([1-9][0-9]{0,3})\Z")
_FIELD = "step1.deadline"
_ACTIONS = {"share": "sharing", "read": "reading", "transfer": "transferring"}
_REQUIRED_DEADLINE_FIELDS = {"precision", "value", "zone", "scope"}


def _reject_duplicate_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate key")
        result[key] = value
    return result


def _deadline(option):
    if not isinstance(option, dict) or not isinstance(option.get("answer"), str):
        return None
    answer = option["answer"]
    if len(answer) > 4096:
        return None
    try:
        value = json.loads(answer, object_pairs_hook=_reject_duplicate_keys)
    except (ValueError, RecursionError):
        return None
    if not isinstance(value, dict) or set(value) != _REQUIRED_DEADLINE_FIELDS:
        return None
    scope = value["scope"]
    moment = value["value"]
    zone = value["zone"]
    if (
        not isinstance(scope, list) or not scope or len(scope) > 16
        or not all(isinstance(step, str) and _STEP.fullmatch(step) for step in scope)
        or len(set(scope)) != len(scope) or "step1" not in scope
        or not isinstance(moment, str)
        or not (zone is None or isinstance(zone, str) and re.fullmatch(r"[A-Za-z0-9_/+.-]{1,80}", zone))
    ):
        return None
    try:
        if value["precision"] == "instant":
            if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,9})?(?:Z|[+-][0-9]{2}:[0-9]{2})", moment):
                return None
            datetime.fromisoformat(moment.replace("Z", "+00:00"))
        elif value["precision"] == "date":
            if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", moment):
                return None
            date.fromisoformat(moment)
        else:
            return None
    except ValueError:
        return None
    return (value["precision"], moment, zone), frozenset(scope)


def _trusted_action_names(candidates, labels):
    """Illustrate steps only when every candidate agrees on an allowlisted verb."""
    if not isinstance(candidates, (tuple, list)) or not candidates:
        return {}
    events_for_candidates = []
    for candidate in candidates:
        semantic = candidate.get("semantic") if isinstance(candidate, dict) else None
        if not isinstance(semantic, list):
            return {}
        names = {}
        for row in semantic:
            if not isinstance(row, dict) or not isinstance(row.get("label"), str):
                continue
            label = row["label"]
            predicate = row.get("predicate")
            if label not in names and isinstance(predicate, str):
                names[label] = _ACTIONS.get(predicate)
            else:
                names[label] = None
        events_for_candidates.append(names)
    return {
        label: action
        for label in labels
        if (action := events_for_candidates[0].get(label))
        and all(names.get(label) == action for names in events_for_candidates)
    }


def _phrase(scope, names):
    steps = []
    for label in sorted(scope, key=lambda item: int(_STEP.fullmatch(item)[1])):
        step = f"step {_STEP.fullmatch(label)[1]}"
        steps.append(f"{names[label]} ({step})" if label in names else step)
    if len(steps) == 1:
        return steps[0]
    if len(steps) == 2:
        return "both " + " and ".join(steps)
    return ", ".join(steps[:-1]) + ", and " + steps[-1]


def render_question(preview, candidates=None):
    """Return display text, keeping the signed/wire preview entirely unchanged.

    Candidates, when provided, are the engine's review candidate rows. Cutoff
    identity is the exact protected (precision, value, zone) triple; the
    display never rewrites or decides equality of timestamps/cutoff strictness.
    Unrecognized, malformed or non-scope option pairs retain the legacy text.
    """
    if not isinstance(preview, dict):
        return None
    original = preview.get("question_text")
    if preview.get("status") != "question" or preview.get("field") != _FIELD:
        return original
    options = preview.get("options")
    if not isinstance(options, list) or len(options) != 2:
        return original
    a, b = map(_deadline, options)
    if a is None or b is None or a[0] != b[0] or a[1] == b[1]:
        return original
    first, second = sorted((a[1], b[1]), key=lambda scope: (len(scope), sorted(scope)))
    names = _trusted_action_names(candidates, first | second)
    _, moment, zone = a[0]
    cutoff = f"{moment} ({zone})" if zone else moment
    if first < second:
        return f"Does the {cutoff} cutoff apply only to {_phrase(first, names)}, or to {_phrase(second, names)}?"
    return f"Which steps does the {cutoff} cutoff apply to: {_phrase(first, names)}, or {_phrase(second, names)}?"
