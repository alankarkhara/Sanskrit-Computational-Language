"""Reproduce the finite workflow study. Run from the extracted package root."""
import itertools
import json
import sys
from collections import Counter
from copy import deepcopy
from pathlib import Path
from core080.grounded089 import Ed25519PrivateKey, pubkey, sign
from core080.workflow import approval_message
from core080.rc3 import review_workflow, execute_workflow, replay_workflow
from validation_rc3.reference import scenarios, expected

keys = {p: Ed25519PrivateKey.generate() for p in ("Sita","Rama","authority")}
owners = {p:pubkey(keys[p]) for p in ("Rama","Sita")}
authority = pubkey(keys["authority"])
docs = dict.fromkeys(("letterA","letterB"), "Identical letter.")
source = "Sita gives the letter to Rama. Rama reads it. Rama gives it to Sita. Sita reads it."
sanskrit = ("sītā rāmāya patraṃ dadāti । rāmaḥ tat patraṃ paṭhati । "
            "rāmaḥ sītāyai tat patraṃ dadāti । sītā tat patraṃ paṭhati ।")
counts = Counter()
errors = []
examples = {}
contexts = {}


def context(request, oid, grants, giver="Sita", answers=None):
    return dict(task_id="workflow-research", request=request, answers=answers or {},
                people=["Sita","Rama"], documents=docs, initial_holders=[[giver,oid]], grants=grants)


def observe(ctx):
    msg = approval_message(ctx)
    proofs = dict(policy=sign(keys["authority"], ["policy",msg]),
                  actors={p:sign(keys[p], ["actor",p,msg]) for p in owners})
    return execute_workflow(ctx, proofs, owners, authority)


def check(group, case, ok):
    counts[group] += 1
    if not ok:
        errors.append(dict(group=group, case=case))


def statuses(record):
    return [e["status"] for e in record["events"]]


def study():
    for number,c in enumerate(scenarios(), 1):
        g,r,oid = c["giver"],c["recipient"],c["choice"]
        grants = []
        for k,rights in c["permissions"].items():
            if rights["deliver"]:
                grants.append(["give",g,k,r])
            if rights["read"]:
                grants.append(["read",r,k,None])
        ref = expected(c)
        ctx = context(dict(language="sa",source=c["source"]),oid,grants,g,{"1":oid})
        rec = observe(ctx)
        check("RC3 reference scenarios",number,statuses(rec)==[ref["give"],ref["read"]["status"]]
              and all(e["object"]==oid for e in rec["events"]) and replay_workflow(rec,ctx,owners,authority))

    for oid in docs:
        grants = [["give","Sita",oid,"Rama"],["read","Rama",oid,None],
                  ["give","Rama",oid,"Sita"],["read","Sita",oid,None]]
        for bits in itertools.product((False, True),repeat=4):
            wanted = ["completed"]*4
            if False in bits:
                stop = bits.index(False)
                wanted[stop:] = [["failed","denied","failed","denied"][stop]]+["blocked"]*(3-stop)
            for lang,request in [("en",source),("sa",dict(language="sa",source=sanskrit))]:
                ctx = context(request, oid, [g for g,b in zip(grants,bits) if b],answers={"1":oid})
                rec = observe(ctx)
                check("Four-action cases", [oid,bits,lang], statuses(rec)==wanted and
                      replay_workflow(rec,ctx,owners,authority) and
                      all(e["object"]==oid for e in rec["events"]))
                if oid=="letterB" and lang=="sa" and all(bits[:3]):
                    name = "allowed" if bits[3] else "last_read_denied"
                    examples[name] = rec
                    contexts[name] = deepcopy(ctx)

    mixed = "Sita gives letterB to Rama. Rama archives it. Rama reads it. Rama gives it to Sita."
    grants = [["give","Sita","letterB","Rama"],["archive","Rama","letterB",None],
              ["read","Rama","letterB",None],["give","Rama","letterB","Sita"]]
    for allow in (True, False):
        ctx = context(mixed,"letterB",[g for g in grants if allow or g[0] != "archive"])
        rec = observe(ctx)
        desired = ["completed"] * 4 if allow else ["completed","denied","blocked","blocked"]
        check("Mixed verbs",allow,statuses(rec)==desired and replay_workflow(rec,ctx,owners,authority)
              and ["Rama","letterB"] in rec["final"]["holds"]
              and rec["final"]["archived"]==([["Rama","letterB"]] if allow else []))

    grant = [["read","Sita","letterA",None],["archive","Sita","letterA",None]]
    for n in (1,3,7,64,257):
        steps = [dict(actor="Sita",verb="read",object="letterA" if i==0 else {"from_step":i})
                 for i in range(n)]
        steps[-1]["verb"]="archive"
        ctx=context(steps,"letterA",grant)
        rec=observe(ctx)
        check("Variable length",n,statuses(rec)==["completed"]*n and
              rec["final"]["archived"]==[["Sita","letterA"]] and replay_workflow(rec,ctx,owners,authority))

    ctx=context("Sita archives letterA.","letterA",[])
    rec=observe(ctx)
    check("Negative controls","archive permission",statuses(rec)==["denied"] and rec["final"]["archived"]==[])
    ctx=context("Rama reads letterA.","letterA",[["read","Rama","letterA",None]])
    rec=observe(ctx)
    check("Negative controls","missing holding",rec["events"][0].get("reason")=="missing holding")
    ambiguous="Sita reads letterA. Sita reads letterB. Sita archives it."
    review=review_workflow(ambiguous,docs,owners)
    check("Negative controls","clarification",review["state"]=="clarifying" and review["step"]==3
          and review["candidates"]==sorted(docs))
    check("Clarification","resolved",review_workflow(ambiguous,docs,owners,{"3":"letterB"})["steps"][-1]["object"]=="letterB")
    for key in ("events","final","context","proofs"):
        changed=deepcopy(rec)
        changed[key]={}
        check("Negative controls","modified "+key,not replay_workflow(changed,ctx,owners,authority))
    for raw in ([dict(actor="Sita",verb="erase",object="letterA")],
                [dict(actor="Sita",verb="read",object={"from_step":1})]):
        try:
            review_workflow(raw,docs,owners)
        except ValueError:
            check("Negative controls",raw,True)
        else:
            check("Negative controls",raw,False)


if __name__=="__main__":
    study()
    out=Path(sys.argv[1] if len(sys.argv)>1 else "workflow_results")
    out.mkdir(exist_ok=True)
    for name,obj in dict(summary=dict(tested=counts, counterexamples=errors),
                         records=examples, trusted_contexts=contexts, trusted_public_keys=dict(owners=owners, authority=authority)).items():
        (out/(name+".json")).write_text(json.dumps(obj,ensure_ascii=False,indent=2))
    print(dict(counts), "counterexamples:",len(errors))
    sys.exit(bool(errors))
