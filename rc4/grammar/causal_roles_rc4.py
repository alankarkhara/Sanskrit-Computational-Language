"""Source-linked causal grammar for a closed Sanskrit fragment.

A grammatical causative is a textual attribution, never verified event truth.
The companion controls expose source, instrument and prior-time roles without
turning them into causal links. No output is an executable instruction.
"""
from __future__ import annotations

import argparse
from hashlib import sha256
from itertools import product
import json
import re

from morphology.engine import nfc
from .clause_tam_rc4 import analyze_clause
from .coord_negation_rc4 import analyze_negative_document
from .krt_genitive_rc4 import analyze_krt_genitive
from .event_role_contrasts_rc4 import analyze_event_role_contrast
from .infinitival_relations_rc4 import analyze_infinitival, is_infinitive_token
from .nominal_productive_rc4 import nominal_analyses
from .origin_background_rc4 import analyze_origin_background
from .panini import SOURCE
from .participial_relations_rc4 import analyze_context_participle, is_context_participle
from .prior_clause_rc4 import analyze_prior_clause
from .source_destination_rc4 import analyze_source_destination
from .verb_tam_rc4 import verb_analyses

SCHEMA = "scl.causal-roles.rc4/1"
_RULES = {
    "3.1.26": ("licensed_causative_context", "causative affix in motivating context"),
    "1.4.55": ("causer", "instigator has hetu and kartā designations"),
    "1.4.52": ("causee", "base actor is karman in the admitted causative classes"),
    "1.4.53": ("optional_causee_case", "bounded optional object treatment in the kṛ causative"),
    "2.3.18": ("instrumental_case", "instrumental can express a grammatical agent or means"),
    "2.3.23": ("purpose", "instrumental in the admitted reason-or-purpose construction"),
    "1.4.42": ("instrument", "grammatical means, not an inferred causal relation"),
    "1.4.24": ("source", "point of departure or separation in the supported frame"),
    "3.4.21": ("prior_event", "shared grammatical actor with earlier event"),
}
# Local lexical admission. In particular, Veda recitation is the narrow
# sound-object context here, not all uses of reading verbs.
_LEXICON = {
    "gamayati": dict(root="gam", stem="gamaya", frame="motion", base="go",
                    secondary_role="goal", secondary_lemmas={"grāma","gṛha"}, secondary_required=False),
    "pāṭhayati": dict(root="paṭh", stem="pāṭhaya", frame="recitation", base="recite",
                     secondary_role="recited_content", secondary_lemmas={"veda"}, secondary_required=True),
    "kārayati": dict(root="kṛ", stem="kāraya", frame="making_mat", base="make",
                     secondary_role="made_object", secondary_lemmas={"kaṭa"}, secondary_required=True),
}
_CAUSEE_CASES = {"making_mat": frozenset({"dvitīyā","tṛtīyā"})}
# One source-documented lexical frame. Never infer purpose from case alone.
_HETAU_PROFILES = {"vasati": frozenset({"adhyayana"})}
_HETAU_EXAMPLE = "https://sanskrit.uohyd.ac.in/faculty/amba/PUBLICATIONS/Student_Thesis/Preeti_MPhil.pdf#page=51"
_STEMS = [{"predicate":key,"dhātu":v["root"],"present_stem":v["stem"]} for key,v in _LEXICON.items()]
_PERSONS = frozenset({"rāma","sītā","bāla","bālā","māṇavaka","devadatta","svāmin","bhṛtya"})
_DECLARED = {"māṇavaka":"a_m","bāla":"a_m","bālā":"ā_f","devadatta":"a_m","veda":"a_m","bhṛtya":"a_m","kaṭa":"a_m","adhyayana":"a_n"}
_WORD = re.compile(r"[aāiīuūṛṝḷḹeoṃḥkgṅcjñṭḍṇtdnpbmyrlvśṣsh]{1,64}\Z")


def _need(ok, why):
    if not ok:
        raise ValueError(why)


def _digest(value):
    return sha256(json.dumps(value, ensure_ascii=False, sort_keys=True,
                             separators=(",",":"), allow_nan=False).encode("utf-8")).hexdigest()


def _witness(sutra):
    role, description = _RULES[sutra]
    return {"sutra":sutra,"role":role,"source":SOURCE,"local_application":description}


def _nominal(word):
    if word=="svāmī":
        # Fixed nominative cell for the source pair; not an in-stem generator.
        return [{"lemma":"svāmin","vacana":"ekavacana","vibhakti":"prathamā"}]
    rows = nominal_analyses(word,_DECLARED)
    if word.endswith("ṃ"):
        rows.extend(nominal_analyses(word[:-1]+"m",_DECLARED))
    return list({(a["lemma"],a["vacana"],a["vibhakti"]):a for a in rows}.values())


