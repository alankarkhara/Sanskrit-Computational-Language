"""Review controlled ktvā constructions; never execute or infer event truth."""
from __future__ import annotations

import json
import re
from hashlib import sha256
from unicodedata import normalize

from .clause_tam_rc4 import analyze_clause
from .nonfinite_stems_rc4 import attach_affix, taking_forms, writing_forms

SCHEMA = "scl.sanskrit-prior-clause.rc4/1"
SUTRA_SOURCE = "https://www.sanskritlibrary.org/grammatical/data/A.3.4.21.html"
SURFACE_SOURCE = "https://njaryasamaj.org/docs/SanskritGrammar.pdf#page=51"
# Fixed attested surfaces. Finite probe forms license arguments but supply no TAM.
_SURFACES = {
    attach_affix("ktvā","paṭhi")["surface"]: ("paṭh", {"ekavacana": "paṭhati", "dvivacana": "paṭhataḥ", "bahuvacana": "paṭhanti"}),
    "gatvā": ("gam", {"ekavacana": "gacchati", "dvivacana": "gacchataḥ", "bahuvacana": "gacchanti"}),
}
_WRITING = {form["surface"]:form for form in writing_forms("ktvā")}
_TAKING = {form["surface"]:form for form in taking_forms()}
_PREPARED = {**_WRITING, **_TAKING}
# Reuse the nominal case-shape probe, not its lexical meaning.
_TAKING_PROBE = {"ekavacana":"paṭhati","dvivacana":"paṭhataḥ","bahuvacana":"paṭhanti"}
_TAKING_OBJECTS = {"grantha","pustaka","patra","phala"}
_WRITING_PROBE = {"ekavacana":"likhati","dvivacana":"likhataḥ","bahuvacana":"likhanti"}
_WRITING_DOCS = {"grantha","pustaka","patra","veda"}
_WRITING_CONFIG = {"verbs":[{"predicate":"likha","dhātu":"likh","present_stem":"likha"}],
                   "frames":{"likha":"paṭhati"},
                   "nouns":{"grantha":"a_m","veda":"a_m"}}


class PriorClauseError(ValueError):
    """Source is outside the controlled prior-action fragment."""


def _canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
                      allow_nan=False)


def _role(binding):
    return {key: binding[key] for key in (
        "position", "surface", "lemma", "vibhakti", "vacana", "liṅga", "role"
    )}


def analyze_prior_clause(source: str) -> dict:
    """Analyze a prior-action phrase and a finite clause separated by semicolon."""
    if not isinstance(source, str) or not 1 <= len(source) <= 512 or source.count(";") != 1:
        raise PriorClauseError("expected one explicit ';' boundary in at most 512 characters")
    left, right = normalize("NFC", source).split(";")
    prior, main = left.split(), right.split()
    if not 1 <= len(prior) <= 6 or not 1 <= len(main) <= 7:
        raise PriorClauseError("missing clause or arguments exceed the controlled bound")
    prepared = _PREPARED.get(prior[-1])
    writing = prior[-1] in _WRITING
    taking = prior[-1] in _TAKING
    if prior[-1] not in _SURFACES and not prepared:
        raise PriorClauseError("expected a licensed clause-final ktvā form")
    root, forms = (("likh",_WRITING_PROBE) if writing else ("dā",_TAKING_PROBE) if taking
                   else _SURFACES[prior[-1]])
    if prepared:
        source_tokens=list(re.finditer(r"\S+",source.split(";")[0]))
        marker=source_tokens[-1]
        original_span=dict(text=marker.group(),start=marker.start(),end=marker.end())
    readings = []
    try:
        main_report = analyze_clause(" ".join(main))
        for item in main_report["analyses"]:
            actor = item["bindings"].get("kartā")
            finite = item["finite_verb"]
            if not (actor and actor["vibhakti"] == "prathamā" and
                    finite["puruṣa"] == "prathama" and finite["force"] == "statement"):
                raise PriorClauseError("main clause requires an overt third-person nominative kartā and active statement")
            arguments_text = [w[:-1]+"m" if prepared and w.endswith("ṃ") else w for w in prior[:-1]]
            probe_input = " ".join([actor["surface"], *arguments_text, forms[actor["vacana"]]])
            before = len(readings)
            config = _WRITING_CONFIG if writing else {"nouns":{"grantha":"a_m"}} if taking else None
            for probe in analyze_clause(probe_input,config)["analyses"]:
                bindings = probe["bindings"]
                probe_actor = bindings["kartā"]
                if prepared and bindings.get("karma",{}).get("lemma") not in (
                    _WRITING_DOCS if writing else _TAKING_OBJECTS):
                    continue
                if probe_actor["position"] != 0 or any(
                    probe_actor[k] != actor[k] for k in ("lemma", "liṅga", "vacana")
                ):
                    continue
                arguments = {r: {**_role(b), "position": b["position"] - 1}
                             for r, b in bindings.items() if r != "kartā"}
                if prepared:
                    for argument in arguments.values():
                        match=source_tokens[argument["position"]]
                        argument["source_span"]=dict(text=match.group(),start=match.start(),end=match.end())
                readings.append({
                    "kartā_shared_by_construction": _role(actor),
                    "prior": {"surface": prior[-1], "dhātu": root, "position": len(prior) - 1,
                              "independent_tense": None, "arguments": arguments,
                              **({"formation":prepared.copy(),"source_span":original_span,
                                  **({"semantic_action":"take","prefix":"ā"} if taking else {})}
                                 if prepared else {})},
                    "main": {"finite_verb": finite, "bindings": item["bindings"]},
                    "relation": "prior_event_before_main_event",
                })
                if len(readings) > 128:
                    raise PriorClauseError("too many prior-clause readings; no partial result")
            if len(readings) == before:
                raise PriorClauseError("prior arguments do not share the controlled main-clause kartā")
    except PriorClauseError:
        raise
    except ValueError as error:
        raise PriorClauseError(
            f"unsupported role frame or separately expressed prior kartā: {error}"
        ) from error
    if prepared:
        readings=list({_canonical(row):row for row in readings}.values())
    return {
        "schema": SCHEMA,
        "input": source,
        "input_sha256": sha256(source.encode("utf-8")).hexdigest(),
        "status": "single" if len(readings) == 1 else "ambiguous",
        "analyses": readings,
        "rule": {
            "sutra": "3.4.21", "iast": "samānakartṛkayoḥ pūrvakāle", "source": SUTRA_SOURCE,
            "inherited_affix": ({"surface":"lyap","from":"7.1.37","substitutes":"ktvā"} if taking else
                                {"surface":"ktvā","from":"3.4.18"}),
            "recognition": ("declared-base suffix attachment and shared kartā" if prepared else
                            "fixed attested surface and shared kartā; not a productive derivation"),
            "surface_source": prepared["lexical_source"] if prepared else SURFACE_SOURCE,
        },
        "boundary": "relative grammatical ordering only; no event observation, timestamp, authorization, or execution",
    }


def verify_prior_clause_report(report: dict) -> bool:
    try:
        return type(report) is dict and _canonical(report) == _canonical(analyze_prior_clause(report["input"]))
    except (ValueError, TypeError, KeyError, OverflowError):
        return False


def main(argv=None):
    import argparse

    cli = argparse.ArgumentParser(description="Review a controlled Sanskrit prior-action construction.")
    cli.add_argument("source", help="Quote both clauses with a single semicolon")
    args = cli.parse_args(argv)
    try:
        result = analyze_prior_clause(args.source)
    except PriorClauseError as error:
        cli.exit(2, f"{error}\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
