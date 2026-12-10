"""Pure recovery checks for approved, bounded paragraph simulations.

These functions do not schedule an action, consult a clock, grant authority, or
undo an effect. Execution must recheck the exact grant and live simulated
custody before every attempt, including an explicit compensation.
"""

MAX_ATTEMPTS = 5
FAILED_BEFORE_EFFECT = "failed_before_effect"
_MIN_TIME = 0  # 1970-01-01T00:00:00Z
_END_TIME = 4133980800  # 2101-01-01T00:00:00Z (exclusive)


def _check(condition, message):
    if not condition:
        raise ValueError(message)


def normalize_retry(raw, at, latest=None):
    """Freeze all attempt times on the UTC epoch-second timeline.

    `latest` is exclusive, like snapshot validity and paragraph windows. A
    timestamp at the limit is rejected rather than silently losing an attempt.
    """
    if raw is None:
        return None
    _check(isinstance(raw, dict) and set(raw) == {"max_attempts", "delay_seconds"},
           "invalid retry policy fields")
    n, delay = raw["max_attempts"], raw["delay_seconds"]
    _check(type(n) is int and 2 <= n <= MAX_ATTEMPTS, "invalid retry attempt count")
    _check(type(delay) is int and delay > 0, "retry delay must use explicit positive whole seconds")
    _check(type(at) is int and _MIN_TIME <= at < _END_TIME, "retry start outside supported clock range")
    _check(latest is None or type(latest) is int, "invalid retry deadline")
    limit = min(latest, _END_TIME) if latest is not None else _END_TIME
    _check(at + (n - 1) * delay < limit, "retry schedule exceeds time window or snapshot validity")
    return {"max_attempts": n, "delay_seconds": delay,
            "attempt_times": [at + i * delay for i in range(n)]}


def normalize_compensation(raw, current, known_steps):
    """Validate explicit trigger and forward-action references without mutating them."""
    if raw is None:
        return None
    _check(isinstance(raw, dict) and set(raw) == {"if_failed", "undo"}, "invalid compensation fields")
    failed, undo = raw["if_failed"], raw["undo"]
    _check(all(isinstance(s, str) and s.isidentifier() for s in (failed, undo)),
           "invalid compensation step reference")
    _check(failed != undo and current not in (failed, undo), "compensation steps must be distinct")
    _check(failed in known_steps and undo in known_steps, "unknown or forward compensation dependency")
    return {"if_failed": failed, "undo": undo}


def _valid_stamp(stamp):
    # [step ID, object ID, 1-based occurrence, 1-based attempt, UTC epoch second]
    return (
        isinstance(stamp, (list, tuple)) and len(stamp) == 5
        and all(isinstance(s, str) and s.isidentifier() for s in stamp[:2])
        and type(stamp[2]) is int and stamp[2] >= 1
        and type(stamp[3]) is int and 1 <= stamp[3] <= MAX_ATTEMPTS
        and type(stamp[4]) is int and _MIN_TIME <= stamp[4] < _END_TIME
    )


def retry_allowed(policy, attempt, status, stamp, expected_stamp):
    """Fail closed unless a trusted stamp identifies this failure and retry budget remains."""
    return (
        policy is not None and status == FAILED_BEFORE_EFFECT
        and type(attempt) is int and 1 <= attempt < policy["max_attempts"]
        and _valid_stamp(stamp) and _valid_stamp(expected_stamp)
        and stamp[3] == attempt and stamp[4] == policy["attempt_times"][attempt - 1]
        and tuple(stamp) == tuple(expected_stamp)
    )


def compensation_ready(spec, results, object_id=None):
    """Use terminal outcomes only; pure predicate, not execution authorization.

    Prefer singular step IDs for independently validated cross-object triggers.
    A caller with object-specific outcomes can pass a common object ID instead.
    Alternatively, pass the two already projected terminal status strings.
    """
    if spec is None:
        return True
    if isinstance(results, str) or results is None:
        return results == FAILED_BEFORE_EFFECT and object_id == "completed"
    def lookup(step_id):
        key = step_id if object_id is None else (step_id, object_id)
        status = results.get(key)
        return status[0] if isinstance(status, (list, tuple)) and len(status) == 1 else status
    return lookup(spec["if_failed"]) == FAILED_BEFORE_EFFECT and lookup(spec["undo"]) == "completed"
