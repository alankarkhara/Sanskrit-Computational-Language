"""Explicit bounded scheduling for paragraph plans; no live scheduler or inference."""

from datetime import UTC, datetime, timedelta
from zoneinfo import ZoneInfoNotFoundError

MAX_OCCURRENCES = 32
MAX_OPTIONS = 16
MAX_ELAPSED_SECONDS = 366 * 24 * 60 * 60
MAX_CALENDAR_DAYS = 366


def _iso(epoch):
    return datetime.fromtimestamp(epoch, UTC).isoformat(timespec="seconds")


def resolve_schedule(spec, *, instant, choice, key, clock, events, times, limits=None):
    """Return increasing epoch seconds from a one-shot, window, or recurrence.

    Inputs are structured constraints. A descriptive window name does not supply
    dates or an interpretation. A nonexistent local wall time is not shifted.
    """
    from .paragraph_rc4 import from_wall, ident, req, shape, zone

    def at(expr, suffix):
        value = instant(expr, choice, key + suffix, clock, events, times)
        req(type(value) is int, "instant must be an epoch second: " + key + suffix)
        return value

    def future_occurrence_epoch(value, suffix):
        req(
            1970 <= datetime.fromtimestamp(value, UTC).year <= 2100,
            "recurrence outside supported year range: " + key + suffix,
        )
        return value

    spec = choice.choice(spec, key, "schedule")
    req(isinstance(spec, dict), "schedule needs explicit structured timing: " + key)
    if set(spec) == {"at"}:
        return [at(spec["at"], ".at")]
    if set(spec) == {"start", "recurrence"}:
        r = spec["recurrence"]
        req(
            isinstance(r, dict)
            and set(r) in ({"count", "every_s"}, {"count", "every_days", "zone"}),
            "recurrence needs a finite count and exactly one cadence: " + key,
        )
        count = r["count"]
        req(type(count) is int and 1 <= count <= MAX_OCCURRENCES,
            "recurrence count outside supported range: " + key)
        first = at(spec["start"], ".start")
        if "every_s" in r:
            cadence = r["every_s"]
            req(type(cadence) is int and 1 <= cadence <= MAX_ELAPSED_SECONDS,
                "invalid elapsed recurrence interval: " + key)
            result = [first] + [
                future_occurrence_epoch(first + k * cadence, f".occurrence.{k + 1}")
                for k in range(1, count)
            ]
        else:
            cadence = r["every_days"]
            req(type(cadence) is int and 1 <= cadence <= MAX_CALENDAR_DAYS,
                "invalid calendar recurrence interval: " + key)
            zone_name = r["zone"]
            # Fail with a schedule error even when count is one. Never fall
            # back to host tzdata or accept an untrusted label as a zone.
            req(isinstance(zone_name, str), "invalid recurrence IANA zone: " + key)
            try:
                recurrence_zone = zone(zone_name)
            except (ValueError, ZoneInfoNotFoundError) as error:
                raise ValueError("invalid recurrence IANA zone: " + key) from error
            local = datetime.fromtimestamp(first, recurrence_zone).replace(tzinfo=None)
            result = [first]
            for k in range(1, count):
                wall = (local + timedelta(days=cadence * k)).isoformat(timespec="seconds")
                result.append(
                    from_wall(wall, zone_name, choice, f"{key}.occurrence.{k + 1}")
                )
        req(all(a < b for a, b in zip(result, result[1:])),
            "recurrence does not strictly advance: " + key)
        return result

    if set(spec) in ({"window"}, {"window", "at"}, {"window", "pick"}, {"window", "options"}):
        w = choice.choice(spec["window"], key + ".window", "schedule window")
        shape(w, {"start", "end"}, {"start", "end", "name"})
        req("name" not in w or ident(w["name"]), "invalid window name: " + key)
        lower = at(w["start"], ".window.start")
        upper = at(w["end"], ".window.end")
        req(lower <= upper, "reversed schedule window: " + key)
        if limits is not None:
            limits.update(start=lower,end=upper)
        if set(spec)=={"window"}:
            if lower==upper:return [lower]
            pick=choice.select(key+".placement","deadline placement",["earliest","latest"],
                               "Should this action occur at the beginning or the end of the window?")
            return [lower if pick=="earliest" else upper]
        if "at" in spec:
            resolved = at(spec["at"], ".at")
            req(lower <= resolved <= upper, "time outside schedule window: " + key)
            return [resolved]
        if "pick" in spec:
            policy = spec["pick"]
            req(policy in ("earliest", "latest"),
                "window choice policy must be earliest or latest: " + key)
            return [lower if policy == "earliest" else upper]
        options = spec["options"]
        req(isinstance(options, list) and 1 <= len(options) <= MAX_OPTIONS,
            "invalid schedule option list: " + key)
        evaluated = [at(x, f".option.{i}") for i, x in enumerate(options, start=1)]
        req(all(lower <= x <= upper for x in evaluated),
            "option outside schedule window: " + key)
        candidates = sorted(set(evaluated))
        picked = choice.select(
            key + ".option", "schedule option", [_iso(x) for x in candidates],
            "Which explicit time within the bounded window?",
        )
        return [candidates[[_iso(x) for x in candidates].index(picked)]]

    raise ValueError("unsupported or underspecified schedule: " + key)
