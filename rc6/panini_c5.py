"""Two conservative case operations on explicitly established grammatical premises."""
from rc6.review import fingerprint
RULES={"2.3.37":"locative for an unexpressed participant in an event marking another event",
       "2.3.50":"genitive for an unexpressed residual nominal relationship, not verbal kāraka"}
def license_special(rule,premises):
    base=dict(rule=rule,status="unsupported",cases=[],authorized=False,executed=False)
    schemas={"2.3.37":{"unexpressed":True,"event_marks_main_event":True,"background_participant":True},
             "2.3.50":{"unexpressed":True,"residual_nominal_relation":True,"verbal_karaka":False}}
    if not isinstance(rule,str) or rule not in schemas or not isinstance(premises,dict) or set(premises)!=set(schemas[rule]):
        return base
    if any(x is not None and type(x) is not bool for x in premises.values()):return base
    base["premises"]=dict(premises)
    if any(v is not None and v!=schemas[rule][k] for k,v in premises.items()):return base
    if any(v is None for v in premises.values()):return dict(base,status="needs_evidence")
    o=dict(base,status="licensed",cases=["saptamī" if rule=="2.3.37" else "ṣaṣṭhī"])
    return dict(o,digest=fingerprint(o))
