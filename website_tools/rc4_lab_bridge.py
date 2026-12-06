"""Review-only adapter. All public input is data, never Python or SCL source code."""
from datetime import date, time
from hashlib import sha256
import json
import re
from pathlib import Path

from core080.english_prose_rc4 import _RX, _normalize, _symbol, normalize_surface, sources, translate
from core080.english_surface_rc4 import SurfaceIssue
from core080.workflow_clarification_rc4 import (
    _questions, confirm, dialogue, group_paragraphs,
)
from core080.grounded089 import canonical

OPERATIONS = {"observe": "read", "share": "give", "transfer": "transfer"}
SNAPSHOT = Path(__file__).resolve().parent / "rc4_examples/snapshot.json"

def parser_trace(report, reply, answers):
    """Read the pinned engine's witnesses and replay its exact menu projection.

    This is display-only. The authoritative dialogue has already validated the
    ordered answers; no trace data can authorize a workflow.
    """
    groups = group_paragraphs(report["candidates"])
    for answer in answers:
        question, values = _questions(groups, report["translation_digest"])
        assert question["id"] == answer["question_id"]
        option = next(o for o in question["options"] if o["id"] == answer["option_id"])
        match = canonical(option["value"])
        groups = [g for g, v in zip(groups, values, strict=True) if canonical(v) == match]
    assert len(groups) == reply["remaining_meanings"]
    remaining = []
    for group in groups:
        label = group["labels"][0]
        reading = report["candidates"][label]
        witnesses = [
            {"step": step.get("step"), **witness}
            for step in reading["steps"] for witness in step.get("witnesses", [])
        ]
        witnesses += reading.get("scope_witnesses", [])
        witnesses.sort(key=lambda w: (w.get("source_span", {}).get("start", 0),
                                       w.get("source_span", {}).get("end", 0)))
        remaining.append({"label":label,"aliases":group["labels"],
                          "native":reading["native"],"witnesses":witnesses})
    out = {"remaining":remaining,"source_sha256":report["source_sha256"]}
    if report.get("code"):
        out["diagnostic"] = {k:report[k] for k in ("code","source_span","message") if k in report}
    return out

_DATE_ONLY = re.compile(r"\b(?:at|on)[ \t]+(?P<day>[0-9]{4}-[0-9]{2}-[0-9]{2})(?=$|[ \t.?!;,])", re.I | re.ASCII)


# Lab-only recovery: keep the matching source span until the user supplies or
# accepts an explicit replacement. The tagged workflow engine is unmodified.
_SLOT = re.compile(r"\b(?:at[ \t]+(?P<clock>[0-9]{2}:[0-9]{2}(?::[0-9]{2})?)"
                   r"|(?P<now>(?:right[ \t]+)?now)|(?P<relative>today|tomorrow))"
                   r"(?=$|[ \t.;?])", re.I | re.ASCII)
_MONTHS = {name.lower()[:3]: i for i, name in enumerate(
    "January February March April May June July August September October November December".split(), 1)}
_NAMED_DATE = re.compile(
    r"\bon[ \t]+(?P<month>January|February|March|April|May|June|July|August|September|October|November|December"
    r"|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[ \t]+(?P<day>[0-9]{1,2}),[ \t]+(?P<year>[0-9]{4})"
    r"(?=$|[ \t.;?])", re.I | re.ASCII)


def _match_timed(shape, terminator):
    """Check the tagged English grammar's shape without translating a time."""
    try:
        units, _, _ = normalize_surface(_normalize(shape, 0), terminator)
    except SurfaceIssue:
        return None
    return _RX.fullmatch("".join(unit[0] for unit in units))


