"""Generate and check typed-object research fixtures or replay a frozen bundle."""
import argparse
from copy import deepcopy
from itertools import product
import json
from pathlib import Path

from core080.grounded089 import Ed25519PrivateKey, pubkey, sign
from core080.rc3 import review_objects, execute_objects, replay_objects
from core080.typed_objects import SCHEMA, message

ROOT=Path(__file__).resolve().parent


def fixture():
    types=json.loads((ROOT/"typed_examples/types.json").read_text())
    sample=dict(value=21.5,unit="°C",captured_at="2026-12-05T10:00:00Z",source="simulator-1")
    objects=dict(letterB=dict(type="Document",state={"text":"Field note."},holders=["Sita"]))
    for oid in ("sensor17","sensor18"):
        objects[oid]=dict(type="Sensor",state=dict(sample),holders=["Sita"])
    steps=[]
    grants=[]
    for oid in ("letterB","sensor17"):
        steps.extend([dict(actor="Sita",verb="give",object=oid,recipient="Rama"),
                      dict(actor="Rama",verb="read",object=oid)])
        grants.extend([["Sita","give",oid,"Rama"],["Rama","read",oid,None]])
    return dict(schema=SCHEMA,task="typed-demo",types=types,objects=objects,
                people=["Sita","Rama"],steps=steps,grants=grants,answers={})


def study():
    keys={p:Ed25519PrivateKey.generate() for p in ("Sita","Rama","authority")}
    owners={p:pubkey(keys[p]) for p in ("Sita","Rama")}
    authority=pubkey(keys["authority"])
    checks={}
    examples={}

    def check(label,ok):
        checks[label]=bool(ok)

    def run(ctx):
        msg=message(ctx)
        proofs=dict(policy=sign(keys["authority"],["policy",msg]),
                    actors={p:sign(keys[p],["actor",p,msg]) for p in owners})
        return execute_objects(ctx,proofs,owners,authority)

    def reject(ctx):
        try:
            run(ctx)
        except ValueError:
            return True
        return False

    for bits in product((False,True),repeat=4):
        c=fixture()
        c["grants"]=[g for g,b in zip(c["grants"],bits) if b]
        # An authorized identical sibling cannot satisfy sensor17's grant.
        c["grants"].append(["Rama","read","sensor18",None])
        r=run(c)
        prefix=bits.index(False) if False in bits else 4
        want=["completed"]*prefix
        if prefix<4:
            want+=["denied"]+["blocked"]*(3-prefix)
        label="".join(str(int(b)) for b in bits)
        check("permissions "+label,[e["status"] for e in r["events"]]==want and
              r["final"]["letterB"]["holders"]==(["Rama","Sita"] if prefix>=1 else ["Sita"]) and
              r["final"]["sensor17"]["holders"]==(["Rama"] if prefix>=3 else ["Sita"]) and
              r["final"]["sensor18"]==c["objects"]["sensor18"] and replay_objects(r,c,owners,authority))
        if prefix>=3:
            examples[label]=dict(context=deepcopy(c),record=r)
    good=examples["1111"]
    rec=good["record"]
    check("typed read evidence",rec["events"][1]["evidence"]=={"text":"Field note."} and
          rec["events"][3]["evidence"]==fixture()["objects"]["sensor17"]["state"])
    c=fixture()
    c["steps"][2]["object"]={"type":"Sensor"}
    del c["steps"][2]["recipient"]
    check("ambiguous type selector",review_objects(c)["candidates"]==["sensor17","sensor18"] and reject(c))
    c["answers"]["3.object"]="sensor17"
    check("missing recipient",review_objects(c)["key"]=="3.recipient" and reject(c))
    c["answers"]["3.recipient"]="Rama"
    r=run(c)
    check("resolved workflow",r["events"]==rec["events"] and replay_objects(r,c,owners,authority))
    c["answers"]["1.object"]="sensor18"
    check("explicit object protected",reject(c))
    c=fixture()
    c["answers"]["3.recipient"]="Sita"
    check("explicit recipient protected",reject(c))
    c=fixture()
    c["steps"].append(dict(actor="Sita",verb="read",object="sensor17"))
    c["grants"].append(["Sita","read","sensor17",None])
    check("custody required after handover",run(c)["events"][-1]["reason"]=="missing holding")
    c=fixture()
    c["types"]["Switch"]={"state":{"on":"boolean"},"operations":{"inspect":{"effect":"observe","evidence":["on"]}}}
    c["objects"]["switch01"]=dict(type="Switch",state={"on":True},holders=["Rama"])
    c["steps"].append(dict(actor="Rama",verb="inspect",object="switch01"))
    c["grants"].append(["Rama","inspect","switch01",None])
    r=run(c)
    check("third type and new verb from data",r["events"][-1]["evidence"]=={"on":True} and replay_objects(r,c,owners,authority))
    for field,value in (("value",True),("captured_at","yesterday"),("unit",5)):
        c=fixture()
        c["objects"]["sensor17"]["state"][field]=value
        check("reject malformed "+field,reject(c))
    for label in ("catalog","sample","context","record","actor approval","authority approval"):
        c=deepcopy(good["context"])
        r=deepcopy(rec)
        if label=="catalog":
            c["types"]["Sensor"]["operations"]["read"]["evidence"]=["value"]
        elif label=="sample":
            c["objects"]["sensor17"]["state"]["value"]=23
        elif label=="context":
            c["task"]="other"
        elif label=="record":
            r["events"][3]["evidence"]["unit"]="K"
        elif label=="actor approval":
            del r["proofs"]["actors"]["Rama"]
        else:
            del r["proofs"]["policy"]
        check("reject changed "+label,not replay_objects(r,c,owners,authority))
    return dict(owners=owners,authority=authority,examples=examples,checks=checks,
                counterexamples=[k for k,v in checks.items() if not v])


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--save",type=Path)
    parser.add_argument("--replay",type=Path)
    args=parser.parse_args()
    if args.replay:
        b=json.loads(args.replay.read_text())
        ok=set(b["examples"])=={"1110","1111"} and all(
            replay_objects(x["record"],x["context"],b["owners"],b["authority"]) for x in b["examples"].values())
        print("Typed records verified:",2 if ok else 0)
        raise SystemExit(not ok)
    b=study()
    if args.save:
        args.save.write_text(json.dumps(b,ensure_ascii=False,indent=2))
    print("Typed checks:",len(b["checks"]),"counterexamples:",b["counterexamples"])
    raise SystemExit(bool(b["counterexamples"]))
