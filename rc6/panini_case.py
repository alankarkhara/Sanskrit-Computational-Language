"""RC6-C2: finite Pāṇinian case licensing on externally established premises.
No inference of kāraka from a suffix, nor global Aṣṭādhyāyī rule ordering.
"""
from copy import deepcopy
from grammar.rule_resolution_rc4 import resolve
from morphology import MorphologyEngine
from morphology.engine import NUMBERS, LEXICON
from rc6.review import fingerprint

SOURCE="https://sanskritlibrary.org/grammatical/data/panini.html"
ROLE_DEFS={"karta":"1.4.54","karman":"1.4.49","karana":"1.4.42",
           "sampradana":"1.4.32","apadana":"1.4.24","adhikarana":"1.4.45"}
BASE={"karta":("2.3.18","tṛtīyā"),"karman":("2.3.2","dvitīyā"),
      "karana":("2.3.18","tṛtīyā"),"sampradana":("2.3.13","caturthī"),
      "apadana":("2.3.28","pañcamī"),"adhikarana":("2.3.36","saptamī")}
RULES={
    "2.3.1":"inherited anabhihita condition for the admitted case rules",
    "2.3.2":"unexpressed karman: accusative",
    "2.3.12":"unexpressed physical motion goal, not route: accusative or dative",
    "2.3.13":"unexpressed sampradana: dative",
    "2.3.18":"unexpressed karta or karana: instrumental",
    "2.3.28":"unexpressed apadana: ablative",
    "2.3.36":"unexpressed adhikarana: locative (only location branch)",
    "2.3.46":"nominative when only nominal content is conveyed in admitted expressed-role subcase",
}
FIELDS={"role","expressed","motion_goal","route","nominal_only"}
def _base(status,reason=None):
    return {"schema":"scl.rc6.c2.case/1","status":status,"reason":reason,
            "cases":[],"authorized":False,"executed":False}

def case_model(premises):
    """Build a named scope-resolution model for a closed case fragment.
    None means genuinely unknown, not false. Motion facts are only meaningful
    for karman; not a motion goal must be explicitly established to use its
    ordinary case, and a route is not treated as a non-route destination.
    """
    if not isinstance(premises,dict) or set(premises)!=FIELDS:
        raise ValueError("closed case premise fields")
    role=premises["role"]
    if role not in ROLE_DEFS:
        raise ValueError("unknown role")
    for k in FIELDS-{"role"}:
        if premises[k] is not None and type(premises[k]) is not bool:
            raise ValueError("case premises must be bool or unknown")
    if (role!="karman" and (premises["motion_goal"] is not None or premises["route"] is not None)
        or (premises["motion_goal"] is not True and premises["route"] is not None)):
        raise ValueError("out-of-domain motion premise")
    if premises["nominal_only"] is True and premises["expressed"] is False:
        raise ValueError("contradictory expressed-role premise")
    scopes={"case":{"parent":None,"targets":["vibhakti"],"requires":{}},
            "anabhihita":{"parent":"case","targets":["vibhakti"],"requires":{"expressed":False}},
            "nominal-only":{"parent":"case","targets":["vibhakti"],"requires":{"expressed":True,"nominal_only":True}}}
    rid,case=BASE[role]
    candidates={"ordinary":{"scope":"anabhihita","requires":{},"value":{"sutra":rid,"cases":[case]}}}
    exceptions={}
    if role=="karman":
        # Split the ordinary nonmotion and explicit route branch; unknown
        # lexical or route conditions cannot certify a single case.
        candidates["ordinary"]["requires"]={"motion_goal":False}
        scopes["motion"]={"parent":"anabhihita","targets":["vibhakti"],"requires":{"motion_goal":True}}
        candidates["motion-default"]={"scope":"motion","requires":{},"value":{"sutra":rid,"cases":[case]}}
        candidates["motion-alternative"]={"scope":"motion","requires":{"route":False},"value":{"sutra":"2.3.12","cases":["dvitīyā","caturthī"]}}
        # The licensed specific option set includes the default, not an
        # invented ranking between accusative and dative.
        exceptions["2.3.12-over-2.3.2"]={"by":"motion-alternative","suppresses":"motion-default",
                                        "reason":"bounded non-route physical motion goal"}
    if role in ("karta","karman"):
        candidates["nominal"]={"scope":"nominal-only","requires":{},"value":{"sutra":"2.3.46","cases":["prathamā"]}}
    return {"target":"vibhakti","stage":0,"scopes":scopes,"facts":{
        k:{"value":v,"stage":0} for k,v in premises.items() if k!="role" and v is not None},
        "candidates":candidates,"exceptions":exceptions}

def license_cases(premises):
    try:
        model=case_model(premises)
        report=resolve(model)
    except (ValueError,TypeError,KeyError) as e:
        return _base("unsupported",str(e))
    result=_base({"selected":"licensed","clarification_required":"ambiguous",
                  "needs_evidence":"needs_evidence","no_reading":"unsupported"}[report["status"]])
    result["premises"]=deepcopy(premises)
    result["role_definition"]={"sutra":ROLE_DEFS[premises["role"]],"status":"definition witness; role supplied"}
    result["resolution"]=report
    result["cases"]=sorted({c for group in report["surviving"] for c in group["value"]["cases"]}) if report["status"] in ("selected","clarification_required") else []
    if len(result["cases"])>1: result["status"]="ambiguous"
    result["digest"]=fingerprint(result)
    return result

def verify_case_report(premises,report):
    return license_cases(premises)==report

def generate_nominals(lemma,number,premises,lexicon=None):
    """Compose case licensing with existing finite paradigms; do not overclaim
    that the table-based morphology is a new derivation of every sup suffix."""
    result=license_cases(premises)
    if not result["cases"]: return dict(result,forms=[])
    if number not in NUMBERS: return dict(result,status="unsupported",reason="unknown number",forms=[])
    try:
        morph=MorphologyEngine(LEXICON if lexicon is None else lexicon)
        forms=[morph.generate(lemma,case,number).as_dict() for case in result["cases"]]
    except (ValueError,TypeError,KeyError):
        return dict(result,status="unsupported",reason="outside nominal inventory",forms=[])
    return dict(result,forms=forms)
