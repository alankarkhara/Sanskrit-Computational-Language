"""Evidence-only Sanskrit participial relations and locative absolute.

Closed source-linked frames; no free participle inflection or dialogue
resolution. Role and relation labels describe the input, not observed events.
"""
from __future__ import annotations

from .nominal_productive_rc4 import nominal_analyses
from .panini import SOURCE

_COMMENTARY = "https://sanskritdocuments.org/~sanskrit/learning_tools/ashtadhyayi/vyakhya/3/3.2.126.htm"
_ABSOLUTE = "https://sanskrit.uohyd.ac.in/faculty/amba/PUBLICATIONS/Student_Thesis/Preeti_MPhil.pdf#page=52"
_ABSOLUTE_PAIR = "https://www.sanskritlibrary.org/grammatical/data/A.2.3.37.html"
# Fixed citation cells; the bracketed complement is required when listed.
_PARTICIPLES = {
    "śayānāḥ": ("recline", "bahuvacana", None, "śānac"),
    "paśyan": ("see", "ekavacana", "hari", "śatṛ"),
    "arjayan": ("earn", "ekavacana", None, "śatṛ"),
}
_MAINS = {"bhuñjate":("eat","bahuvacana"),"mucyate":("be_released","ekavacana"),
          "vasati":("reside","ekavacana"),"gacchati":("go","ekavacana")}
_READINGS = {
    ("śayānāḥ","bhuñjate"): "accompanying_circumstance_in_text",
    ("paśyan","mucyate"): "reason_presented_in_text",
    ("arjayan","vasati"): "purpose_expressed_in_text",
    ("paśyan","gacchati"): "relation_needs_clarification",
}
_ABSOLUTE_FORMS = {
    "duhyamānāsu": ("ongoing_background_event","gataḥ","depart"),
    "dugdhāsu": ("completed_background_event","āgataḥ","return"),
}
_ACTORS = frozenset({"rāma","bāla","yavana","devadatta"})
_NOUNS = {"bāla":"a_m","devadatta":"a_m","yavana":"a_m"}
_CITATION_NOUNS = {
    "harim": [{"lemma":"hari","vibhakti":"dvitīyā","vacana":"ekavacana"}],
    "hariṃ": [{"lemma":"hari","vibhakti":"dvitīyā","vacana":"ekavacana"}],
    "yavanā": [{"lemma":"yavana","vibhakti":"prathamā","vacana":"bahuvacana"}],
}


def is_context_participle(word):
    return word in _PARTICIPLES or word in _ABSOLUTE_FORMS


def _need(ok, reason):
    if not ok:
        raise ValueError(reason)


def _entry(lemma, case, span):
    return dict(lemma=lemma,case=case,span=span)


def _rule(identifier, note):
    return {"sutra":identifier,"source":SOURCE,"local_application":note}


def _arguments(words, spans, ignored, *, number, object_lemma=None):
    bindings={}
    for i,word in enumerate(words):
        if i in ignored:
            continue
        if word in ("saḥ","sā"):
            opts=[{"lemma":"tad","vibhakti":"prathamā","vacana":"ekavacana"}]
        elif word in _CITATION_NOUNS:
            opts=_CITATION_NOUNS[word]
        else:
            opts=nominal_analyses(word,_NOUNS)
        local=[]
        for n in opts:
            lemma,case,num=(n[k] for k in ("lemma","vibhakti","vacana"))
            if lemma==object_lemma and case=="dvitīyā":
                local.append(("participle_object",_entry(lemma,case,spans[i])))
            elif (lemma in _ACTORS or lemma=="tad") and case=="prathamā" and num==number:
                value=_entry(lemma,case,spans[i])
                if lemma=="tad":
                    value["identity"]="unresolved_pronominal_antecedent"
                local.append(("main_actor",value))
        _need(len(local)==1,"unsupported or ambiguous participant in the bounded context frame")
        role,data=local[0]
        _need(role not in bindings,"duplicate or competing participant in context construction")
        bindings[role]=data
    _need(object_lemma is None or "participle_object" in bindings,
          "the licensed participial object is required in this source-linked frame")
    return bindings


