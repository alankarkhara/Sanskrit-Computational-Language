"""Typed source and destination evidence for two bounded Sanskrit frames.

These roles describe the sentence, not threats, completed movements, or
authorized actions. Both rules operate after nominal morphology, not by
guessing roles from suffixes or substituting a word in the source.
"""
from __future__ import annotations

from itertools import product

from .nominal_productive_rc4 import nominal_analyses

_MOTION_CASES = {"destination": frozenset({"dvitīyā", "caturthī"})}
_FEAR_CASES = {"fear_source": frozenset({"pañcamī"})}
_PLACES = frozenset({"grāma", "gṛha", "vidyālaya"})
_ACTORS = frozenset({"rāma", "sītā", "bāla", "bālā", "devadatta", "cora"})
_NOUNS = {"bāla":"a_m", "bālā":"ā_f", "devadatta":"a_m", "cora":"a_m", "vidyālaya":"a_m"}
_FEAR_EXAMPLE = "https://www.intratext.com/IXT/SAN0012/_P6M.HTM"
_MOTION_EXAMPLE = "https://sanskritdictionary.com/panini/2-3-12"


def _noun(word):
    if word in {"saḥ", "sā"}:
        return [dict(lemma="tad", vibhakti="prathamā", vacana="ekavacana")]
    return nominal_analyses(word[:-1]+"m" if word.endswith("ṃ") else word, _NOUNS)


def _rule(identifier, note):
    return dict(sutra=identifier, source=f"https://www.sanskritlibrary.org/grammatical/data/A.{identifier}.html",
                local_application=note)


def _need(condition, message):
    if not condition:
        raise ValueError(message)


def analyze_source_destination(spans, words):
    """Return review evidence or None to leave a different frame untouched."""
    fear = "bibheti" in words
    finite = "bibheti" if fear else "gacchati"
    if finite not in words:
        return None
    vi = words.index(finite)
    # Only this word boundary is licensed here. Keep corād in the source span.
    forms = {}
    for i, word in enumerate(words):
        if i != vi and word not in {"na", finite}:
            forms[i] = _noun("corāt" if fear and i+1==vi and word=="corād" else word)
    if not fear:
        # Motion clauses that merely express departure keep the inherited
        # evidence format. A known destination (including dative when its
        # rule is disabled) always enters the new bounded review.
        has_goal = any(n["lemma"] in _PLACES and n["vibhakti"] in {"dvitīyā","caturthī"}
                       for rows in forms.values() for n in rows)
        if not has_goal:
            return None
    _need(words.count(finite)==1, "expected exactly one admitted predicate")
    negation = [i for i,w in enumerate(words) if w=="na"]
    _need(not negation or negation==[vi-1], "only one na directly before the predicate is supported")
    choices = []
    for i, rows in forms.items():
        opts = {}
        for n in rows:
            lemma, case, number = (n[k] for k in ("lemma","vibhakti","vacana"))
            role = None
            if number == "ekavacana":
                if (lemma in _ACTORS or lemma=="tad") and case=="prathamā":
                    role = "experiencer" if fear else "mover"
                elif fear and lemma=="cora" and case in _FEAR_CASES["fear_source"]:
                    role = "fear_source"
                elif not fear and lemma in _PLACES:
                    if case in _MOTION_CASES["destination"]:
                        role = "destination"
                    elif case=="pañcamī":
                        role = "departure"
            if role:
                entry = dict(lemma=lemma, case=case, number=number, span=spans[i])
                if lemma=="tad":
                    entry["identity"] = "unresolved_pronominal_antecedent"
                if fear and words[i]=="corād":
                    entry["boundary_normalization"] = "corād before bibheti → corāt for morphology"
                opts[role, lemma, case, number] = (role, entry)
        _need(opts, "token has no licensed role in the bounded fear or destination frame")
        choices.append(list(opts.values()))
    readings = []
    kind = "fear_relation_in_text" if fear else "motion_destination_in_text"
    actor_role = "experiencer" if fear else "mover"
    complement = "fear_source" if fear else "destination"
    for selected in product(*choices):
        bindings = dict(selected)
        if len(bindings)!=len(selected) or (not fear and complement not in bindings):
            continue
        actor = bindings.get(actor_role)
        missing = []
        if actor is None or "identity" in actor:
            missing.append(actor_role)
        if complement not in bindings:
            missing.append(complement)
        prompts = {"experiencer":"Who experiences the fear?", "mover":"Who is moving?",
                   "fear_source":"Who or what is the object of the fear?"}
        witnesses = []
        if fear and complement in bindings:
            witnesses.extend((_rule("1.4.25","object of fear is apādāna in this frame"),
                              _rule("2.3.28","ablative marks that expressed apādāna")))
        if not fear:
            goal_case = bindings[complement]["case"]
            if goal_case=="caturthī":
                witnesses.append(_rule("2.3.12","dative physical destination, not a route or recipient"))
            else:
                witnesses.append(_rule("2.3.2","accusative for the admitted motion destination"))
            if "departure" in bindings:
                witnesses.extend((_rule("1.4.24","physical point of departure"),
                                  _rule("2.3.28","ablative marks that expressed apādāna")))
        readings.append(dict(
            relation=dict(kind=kind, polarity="negated_in_text" if negation else "asserted_in_text",
                          **({"actual_threat":"not_established"} if fear else {"arrival":"not_established"})),
            bindings=bindings, finite_verb_span=spans[vi], missing_roles=missing,
            questions=[dict(role=r,question=prompts[r]) for r in missing],
            negation=spans[negation[0]] if negation else None,
            rule_witnesses=witnesses, construction_source=_FEAR_EXAMPLE if fear else _MOTION_EXAMPLE))
    _need(readings, "no complete licensed fear or destination reading")
    return dict(construction="fear_source" if fear else "motion_destination", readings=readings)
