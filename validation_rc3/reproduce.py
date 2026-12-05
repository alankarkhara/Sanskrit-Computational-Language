"""Run from any directory. Outputs go to a NEW directory passed as the argument."""
import gzip
import hashlib
import json
import platform
import sys
import tempfile
import zipfile
from collections import Counter, defaultdict
from pathlib import Path
from reference import DOCS, scenarios, expected, pending

ROOT = Path(__file__).resolve().parent
out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=False)
sys.path.insert(0, str(ROOT.parent))
from core080.rc3 import submit, verified_report
from demo_sequence import compile_sequence, run, replay, Ed25519PrivateKey, sign, pubkey
import cryptography

def test_key(label):
    return Ed25519PrivateKey.from_private_bytes(hashlib.sha256(("PUBLIC RC3 TEST "+label).encode()).digest())

def emit(handle, row):
    handle.write(json.dumps(row, ensure_ascii=False, sort_keys=True)+"\n")

def project(plan,result):
    give = plan["give"]
    receipt = result["give"].get("evidence",{}).get("receipt")
    return dict(giver=give["proposal"]["contract"]["requester"], recipient=give["recipient"],
                reader=plan["read"]["reader"], object=give["proposal"]["contract"]["object_id"],
                read_object=plan["read"]["object_id"], give=result["give"]["status"],
                read=result["read"], receipt=None if receipt is None else
                {k:receipt[k] for k in ("giver","recipient","document")}, mailbox=result["mailbox"])

keys={p:test_key(p) for p in ("Rama","Sita","authority")}
authority=pubkey(keys["authority"])
props=defaultdict(Counter)
outcomes=Counter()
seen=set()
pending_plans={}
order_groups=defaultdict(list)
permission_groups=defaultdict(list)
failures=[]
def check(name, ok, detail):
    props[name]["tested"]+=1
    props[name]["passed"]+=int(ok)
    if not ok:
        failures.append(dict(check=name, **detail))

with (out/"resolved.jsonl").open("w") as rows, (out/"unresolved.jsonl").open("w") as unresolved, gzip.open(out/"transcripts.jsonl.gz","wt",encoding="utf8") as evidence:
    for case in scenarios():
        source,oid=case["source"],case["choice"]
        rights=case["permissions"]
        giver,receiver=case["giver"],case["recipient"]
        state=tuple((r["deliver"],r["read"]) for r in rights.values())
        identity=(source,oid,state)
        if identity in seen: raise ValueError("Duplicate scenario")
        seen.add(identity)
        row=dict(id=len(seen),input=case,expected=expected(case))
        if source not in pending_plans:
            clarification=submit(source,DOCS,"delivery")
            check("public_clarification",clarification=={"state":"clarifying","candidates":sorted(DOCS)},dict(source=source))
            p=compile_sequence(source,DOCS,"delivery")
            pending_plans[source]=p
            try:
                run(p,DOCS,{}, {}, {},authority)
                refusal="executed"
            except ValueError as exc:
                refusal=str(exc)
            obs=dict(state=p["give"]["state"], candidates=p["give"]["candidates"], bound=p["read"]["object_id"],
                     has_proposal="proposal" in p["give"], execution=refusal)
            item=dict(source=source,expected=pending(),observed=obs)
            check("unresolved",obs==pending(),item)
            emit(unresolved,item)
        plan=compile_sequence(source,DOCS,"delivery",oid)
        policy=dict(deliver=[[giver,receiver,k] for k,r in rights.items() if r["deliver"]],
                    read=[[receiver,k] for k,r in rights.items() if r["read"]])
        signer=keys[giver]
        signatures=dict(owner=sign(signer,["owner",plan["give"]]),grant=sign(keys["authority"],["grant",plan["give"]]),
                        sequence=sign(signer,["sequence approval",plan]),policy=sign(keys["authority"],["sequence policy",plan,policy]))
        owner_keys={giver:pubkey(signer)}
        trust=dict(documents=DOCS,policy=policy,owner_keys=owner_keys,authority=authority,task_id="delivery")
        transcript=submit(source,choice=oid,signatures=signatures,**trust)
        result=transcript["result"]
        report=verified_report(transcript,source=source,choice=oid,**trust)
        spec=row["expected"]
        check("public_report",report==dict(verification="verified",document=oid,delivery=spec["give"],read=spec["read"]["status"]),row)
        if result["give"]["status"]=="completed":
            from copy import deepcopy
            altered=deepcopy(transcript)
            altered["result"]["give"]["evidence"]["receipt"]["document"]="altered"
            check("altered_receipt_rejected",verified_report(altered,source=source,choice=oid,**trust)=={"verification":"failed"},row)
        emit(evidence,transcript)
        observed=project(plan,result)
        row.update(observed=observed,replay=replay(transcript))
        emit(rows,row)
        exact=observed==row["expected"]
        check("reference_conformance",exact,row)
        check("P2_object_identity",observed["object"]==observed["read_object"]==oid and
              (observed["receipt"] is None or observed["receipt"]["document"]==observed["read"].get("document")==oid),row)
        if not rights[oid]["deliver"]:
            check("P3_failed_delivery_blocks_read",observed["give"]=="failed" and observed["read"]=={"status":"blocked"} and not observed["mailbox"],row)
        if rights[oid]["deliver"] and not rights[oid]["read"]:
            check("P4_denial_preserves_delivery",exact,row)
        check("P5_replay_agrees_with_spec",row["replay"] and exact,row)
        order_groups[(giver,oid,state)].append(row)
        permission_groups[(source,oid,tuple(rights[oid].values()))].append(row)
        outcomes[(observed["give"],observed["read"]["status"])]+=1

for group in order_groups.values():
    roles=[(r["observed"]["giver"],r["observed"]["recipient"],r["observed"]["reader"]) for r in group]
    c=group[0]["input"]
    ok=len(group)==6 and set(roles)=={(c["giver"],c["recipient"],c["recipient"])}
    check("P1_word_order_preserves_roles",ok,dict(cases=group))
for group in permission_groups.values():
    ok=len(group)==4 and all(r["observed"]==group[0]["observed"] for r in group)
    check("unselected_permissions_invariant",ok,dict(cases=group))
if (len(seen),len(pending_plans),len(order_groups),len(permission_groups))!=(384,12,64,96):
    raise AssertionError("Domain coverage mismatch")
with (out/"counterexamples.jsonl").open("w") as f:
    for item in failures: emit(f,item)
summary=dict(resolved=len(seen),unresolved=len(pending_plans),checks=props,
             outcomes={"/".join(k):v for k,v in outcomes.items()},counterexamples=len(failures),
             python=platform.python_version(),cryptography=cryptography.__version__)
(out/"summary.json").write_text(json.dumps(summary,indent=2))
print(json.dumps(summary,indent=2))
sys.exit(bool(failures))