def _causative(source, spans, words, hits):
    _need(len(hits)==1,"expected exactly one supported causative predicate")
    index, rows=hits[0]
    negation = [i for i,w in enumerate(words) if w=="na"]
    _need(not negation or negation==[index-1],"only one na directly before the causative is supported")
    _need(any(v["lakāra"]=="laṭ" and v["puruṣa"]=="prathama" for v in rows), "only third-person present causatives are admitted")
    nominals={i:_nominal(w) for i,w in enumerate(words) if i!=index and i not in negation}
    readings=[]
    for verb in rows:
        if verb["predicate"] not in _LEXICON or verb["lakāra"]!="laṭ" or verb["puruṣa"]!="prathama":
            continue
        profile=_LEXICON[verb["predicate"]]
        extra=profile["secondary_role"]
        optional_case=profile["frame"]=="making_mat"
        causee_cases=_CAUSEE_CASES.get(profile["frame"], {"dvitīyā"})
        choices=[]
        for i, forms in nominals.items():
            opts=[]
            for n in forms:
                role=None
                case,lemma,number=n["vibhakti"],n["lemma"],n["vacana"]
                if case=="prathamā" and lemma in _PERSONS and number==verb["vacana"]:
                    role="causer"
                elif case in causee_cases and lemma in _PERSONS:
                    role="causee"
                elif case=="dvitīyā" and lemma in profile["secondary_lemmas"]:
                    role=extra
                if role:
                    opts.append((role,{"lemma":lemma,"case":case,"number":number,"span":spans[i]}))
            choices.append(opts)
        # At most five citation-style tokens; stop before combinatorial expansion.
        count=1
        for opts in choices:
            count*=len(opts)
        _need(count<=1024,"role-search budget exceeded; no partial result")
        for selected in product(*choices):
            bindings=dict(selected)
            if len(bindings)!=len(selected):
                continue
            required={"causer","causee"} | ({extra} if profile["secondary_required"] else set())
            missing=sorted(required-bindings.keys())
            polarity="negated_in_text" if negation else "asserted_in_text"
            claim={"kind":"grammatical_causative","polarity":polarity,
                   "causer":bindings.get("causer"),"causee":bindings.get("causee"),
                   "caused_action":profile["base"],"arguments":{extra:bindings[extra]} if extra in bindings else {}}
            witnesses=[_witness("3.1.26"),_witness("1.4.55"),
                       _witness("1.4.53" if optional_case else "1.4.52")]
            if optional_case and bindings.get("causee",{}).get("case")=="tṛtīyā":
                witnesses.append(_witness("2.3.18"))
            readings.append(dict(relation=claim,finite_verb={**verb,"span":spans[index],
                               "lexical_basis":"supplied causative stem; not productive root-to-Ṇic generation"},
                               bindings=bindings,missing_roles=missing,
                               questions=[{"role":r,"question":{"causer":"Who causes the action?",
                                   "causee":"Who performs the caused action?",
                                   "recited_content":"What is recited?",
                                   "made_object":"What is made?"}[r]} for r in missing],
                               negation=spans[negation[0]] if negation else None,
                               rule_witnesses=witnesses))
            _need(len(readings)<=128,"reading budget exceeded; no partial result")
    _need(readings,"no supported causative role reading")
    return {"construction":"causative","readings":readings}


def _purpose(spans, words):
    """Role review for the source-attested adhyayanena + vasati frame."""
    _need(words.count("vasati")==1,"expected one present singular residence predicate")
    vi=words.index("vasati")
    allowed=_HETAU_PROFILES.get("vasati",frozenset())
    arguments=[]
    for i,word in enumerate(words):
        if i==vi:
            continue
        choices=[]
        if word in ("saḥ","sā"):
            choices.append(("actor",{"lemma":"tad","case":"prathamā","span":spans[i],
                                     "identity":"unresolved_pronominal_antecedent"}))
        for row in _nominal(word):
            lemma,case,num=row["lemma"],row["vibhakti"],row["vacana"]
            role=("purpose" if lemma in allowed and case=="tṛtīyā" else
                  "actor" if lemma in _PERSONS and case=="prathamā" and num=="ekavacana" else None)
            if role:
                choices.append((role,{"lemma":lemma,"case":case,"span":spans[i]}))
        _need(choices,"no licensed role for token in the bounded residence-purpose frame")
        arguments.append(choices)
    rows=[]
    for group in product(*arguments):
        binding=dict(group)
        if len(binding)!=len(group) or "purpose" not in binding:
            continue
        actor=binding.get("actor")
        unresolved=[] if actor and "identity" not in actor else ["actor"]
        rows.append({"relation":{"kind":"purpose_expressed_in_text","polarity":"asserted_in_text",
                                 "action":"reside","purpose":binding["purpose"],"actor":actor},
                     "bindings":binding,"finite_verb_span":spans[vi],"missing_roles":unresolved,
                     "questions":[{"role":"actor","question":"Who is the resident?"}] if unresolved else [],
                     "rule_witnesses":[_witness("2.3.23")],"construction_source":_HETAU_EXAMPLE})
    _need(rows,"no licensed purpose in the bounded residence frame")
    return {"construction":"purposive_instrumental","readings":rows}


