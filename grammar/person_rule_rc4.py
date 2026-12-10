"""Review-only person-selection checks: Aṣṭādhyāyī 1.4.105/108, bounded cells."""
from .clause_tam_rc4 import analyze_clause
from core080.paragraph_rc4 import rule,digest

SCHEMA="scl.paninian-person-review.rc4/1"
_HIST={
    "madhyama":("1.4.105","yuṣmadyupapade samānādhikaraṇe sthāniny api madhyamaḥ"),
    "prathama":("1.4.108","śeṣe prathamaḥ"),
}

def interpret(source):
    """Check only active finite readings already in the existing grammar."""
    bounded=analyze_clause(source)
    readings=[]
    for item in bounded["analyses"]:
        v=item["finite_verb"]
        if v.get("pada")!="parasmaipada" or not v.get("lakāra"):
            continue
        actor=item["bindings"].get("kartā")
        if actor:
            if actor["vibhakti"]!="prathamā" or actor["vacana"]!=v["vacana"]:
                raise ValueError("expected a matching nominative in the bounded active case frame")
            second=actor["lemma"]=="yuṣmad" and actor.get("puruṣa")=="madhyama"
            if actor["lemma"]=="yuṣmad" and not second:
                raise ValueError("unsupported nominal use of yuṣmad")
            basis="overt_addressee" if second else "overt_non_first_non_second_nominal"
        elif item.get("addressee",{}).get("realization")=="implicit":
            second=True;basis="unexpressed_addressee_slot_with_no_runtime_identity"
        else:
            raise ValueError("no supported active subject evidence")
        person=v["puruṣa"]
        if not rule("controlled_paninian_person",second_addressee=second,surface_person=person):
            raise ValueError("person is inconsistent with the bounded subject frame")
        numeral,canonical_text=_HIST[person]
        readings.append(dict(finite_verb=v,actor_binding=actor,person=person,basis=basis,
            witness=dict(sutra=numeral,iast=canonical_text,source=f"https://www.sanskritlibrary.org/grammatical/data/A.{numeral}.html",
                         application="bounded active-frame person constraint, not a full tiṅ derivation")))
    if not readings:raise ValueError("No supported active finite reading.")
    base=dict(schema=SCHEMA,state="review_only",source=source,readings=readings,executable_candidates=[],
              boundary="First person, the special 1.4.106 construction, general derivation, and runtime identity are not supported.")
    return {**base,"report_digest":digest(base)}

def verify_report(report):
    try:return type(report) is dict and report==interpret(report["source"])
    except (TypeError,ValueError,KeyError):return False

def main(argv=None):
    import argparse,json
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("source");a=p.parse_args(argv)
    try:d=interpret(a.source)
    except (TypeError,ValueError,KeyError) as exc:p.exit(2,json.dumps(dict(state="invalid",reason=str(exc)))+"\n")
    print(json.dumps(d,ensure_ascii=False,indent=2))
    return 0
if __name__=="__main__":raise SystemExit(main())