def _relative(spans, words, pi):
    p=words[pi]
    subordinated,number,wanted,affix=_PARTICIPLES[p]
    verbs=[(i,w) for i,w in enumerate(words) if w in _MAINS]
    _need(len(verbs)==1,"expected one licensed main predicate in participial construction")
    vi,v=verbs[0]
    kind=_READINGS.get((p,v))
    _need(kind is not None and _MAINS[v][1]==number,"participial predicate pair or agreement is not admitted")
    args=_arguments(words,spans,{pi,vi},number=number,object_lemma=wanted)
    actor=args.get("main_actor")
    unknown=actor is None or "identity" in actor
    questions=[{"role":"shared_actor","question":"Who is the shared actor?"}] if unknown else []
    if kind=="relation_needs_clarification":
        questions.append({"role":"relation","question":"Is seeing background context or a stated reason?"})
    relation=dict(kind=kind,main_action=_MAINS[v][0],related_action=subordinated,
                  actor_relationship="shared_grammatical_actor",event_truth="not_verified")
    if kind=="relation_needs_clarification":
        relation["unresolved_options"]=["accompanying_circumstance_in_text","reason_presented_in_text"]
    return {"construction":"participial_context","readings":[{
        "relation":relation,"bindings":args,"main_span":spans[vi],
        "participle":{"span":spans[pi],"affix":affix,"basis":"listed source-compatible cell"},
        "missing_roles":[q["role"] for q in questions],"questions":questions,
        "rule_witnesses":[_rule("3.2.124","present participial marking in a bounded lexical construction"),
                          _rule("3.2.126","use the source-linked pair, not the ending alone, to classify the relation")],
        "construction_source":_COMMENTARY,
        "source_status":"constructed_review_control" if kind=="relation_needs_clarification" else "source_example_profile",
    }]}


def _absolute(spans, words, pi):
    category,finite,action=_ABSOLUTE_FORMS[words[pi]]
    participants=[i for i,w in enumerate(words) if w=="goṣu"]
    main=[i for i,w in enumerate(words) if w==finite]
    _need(len(participants)==len(main)==1,"expected the admitted locative participant and matching departure/return expression")
    ni,vi=participants[0],main[0]
    args=_arguments(words,spans,{pi,vi,ni},number="ekavacana")
    # These are patients of a passive background event, not its performer.
    args["background_patient"]=_entry("go","saptamī",spans[ni])
    actor=args.get("main_actor")
    unknown=actor is None or "identity" in actor
    return {"construction":"locative_absolute","readings":[{
        "relation":{"kind":"temporal_background_in_text","phase":category,
                    "main_action":action,"related_action":"milk",
                    "actor_relationship":"separate_event_roles_no_shared_actor_inferred",
                    "event_truth":"not_verified"},
        "main_span":spans[vi],"participle":{"span":spans[pi],"voice":"passive",
                                           "basis":"listed feminine plural locative cell"},
        "bindings":args,"missing_roles":["main_actor"] if unknown else [],
        "questions":[{"role":"main_actor","question":"Who departed or returned?"}] if unknown else [],
        "rule_witnesses":[_rule("2.3.37","the locative background event characterizes the main event")],
        "construction_source":_ABSOLUTE if category=="ongoing_background_event" else _ABSOLUTE_PAIR,
    }]}


def analyze_context_participle(spans, words):
    locations=[i for i,w in enumerate(words) if is_context_participle(w)]
    _need(len(locations)==1,"expected one supported participial event, not a mixed construction")
    at=locations[0]
    if words[at] in _ABSOLUTE_FORMS:
        return _absolute(spans,words,at)
    return _relative(spans,words,at)