def timing_clarification(source, report):
    """Recognize an incomplete schedule without producing a timed candidate."""
    if report.get("code") not in ("unsupported_clause", "time", "share_trigger_time"):
        return None
    where = report.get("source_span")
    if not where:
        return None
    end = next((end for start, end, covered in sources(source)
                if (start, covered) == (where["start"], where["end"])), None)
    if end is None:
        return None
    fragment = source[where["start"]:end]
    terminator = source[end:where["end"]]
    for match in _DATE_ONLY.finditer(fragment):
        day = match["day"]
        shape = fragment[:match.start()] + "at " + day + "T00:00:00Z" + fragment[match.end():]
        if not _match_timed(shape, terminator):
            continue
        start, end = where["start"] + match.start(), where["start"] + match.end()
        span = {"start": start, "end": end, "text": source[start:end]}
        try:
            date.fromisoformat(day)
        except ValueError:
            return {"kind": "invalid_date", "date": day, "source_span": span}
        return {"kind": "date_without_clock", "date": day, "source_span": span}
    # Test the shape, not a pretend time, and only recover a span that fits
    # the scheduling slot. Extra words (e.g. "now or tomorrow") still fail.
    marker = "at 2000-01-01T00:00:00Z"
    for pattern in (_SLOT, _NAMED_DATE):
        for token in pattern.finditer(fragment):
            if not (m := _match_timed(fragment[:token.start()] + marker + fragment[token.end():], terminator)) or m["when"] != marker:
                continue
            start, stop = where["start"] + token.start(), where["start"] + token.end()
            span = {"start": start, "end": stop, "text": source[start:stop]}
            if pattern is _NAMED_DATE:
                try:
                    day = date(int(token["year"]), _MONTHS[token["month"].lower()[:3]], int(token["day"]))
                except ValueError:
                    return {"kind": "invalid_date", "date": token[0].strip()[3:], "source_span": span}
                return {"kind": "date_without_clock", "date": day.isoformat(), "source_span": span}
            if token["clock"]:
                try:
                    time.fromisoformat(token["clock"])
                except ValueError:
                    return {"kind": "invalid_clock", "clock": token["clock"], "source_span": span}
                return {"kind": "clock_without_date", "clock": token["clock"], "source_span": span}
            if token["relative"]:
                return {"kind": "relative_without_clock", "relative": token["relative"].lower(), "source_span": span}
            snapshot = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
            return {"kind": "explicit_now", "snapshot_reference": snapshot["reference"], "source_span": span}
    # Fill only the grammar's time slot for recognition. The shape marker is
    # never sent to translate, dialogue, review, or returned as a schedule.
    trimmed = fragment.rstrip()
    tails = re.finditer(r"[ \t]+(?=before |after (?:step |the share\b))", trimmed, re.I)
    for pos in [m.start() for m in tails] + [len(trimmed)]:
        shape = trimmed[:pos] + " " + marker + trimmed[pos:]
        match = _match_timed(shape, terminator)
        if not match or match["when"] != marker:
            continue
        frame = {key: match[key] for key in ("actor", "verb", "object", "recipient")}
        actor, verb, obj, recipient = frame.values()
        prep = (match["preposition"] or "").lower()
        if not actor or not (_symbol(actor) or actor.lower() == "the same actor"):
            continue
        if prep != {"read": "", "share": "with", "send": "to", "transfer": "to"}[verb.lower()]:
            continue
        if recipient is not None and not _symbol(recipient):
            continue
        snapshot = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
        names = {name.casefold(): name for name in snapshot["objects"]}
        suggestion = names.get(obj.casefold())
        person = next((name for name in snapshot["people"] if name.casefold() == actor.casefold()), None)
        return {"kind": "no_schedule", "frame": frame, "source_span": where,
                "insert_at": where["start"] + pos, "snapshot_reference": snapshot["reference"],
                "object_id_hint": suggestion if suggestion != obj else None,
                "actor_id_hint": person if person != actor else None}
    return None


_READ_STATUS = re.compile(
    r"[ \t\r\n\u00a0]*(?:has|did)[ \t\u00a0]+(?P<actor>[A-Za-z_][A-Za-z0-9_]{0,63})"
    r"[ \t\u00a0]+(?:(?:already|not)[ \t\u00a0]+)?(?P<verb>read)[ \t\u00a0]+(?P<object>[A-Za-z_][A-Za-z0-9_]{0,63})"
    r"(?:[ \t\u00a0]+(?:already|yet))?[ \t\u00a0]*[?.\uff1f]?[ \t\r\n\u00a0]*", re.I | re.ASCII,
)
_DRAFT_WRAPPER = re.compile(
    r"(?:(?:could|would)[ \t]+you[ \t]+(?:please[ \t]+)?have[ \t]+"
    r"(?P<polite>[A-Za-z_][A-Za-z0-9_]{0,63})[ \t]+(?P<request>(?:read|share|transfer|send)[ \t]+[^?!.;\r\n]+)\?"
    r"|(?P<direct>[A-Za-z_][A-Za-z0-9_]{0,63}),[ \t]+(?P<directive>(?:read|share|transfer|send)[ \t]+[^?!.;\r\n]+)\.?"
    r"|(?P<exclaim>(?:please[ \t]+)?have[ \t]+[A-Za-z_][A-Za-z0-9_]{0,63}[ \t]+"
    r"(?:read|share|transfer|send)[ \t]+[^?!.;\r\n]+)!)", re.I | re.ASCII)


def wording_suggestion(source, report):
    """Offer a rewrite, not an automatically authorized interpretation."""
    if report.get("code") not in ("unsupported_clause", "unsupported_character"):
        return None
    line = source.strip()
    if m := _DRAFT_WRAPPER.fullmatch(line):
        if m["exclaim"]:
            revised = m["exclaim"] + "."
        else:
            revised = "Have " + (m["polite"] or m["direct"]) + " " + (m["request"] or m["directive"]) + "."
        # Only offer a replacement the tagged engine can parse, or for which
        # the lab can ask a targeted time question. Never drop extra clauses.
        check = translate(revised, operations=OPERATIONS)
        if check["candidates"] or timing_clarification(revised, check):
            return revised
    # ISO minute precision is an explicit, reversible rewrite to HH:MM:00.
    # No missing zone is ever filled in.
    m = re.search(r"\bat[ \t]+([0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2})(Z|[+-][0-9]{2}:[0-9]{2})(?=$|[ \t.;?])", line)
    if m and len(list(sources(line))) == 1:
        revised = line[:m.end(1)] + ":00" + line[m.end(1):]
        if translate(revised, operations=OPERATIONS)["candidates"]:
            return revised
    return None


