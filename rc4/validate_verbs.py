"""Reproduce signed declarative-verb cases or replay a saved evidence bundle."""
import argparse
from copy import deepcopy
from itertools import product
import json
from pathlib import Path

from core080.grounded089 import Ed25519PrivateKey, pubkey, sign
from core080.rc3 import execute_workflow, review_workflow, replay_workflow
from core080.workflow import approval_message

ROOT=Path(__file__).resolve().parent
SOURCE="rāmaḥ patraṃ paṭhati ।"
TEXT="Rama reads the letter."


def load(name):
    return json.loads((ROOT/"verb_definitions"/(name+".json")).read_text())


def base():
    return dict(task_id="declarative-example",people=["Rama"],initial_holders=[["Rama","letterB"]],
                documents={"letterA":SOURCE,"letterB":SOURCE},
                request="Rama translates the letter as edition. Rama reads edition.",
                answers={},definitions=[load("translate")],translations={"English":{SOURCE:TEXT}},
                grants=[["read","Rama","letterB",None],["read","Rama","edition",None]],
                primitive_grants=[["lookup_translation","Rama","letterB","English"],
                                  ["create_document","Rama","letterB","edition"]])


def review(ctx):
    return review_workflow(ctx["request"],ctx["documents"],ctx["people"],ctx["answers"],
                           definitions=ctx["definitions"])


def approved(ctx, actor, authority):
    msg=approval_message(ctx)
    return dict(actors={"Rama":sign(actor,["actor","Rama",msg])},policy=sign(authority,["policy",msg]))


def study():
    actor,authority=Ed25519PrivateKey.generate(),Ed25519PrivateKey.generate()
    owners,auth={"Rama":pubkey(actor)},pubkey(authority)
    checks={}
    examples={}
    ctx=base()

    def check(label,passed):
        if label in checks:
            raise ValueError("duplicate check")
        checks[label]=bool(passed)

    def run(name,c):
        proofs=approved(c,actor,authority)
        record=execute_workflow(c,proofs,owners,auth)
        check("replay "+name,replay_workflow(record,c,owners,auth))
        examples[name]={"trusted_context":deepcopy(c),"record":record}
        return record

    turns=[review(ctx)]
    check("ambiguous identical letters",turns[-1]["candidates"]==["letterA","letterB"])
    ctx["answers"]["1"]="letterB"
    turns.append(review(ctx))
    check("missing language",turns[-1]["answer_key"]=="1.language")
    ctx["answers"]["1.language"]="Elvish"
    check("invalid language reprompt",review(ctx)==turns[-1])
    ctx["answers"]["1.language"]="English"
    check("resolved roles",review(ctx)["state"]=="ready")
    for bits in product((False,True),repeat=3):
        c=deepcopy(ctx)
        if not bits[0]:
            c["grants"]=c["grants"][1:]
        c["primitive_grants"]=[g for g,b in zip(c["primitive_grants"],bits[1:]) if b]
        name="translate_"+''.join(str(int(x)) for x in bits)
        r=run(name,c)
        statuses=[e["status"] for e in r["events"]]
        wanted=dict(c["documents"])
        if all(bits):
            wanted["edition"]=TEXT
            check("subsequent read sees result",r["events"][1]["result"]=={"text":TEXT})
        check("permission matrix "+name,statuses==(["completed","completed"] if all(bits) else ["denied","blocked"])
              and r["final"]["documents"]==wanted)
    c=deepcopy(ctx)
    c["translations"]={}
    r=run("missing_translation",c)
    check("unsupported text fails atomically",r["events"][0]["status"]=="failed" and r["final"]["documents"]==ctx["documents"])
    c=deepcopy(ctx)
    c["request"]="Rama translates letterB into English as letterA."
    c["answers"]={}
    check("reject overwriting source registry",review(c)["field"]=="output")
    c=deepcopy(ctx)
    c["request"]="Rama copies letterB as edition. Rama archives edition."
    c.update(definitions=[load("copy")],answers={},translations={},primitive_grants=c["primitive_grants"][1:])
    c["grants"].append(["archive","Rama","edition",None])
    r=run("copy_then_archive",c)
    check("second data definition",r["events"][0]["trace"]==["read_text","create_document"]
          and r["final"]["documents"]["edition"]==SOURCE and r["final"]["archived"]==[["Rama","edition"]])
    c["request"]="Rama copies letterB as edition. Rama reads it."
    check("source and new copy require clarification",review(c)["candidates"]==["edition","letterB"])
    c=deepcopy(ctx)
    c["definitions"].append(load("copy"))
    c["request"]="Rama translates letterB into English as edition. Rama copies edition as duplicate. Rama reads duplicate."
    c["answers"]={}
    c["grants"].append(["read","Rama","duplicate",None])
    c["primitive_grants"].append(["create_document","Rama","edition","duplicate"])
    r=run("translate_then_copy",c)
    check("compose newly created document across verbs",
          [e["status"] for e in r["events"]]==["completed"]*3
          and r["events"][1]["result"]["source"]=="edition"
          and r["events"][2]["result"]=={"text":TEXT})
    original=examples["translate_111"]["record"]
    for group in ("context","final","events"):
        altered=deepcopy(original)
        altered[group]={}
        check("reject altered "+group,not replay_workflow(altered,ctx,owners,auth))
    for field in ("translations","definitions","answers"):
        altered=deepcopy(ctx)
        if field=="translations":
            altered[field]["English"][SOURCE]="Changed"
        elif field=="definitions":
            altered[field][0]["forms"].append("renders")
        else:
            altered[field]["1"]="letterA"
        check("reject changed signed "+field,not replay_workflow(original,altered,owners,auth))
    for case in ("unknown operation","reordered operations","verb alias collision"):
        c=deepcopy(ctx)
        d=c["definitions"][0]
        if case=="unknown operation":
            d["body"][1]["op"]="arbitrary_service"
        elif case=="reordered operations":
            d["body"].reverse()
        else:
            d["forms"].append("reads")
        try:
            review(c)
        except ValueError:
            check(case,True)
        else:
            check(case,False)
    return dict(owners=owners,authority=auth,clarification=turns,cases=examples,checks=checks,
                counterexamples=[k for k,v in checks.items() if not v])


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--replay",type=Path)
    parser.add_argument("--save",type=Path)
    args=parser.parse_args()
    if args.replay:
        b=json.loads(args.replay.read_text())
        required={"translate_"+''.join(map(str,x)) for x in product((0,1),repeat=3)}
        required.update(("copy_then_archive","missing_translation","translate_then_copy"))
        ok=set(b["cases"])==required and all(replay_workflow(v["record"],v["trusted_context"],b["owners"],b["authority"]) for v in b["cases"].values())
        print("Saved records verified:",len(required) if ok else 0)
        raise SystemExit(0 if ok else 1)
    b=study()
    if args.save:
        args.save.write_text(json.dumps(b,ensure_ascii=False,indent=2))
    print("Checks:",len(b["checks"]),"Counterexamples:",b["counterexamples"])
    raise SystemExit(bool(b["counterexamples"]))
