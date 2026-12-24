"""Separate alternate analyses from the frozen raw exact-match denominator."""
import json, sys
from collections import Counter
from verify_rows import load, source_slp

SCOPES = {
    ("लिट्-stem","pyā"): ("Whitney §676: reduplicated present pīpaya","Let","None"),
    ("लिट्-stem","dīdī"): ("Whitney §676: reduplicated present dīdaya","Let","None"),
    ("लट्-stem","vid"): ("Whitney §849: a-aorist vid","Let","Some(Lun)"),
    ("लिट्-stem","bhū"): ("Whitney §§808–809: inflect preformed perfect optative babhū","VidhiLin","None"),
    ("लट्-stem","ṛch"): ("Whitney §716: thematic ṛṇva present indicative","Lat","None"),
    ("लट्-stem","mṛ"): ("UZH Atharvaveda edition 4.19.7: competing thematic aorist of mṛ","Let","Some(Lun)"),
    ("लट्-stem","mī"): ("Whitney §731: augmentless thematic preterite minat (inflection proxy)","Lan","None"),
    ("लुङ्-stem","am"): ("Whitney §§862,864: reduplicated aorist amama (augmentless inflection proxy)","Lan","None"),
    ("लुङ्-stem","juṣ"): ("Whitney §624; Cardona 1965: si-imperative","Lot","None"),
    ("लुङ्-stem","sah"): ("Whitney §624; Cardona 1965: si-imperative","Lot","None"),
    ("लिट्-stem","juṣ"): ("Whitney §§814–815: thematic perfect imperative jujoṣa","Lot","None"),
    ("लट्-stem","dṛś"): ("Whitney §836: root-aorist dṛś","Let","Some(Lun)"),
    ("लिट्-stem","i"): ("Whitney Roots s.v. i: class IV present īya","Lat","None"),
    ("लट्-stem","bādh"): ("Whitney §743: augmentless present preterite bādhathās","Lan","None"),
    ("लुङ्-stem","muc"): ("Whitney §895: middle aorist optative muc","AshirLin","None"),
    ("लुङ्-stem","rad"): ("Whitney §624; Cardona 1965: si-imperative","Lot","None"),
    ("लुङ्-stem","naś"): ("Whitney §624; Cardona 1965: si-imperative","Lot","None"),
    ("लुङ्-stem","hu"): ("Whitney §624; Cardona 1965: si-imperative","Lot","None"),
    ("लट्-stem","śru"): ("Whitney §624; Cardona 1965: si-imperative","Lot","None"),
    ("लिट्-stem","tur"): ("Lubotsky 1997: inflect preformed perfect optative tutur","VidhiLin","None"),
}

def scope(key):
    fields=key[1].split("\t")
    pair = (key[0],fields[4])
    cells = {("लट्-stem","ṛch"): ["2","2"], ("लट्-stem","mī"): ["3","1"], ("लुङ्-stem","am"): ["3","1"],
             ("लुङ्-stem","juṣ"): ["2","1"], ("लुङ्-stem","sah"): ["2","1"],
             ("लिट्-stem","juṣ"): ["2","2"], ("लिट्-stem","i"): ["3","1"],
             ("लट्-stem","bādh"): ["2","1"], ("लुङ्-stem","muc"): ["1","1"],
             ("लुङ्-stem","rad"): ["2","1"], ("लुङ्-stem","naś"): ["2","1"],
             ("लुङ्-stem","hu"): ["2","1"], ("लट्-stem","śru"): ["2","1"]}
    if pair in cells and fields[7:9] != cells[pair]:
        return None
    return SCOPES.get(pair) if fields[5:7]==["",""] else None

def verify(raw_path, alt_path, parent_alt=None):
    raw, alt = load(raw_path), load(alt_path)
    expected = {k for k in raw if scope(k) is not None}
    if set(alt)!=expected:
        raise ValueError("alternate audit scope or row identity changed")
    if parent_alt is not None:
        parent=load(parent_alt)
        if not parent.keys()<=alt.keys():
            raise ValueError("prior alternate row identity changed")
        for k, prev in parent.items():
            if not set(prev["outputs"])<=set(alt[k]["outputs"]) or not set(prev["exact_candidates"])<=set(alt[k]["exact_candidates"]):
                raise ValueError("prior alternate output or identity lost")
    counts=Counter()
    details=[]
    for k,r in alt.items():
        if (r["source_reason"], r["alternative_lakara"], r["alternative_stem"])!=scope(k):
            raise ValueError("wrong source analysis")
        if r.get("skip_at_agama", False) != (r["alternative_lakara"] == "Lan"):
            raise ValueError("wrong augment handling")
        if r["independently_adjudicated"] is not False or r["production_authorized"] is not False:
            raise ValueError("unauthorized certainty or execution")
        if not r["outputs"] or len(set(r["outputs"]))!=len(r["outputs"]):
            raise ValueError("empty or duplicate alternate output")
        target=source_slp(k[1].split("\t")[3])
        if bool(r["exact_candidates"]) != (target in r["outputs"]):
            raise ValueError("alternate exact flag inconsistent with source target")
        if r["exact_candidates"] and raw[k]["status"]!="exact":
            counts[k[1].split("\t")[4]]+=1
            details.append({"group":k[0],"source_row":k[1],"source_reason":r["source_reason"]})
    return {"alternate_rows":len(alt),"additional_surface_matches":sum(counts.values()),
            "by_lemma":dict(counts),"raw_exact_unchanged":sum(r["status"]=="exact" for r in raw.values()),
            "independent_approvals":0,"production_authorized":False,"alternate_match_rows":details}

if __name__=="__main__":
    print(json.dumps(verify(*sys.argv[1:]),ensure_ascii=False,indent=2))
