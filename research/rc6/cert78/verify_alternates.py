"""Separate alternate analyses from the frozen raw exact-match denominator."""
import json, sys
from collections import Counter
from verify_rows import load

SCOPES = {
    ("लिट्-stem","pyā"): ("Whitney §676: reduplicated present pīpaya","Let","None"),
    ("लिट्-stem","dīdī"): ("Whitney §676: reduplicated present dīdaya","Let","None"),
    ("लट्-stem","vid"): ("Whitney §849: a-aorist vid","Let","Some(Lun)"),
    ("लिट्-stem","bhū"): ("Whitney §§808–809: inflect preformed perfect optative babhū","VidhiLin","None"),
    ("लिट्-stem","tur"): ("Lubotsky 1997: inflect preformed perfect optative tutur","VidhiLin","None"),
}

def scope(key):
    fields=key[1].split("\t")
    return SCOPES.get((key[0],fields[4])) if fields[5:7]==["",""] else None

def source_slp(surface):
    # Independently reproduce the fixed corpus transliteration, not a
    # spelling correction, accent normalization or changed source target.
    digraphs=dict(zip(["kh","gh","ch","jh","ṭh","ḍh","th","dh","ph","bh","ai","au"],"KGCJWQTDPBEO"))
    singles=dict(zip("āīūṛṝḷḹṅñṭḍṇśṣṃḥ","AIUfFxXNYwqRSzMH"))
    out=[]
    i=0
    while i<len(surface):
        pair=surface[i:i+2]
        if pair in digraphs:
            out.append(digraphs[pair]); i+=2
        else:
            out.append(singles.get(surface[i],surface[i])); i+=1
    return "".join(out)

def verify(raw_path, alt_path):
    raw, alt = load(raw_path), load(alt_path)
    expected = {k for k in raw if scope(k) is not None}
    if set(alt)!=expected:
        raise ValueError("alternate audit scope or row identity changed")
    counts=Counter()
    details=[]
    for k,r in alt.items():
        if (r["source_reason"], r["alternative_lakara"], r["alternative_stem"])!=scope(k):
            raise ValueError("wrong source analysis")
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