_OTHER_QUESTION = re.compile(
    r"(can|will)[ \t]+[A-Za-z_][A-Za-z0-9_]{0,63}[ \t]+"
    r"read[ \t]+[A-Za-z_][A-Za-z0-9_]{0,63}[ \t]*[?\uff1f]?", re.I | re.ASCII)
_QUESTION_BOUNDARY = {
    "can": "This asks about ability or permission. The lab cannot tell which from the wording, and it does not infer permission from a name or a request.",
    "will": "This asks about a future action. The fictional snapshot does not predict whether a read will happen.",
}


def read_status(source):
    """Recognize only a standalone status question, never a read command.

    The bundled lab has no verified read receipts. Holding an object, a grant,
    or a named-event timestamp is not evidence that a particular read happened.
    """
    match = _READ_STATUS.fullmatch(source)
    if not match:
        return None
    actor, obj = match["actor"], match["object"]
    snapshot = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    ids = {}
    for key, typed, known in (("actor", actor, snapshot["people"]), ("object", obj, snapshot["objects"])):
        choices = [name for name in known if name.casefold() == typed.casefold()]
        ids[key] = typed if typed in known else choices[0] if len(choices) == 1 else None
    unknown = [k for k, value in ids.items() if value is None]
    spans = {key: {"start": match.start(key), "end": match.end(key), "text": match[key]}
             for key in ("actor", "verb", "object")}
    return {
        "status": "status_query", "remaining_meanings": 0,
        "readStatus": {"actor": actor, "object": obj, "registered": ids, "unknown": unknown,
                       "evidence": "no_verified_read_receipt"},
        "details": {"schema": "scl.lab.read-status/1", "authority_inferred": False,
                    "executable_candidates": []},
        "trace": {"remaining": [], "source_sha256": sha256(source.encode("utf-8")).hexdigest(),
                  "status_query_spans": list(spans.values())},
    }


def analyze(payload_json):
    req = json.loads(payload_json)
    source, answers, fingerprint = req["source"], req.get("answers", []), req.get("confirmDigest")
    if not isinstance(source, str) or not source.strip() or len(source) > 4096:
        raise ValueError("Enter between 1 and 4,096 characters of English workflow text.")
    if not isinstance(answers, list) or len(answers) > 32:
        raise ValueError("Too many clarification answers; start a fresh check.")
    if (status := read_status(source)) is not None:
        if answers or fingerprint is not None:
            raise ValueError("A read-status question does not accept workflow answers or confirmations.")
        return json.dumps(status, ensure_ascii=False)
    result = dialogue(source, operations=OPERATIONS, answers=answers)
    output = {k: result[k] for k in ("status", "remaining_meanings", "question", "dialogue_digest", "conflicts") if k in result}
    # Code and rule provenance are offered, not execution capabilities.
    output["details"] = {k: result[k] for k in ("schema", "history", "translation_digest", "authority_inferred", "executable_candidates")}
    report = translate(source, operations=OPERATIONS)
    output["trace"] = parser_trace(report, result, answers)
    if report.get("code"):
        output["details"]["source_diagnostic"] = report["code"]
    if not answers and fingerprint is None and (timing := timing_clarification(source, report)):
        output["status"] = "clarify_schedule" if timing["kind"] == "no_schedule" else "clarify_date"
        output["dateClarification"] = timing
    if not answers and fingerprint is None and output["status"] in ("unsupported", "clarify_source"):
        if question := _OTHER_QUESTION.fullmatch(source.strip()):
            output["questionBoundary"] = _QUESTION_BOUNDARY[question[1].lower()]
        if revised := wording_suggestion(source, report):
            output["status"] = "clarify_wording"
            output["wordingSuggestion"] = revised
    if not answers and output["status"] == "clarification_required":
        output["candidates"] = [{"label": k, "native": v["native"]} for k,v in report["candidates"].items()]
    if result["status"] == "confirm_interpretation":
        output["selectedNative"] = report["candidates"][result["reading"]]["native"]
    if fingerprint is not None:
        if output["status"] != "confirm_interpretation" or fingerprint != result["dialogue_digest"]:
            raise ValueError("The text or choices changed. Confirm the current interpretation first.")
        try:
            review = confirm(source, json.loads(SNAPSHOT.read_text(encoding="utf-8")),
                             dialogue_digest=fingerprint, operations=OPERATIONS, answers=answers)["workflow"]["review"]
            output["review"] = {k: review[k] for k in ("state","steps","clarifications") if k in review}
        except ValueError as exc:
            output["review"] = {"state": "not_ready", "reason": str(exc)}
    return json.dumps(output, ensure_ascii=False)
