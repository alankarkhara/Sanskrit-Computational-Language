"""Bounded document-reference clarification. No action or authority API."""
from dataclasses import asdict, dataclass
from hashlib import sha256
import json
import re
from typing import Iterable

# Deliberately small scope. An unsupported qualifier must not broaden a match.
NOUNS = r"(?:packet|draft|file|document|copy|report|brief|proposal|spreadsheet|version)"
REFERENCE = re.compile(
    rf"\b(?:the\s+)?(?P<name>(?:[a-z][a-z0-9 -]{{0,48}} )?{NOUNS})\s+"
    rf"(?:(?:from|posted on)\s+(?P<day>monday|tuesday|wednesday|thursday|friday|saturday|sunday)"
    rf"|(?:version|v)\s*(?P<version>[0-9]{{1,6}})"
    rf"|with\s+(?P<feature>(?:the )?[a-z][a-z0-9 -]{{0,48}}?))"
    rf"(?=\s*(?:[.!?,;]|$|\b(?:for|to|and)\b))", re.I)
LIMIT = 4096
SCHEMA = "rc6-document-reference-v1"


@dataclass(frozen=True)
class Document:
    """Only records accessible to this requester and reviewer are passed in."""
    key: str
    label: str
    aliases: tuple[str, ...]
    weekday: str = ""  # Caller must scope catalog to the reference's thread/time window.
    version: str = ""
    features: tuple[str, ...] = ()
    provenance: str = ""  # Trusted application record identifier, not model output.


def norm(value):
    return " ".join(value.casefold().split())


def label_safe(value):
    return isinstance(value, str) and value.strip() and len(value) <= 200 and all(c.isprintable() for c in value)


def fingerprint(value):
    return sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                             separators=(",", ":")).encode()).hexdigest()


def review(source: str, catalog: Iterable[Document], *, session: str, snapshot: str):
    """Propose a reference, not a workflow. Catalog and snapshot come from the host."""
    base = {"status": "unverified_fallback", "reason": "unsupported_reference",
            "question": None, "selected": None, "authorized": False, "executed": False}
    if not (isinstance(source, str) and 0 < len(source) <= LIMIT and
            label_safe(session) and label_safe(snapshot)):
        return dict(base, reason="invalid_input")
    docs = tuple(catalog)
    if not docs or any(not isinstance(d, Document) or not all(label_safe(t) for t in
                           (d.key, d.label, d.provenance, *d.aliases, *d.features))
                       or not d.aliases for d in docs) or len({d.key for d in docs}) != len(docs):
        return dict(base, reason="catalog_unavailable")
    # Try only exact aliases after the article/boundary. Do not silently strip
    # unmatched adjectives or pick a subset of a user's source qualifiers.
    matches = []
    for start in re.finditer(r"\b(?:the|a|an)\s+", source, re.I):
        match = REFERENCE.match(source, start.end())
        if match and any(norm(match["name"]) in map(norm, d.aliases) for d in docs):
            matches.append(match)
    if len(matches) != 1:
        return dict(base, reason="multiple_references" if matches else "unsupported_reference")
    match = matches[0]
    if re.search(r"\b(?:not|except|instead|unless|or|another|second|earlier|newer|older|previous|latest)\b",
                 source, re.I):
        return dict(base, reason="unsupported_qualifier")
    choices = []
    for d in sorted(docs, key=lambda d: d.key):
        if norm(match["name"]) not in map(norm, d.aliases):
            continue
        if match["day"] and norm(d.weekday) != norm(match["day"]):
            continue
        if match["version"] and d.version != match["version"]:
            continue
        if match["feature"] and norm(match["feature"]).removeprefix("the ") not in map(norm, d.features):
            continue
        choices.append({"id": d.key, "label": d.label, "provenance": d.provenance})
    if not choices:
        return dict(base, reason="no_evidence_match")
    if len({norm(x["label"]) for x in choices}) != len(choices):
        return dict(base, reason="indistinguishable_options")
    passage = {"start": match.start(), "end": match.end(), "text": match.group()}
    if len(choices) == 1:
        return dict(base, status="reference_candidate", reason=None, span=passage, selected=choices[0])
    token = fingerprint([SCHEMA, session, snapshot, source,
                         [asdict(d) for d in sorted(docs, key=lambda d: d.key)], passage, choices])
    return dict(base, status="needs_confirmation", reason=None, span=passage,
                question={"id": token, "text": "Which document did you mean?", "options": choices})


def resolve(source, catalog, *, session, snapshot, receipt, trusted_receipt_lookup):
    """Resolve only through a host-owned requester-confirmation store.

    The lookup must validate requester identity, authorization to read the
    choices, authenticated receipt and the current session/snapshot. Never
    wire the model, request prose or an end-user-submitted dictionary to it.
    """
    result = review(source, catalog, session=session, snapshot=snapshot)
    if result["status"] != "needs_confirmation" or receipt is None:
        return result
    q = result["question"]
    option = trusted_receipt_lookup(receipt, session, snapshot, q["id"])
    for choice in q["options"]:
        if isinstance(option, str) and option == choice["id"]:
            return dict(result, status="confirmed_reference", question=None, selected=choice)
    return dict(result, reason="no_current_verified_confirmation")