def analyze_cause(source):
    """Classify a causative, an explicit means/source, or a prior-time control."""
    _need(isinstance(source,str) and 1<=len(source)<=512,"expected bounded Sanskrit input")
    if ";" in source:
        p=analyze_prior_clause(source)
        result={"construction":"prior_time","readings":[
            {"relation":{"kind":"prior_event_before_main_event","polarity":"grammatical_order_only"},
             "grammatical_evidence":a,"rule_witnesses":[_witness("3.4.21")] + (
                 [{"sutra":"7.1.37","source":p["rule"]["surface_source"],
                   "local_application":"lyap in the declared prefixed absolutive"}]
                 if p["rule"]["inherited_affix"]["surface"]=="lyap" else [])} for a in p["analyses"]]}
    else:
        spans=[dict(text=m.group(),start=m.start(),end=m.end()) for m in re.finditer(r"\S+",source)]
        words=[nfc(s["text"]) for s in spans]
        _need(1<=len(words)<=6 and all(_WORD.fullmatch(w) for w in words),
              "expected separated citation-style words; quotation or other scope is not admitted")
        hits=[]
        for i,w in enumerate(words):
            rows=[v for v in verb_analyses(w,_STEMS) if v["predicate"] in _LEXICON]
            if rows:
                hits.append((i,rows))
        if any(is_context_participle(w) for w in words):
            _need(not hits and not any(is_infinitive_token(w) for w in words),
                  "mixed causal/infinitival and participial frames are outside the fragment")
            result=analyze_context_participle(spans,words)
        elif any(is_infinitive_token(w) for w in words):
            _need(not hits,"causative and infinitival frames cannot be combined in this fragment")
            result=analyze_infinitival(spans,words)
        elif hits:
            result=_causative(source,spans,words,hits)
        elif "vasati" in words:
            result=_purpose(spans,words)
        elif (event_contrast := analyze_event_role_contrast(spans,words)) is not None:
            result=event_contrast
        elif (negative_document := analyze_negative_document(spans,words)) is not None:
            result=negative_document
        elif (krt_genitive := analyze_krt_genitive(spans,words)) is not None:
            result=krt_genitive
        elif (origin_background := analyze_origin_background(spans, words)) is not None:
            result=origin_background
        elif (source_destination := analyze_source_destination(spans, words)) is not None:
            result=source_destination
        else:
            # Normalize these newly admitted nouns only, preserving all
            # original source spans alongside their case evidence below.
            ordinary=["kaṭam" if w=="kaṭaṃ" else w for w in words]
            p=analyze_clause(" ".join(ordinary),{"nouns":{"bhṛtya":"a_m","kaṭa":"a_m"}})
            readings=[]
            for a in p["analyses"]:
                roles=[]
                for role,kind,rule in (("karaṇa","instrument","1.4.42"),("apādāna","source","1.4.24")):
                    if role in a["bindings"]:
                        binding=a["bindings"][role]
                        roles.append(dict(kind=kind, lemma=binding["lemma"], span=spans[binding["position"]],
                                          witness=_witness(rule)))
                for binding in a["bindings"].values():
                    binding["source_span"]=spans[binding["position"]]
                readings.append({"relation":{"kind":"no_causative_claim_identified"},
                                 "means_or_source_roles":roles,"grammatical_evidence":a})
            result={"construction":"ordinary_clause","readings":readings}
    readings=result["readings"]
    result["status"]=("multiple_readings" if len(readings)>1 else
                      "clarification_required" if readings[0].get("missing_roles") else "reviewable")
    payload=dict(schema=SCHEMA,source=source,state="review_only",**result,
                 event_truth_verified=False,causal_link_verified=False,causal_mechanism_inferred=False,
                 authority_inferred=False,executable_candidates=[])
    return {**payload,"report_digest":_digest(payload)}


def verify_report(report):
    try:
        return type(report) is dict and report==analyze_cause(report["source"])
    except (ValueError,TypeError,KeyError):
        return False


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source")
    a=p.parse_args()
    try:
        r=analyze_cause(a.source)
    except (ValueError, TypeError) as err:
        p.exit(2,str(err)+"\n")
    print(json.dumps(r,ensure_ascii=False,indent=2))


if __name__=="__main__":
    main()
