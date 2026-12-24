"""CERT81: source-conditioned historical paradigm replay, not strict derivation.

No source spelling is used to select a request. Preformed stems use the existing
native inflector as a proxy, not proof of the derivation of the historical stem.
Every proxy remains a research candidate without independent adjudication.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from collections import Counter

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "cert80"))
from verify_rows import load, source_slp

A, P, F = "लुङ्-stem", "लट्-stem", "लिट्-stem"
WH = "Whitney, Sanskrit Grammar §893"
MAC = "Macdonell, Vedic Grammar §515"
PERSON = {"1": "Uttama", "2": "Madhyama", "3": "Prathama"}
NUMBER = {"1": "eka", "2": "dvi", "3": "bahu"}
# Group, lemma, original person, original number: source, root, gana, lakara,
# corrected person, corrected number, voice.  The lexical root is an explicit
# historical stem proxy, not an asserted native dhatupatha entry.
ROUTES = {
    (A,"pṛ","3","2"): (WH,"parza~","Bhvadi","Lat","2","2","Parasmaipada"),
    (A,"dā","3","2"): (WH,"dAsa~","Bhvadi","Lat","2","2","Parasmaipada"),
    (A,"pā","2","3"): (WH,"pAsa~","Bhvadi","Lat","3","2","Parasmaipada"),
    (A,"yam","2","2"): (WH,"yaMsa~","Bhvadi","Lat","3","2","Parasmaipada"),
    (A,"yaj","2","2"): (WH,"yakza~","Bhvadi","Lat","3","2","Parasmaipada"),
    (A,"dhā","2","2"): (WH,"DAsa~","Adadi","Let","2","2","Parasmaipada"),
    (A,"dhā","2","3"): (WH,"DAsa~","Adadi","Let","2","3","Parasmaipada"),
    (A,"dhā","2","1"): ("Whitney, Sanskrit Grammar §836","DA^","Adadi","Let","2","2","Atmanepada"),
    (A,"sad","3","1"): (WH,"satsa~","Adadi","Let","3","1","Parasmaipada"),
    (A,"śī","3","3"): (WH,"Seza~","Adadi","Let","3","3","Parasmaipada"),
    (A,"trā","2","2"): (WH,"trAsa~^","Bhvadi","Let","2","2","Atmanepada"),
    (A,"krudh","1","3"): (MAC,"cukruDa~","Tudadi","Let","1","3","Parasmaipada"),
    (A,"ram","1","3"): (MAC,"rIrama~","Bhvadi","Let","1","3","Parasmaipada"),
    (A,"radh","1","1"): (MAC,"rIraDa~","Bhvadi","Let","1","1","Parasmaipada"),
    (A,"sādh","3","1"): (MAC,"sIzaDa~","Bhvadi","Let","3","1","Parasmaipada"),
    (A,"sādh","1","3"): (MAC,"sIzaDa~","Bhvadi","Let","1","3","Parasmaipada"),
    (A,"spṛś","3","1"): (MAC,"pispfSa~","Tudadi","Lat","3","1","Parasmaipada"),
    (A,"vac","1","2"): (MAC,"voca~^","Bhvadi","Let","1","2","Atmanepada"),
    (P,"dabh","3","1"): ("Whitney, Roots, s.v. dabh","daBa~","Bhvadi","Let","3","1","Parasmaipada"),
    (P,"śikṣ","3","1"): ("Kümmel, Vedische Verbliste, s.v. śikṣ","Sikza~","Bhvadi","Let","3","1","Parasmaipada"),
    (P,"śikṣ","2","1"): ("Kümmel, Vedische Verbliste, s.v. śikṣ","Sikza~","Bhvadi","Let","2","1","Parasmaipada"),
    (F,"añj","1","1"): ("Whitney, Sanskrit Grammar §788","anaja~","Bhvadi","Let","1","1","Parasmaipada"),
    (F,"aś","1","3"): ("Whitney, Sanskrit Grammar §788","anaSa~^","Bhvadi","Let","1","3","Atmanepada"),
    (F,"jū","3","1"): ("Kümmel, Vedische Verbliste, s.v. jū","jUjuva~","Tudadi","Let","3","1","Parasmaipada"),
    (F,"ran","2","3"): ("Macdonell, Vedic Grammar: perfect imperative","rarARa~","Bhvadi","Lot","2","3","Parasmaipada"),
}

def request(group, row):
    f = row.split("\t")
    if len(f) != 10 or f[5:7] != ["", ""]:
        return None
    route = ROUTES.get((group, f[4], f[7], f[8]))
    if route is None:
        return None
    source, root, gana, lakara, person, number, voice = route
    return {"source": source, "original_cell": f[7:9],
            "alternative_cell": [person, number], "historical_stem_proxy": root,
            "native_request": {"mode":"tinanta", "expression":
                f"(tiN (:DAtu ({root} {gana})) ({lakara} kartari {PERSON[person]} {NUMBER[number]}))",
                "chandasi":True, "dhatu_pada":voice},
            "interpretation":"preformed_historical_stem_inflection_proxy",
            "independently_adjudicated":False, "production_authorized":False}

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def native_replay(binary, query):
    response = json.loads(subprocess.check_output([str(Path(binary).resolve())],
                       input=json.dumps(query).encode(), timeout=20))
    if response.get("authorized") is not False or response.get("executed") is not False:
        raise ValueError("native response violated authorization boundary")
    if not isinstance(response.get("report", {}).get("variants"), list):
        raise ValueError("native variant report missing")
    return response

def run(raw, binary):
    cache = {}
    for (group, row) in sorted(raw):
        req = request(group,row)
        if req is None:
            continue
        key = json.dumps(req["native_request"],sort_keys=True)
        if key not in cache:
            cache[key] = native_replay(binary,req["native_request"])
        response = cache[key]
        variants = response["report"]["variants"]
        outputs = sorted({v["surface_slp1"] for v in variants})
        # Evaluation only: the expected form enters here, after all requests.
        yield dict(req, group=group,source_row=row, native_response=response,
                   outputs=outputs, surface_match=source_slp(row.split("\t")[3]) in outputs)

def frozen(parent, fresh):
    if load(parent)!=load(fresh):
        raise ValueError("CERT80 frozen evidence changed")

def score(raw, alt, replay):
    expected = {k:request(*k) for k in raw if request(*k) is not None}
    if set(replay)!=set(expected):
        raise ValueError("scope changed")
    initial = {k for k,r in raw.items() if r["status"]=="exact"}
    prior = {k for k,r in alt.items() if r["exact_candidates"]} - initial
    hits = set()
    for k,r in replay.items():
        if any(r.get(field)!=value for field,value in expected[k].items()):
            raise ValueError("unapproved scope, metadata or certainty")
        response=r["native_response"]
        if response.get("authorized") is not False or response.get("executed") is not False:
            raise ValueError("native authorization violation")
        outputs=sorted({v["surface_slp1"] for v in response["report"]["variants"]})
        exact=source_slp(k[1].split("\t")[3]) in outputs
        if r["outputs"]!=outputs or r["surface_match"] is not exact:
            raise ValueError("native output or comparison changed")
        if exact:
            hits.add(k)
    new=hits-initial-prior
    union=initial|prior|hits
    return {"total":len(raw),"strict_exact":len(initial),"prior_alternate_additional":len(prior),
            "new_proxy_attempts":len(replay),"new_proxy_matches":len(hits),
            "new_additional_proxy_matches":len(new),"combined_diagnostic":len(union),
            "remaining_without_match":len(raw)-len(union),
            "new_by_group":dict(Counter(k[0] for k in new)),
            "new_matches":[{"group":g,"source_row":r} for g,r in sorted(new)],
            "independent_approvals":0,"production_authorized":False}

def main():
    p=argparse.ArgumentParser()
    for arg in ("parent_raw","parent_alt","fresh_raw","fresh_alt","binary","output"):
        p.add_argument(arg)
    args=p.parse_args()
    frozen(args.parent_raw,args.fresh_raw)
    frozen(args.parent_alt,args.fresh_alt)
    raw, alt = load(args.fresh_raw),load(args.fresh_alt)
    records=list(run(raw,args.binary))
    Path(args.output).write_text("".join(json.dumps(r,ensure_ascii=False,sort_keys=True)+"\n" for r in records))
    result=score(raw,alt,load(args.output))
    result["native_binary_sha256"]=sha(args.binary)
    print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__=="__main__":
    main()
