"""Replay 39 frozen contrast fixtures plus two answered clarifications on revised RC4."""
import argparse,hashlib,json,platform,sys,zipfile
from collections import Counter,defaultdict
from copy import deepcopy
from datetime import UTC,datetime
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
FIXTURE_SHA="fa13c7d462c65a4d251a8024d45f7a5244241e52b2294cbbb3d79f7382fa7dba"
ARCHIVE_BASELINE_SHA="d74006b047b9d380e47c600a52e495b424a844cfbff7eb96b023c289e093b863"
def jsonn(x):
    return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(",",":"))
def hashbytes(b):return hashlib.sha256(b).hexdigest()
def expect_failure(f):
    try:f()
    except ValueError:return True
    return False
def compare(expected,observed,case):
    want=expected["status"]
    if want in ("invalid","gap"):
        if observed["status"]!="invalid":return False
        if case["mode"]=="raw":return True
        # Compare semantic error category words regardless of the renderer's conjunctions.
        return all(x.casefold() in observed["reason"].casefold() for x in expected["reason"].split())
    return all(observed.get(k)==v for k,v in expected.items())

def process(c):
    from core080.paragraph_rc4 import review, approval, execute, replay,parse_paragraph,review_proposals
    from core080.math_compute_rc4 import run as calc,verify as calc_verify
    from core080.grounded089 import Ed25519PrivateKey,sign,pubkey
    want=c["expected"]["status"];mode=c["mode"]
    try:
        if mode=="compute":
            cert=calc(c["source"])
            values=cert["payload"]["outputs"]
            changed=deepcopy(cert);changed["payload"]["outputs"][0]["value"]="altered"
            changed["sha256"]=hashbytes(jsonn(changed["payload"]).encode())
            return dict(status="run",value=values[0]["value"],
                replay=calc_verify(c["source"],cert),tamper_blocked=not calc_verify(c["source"],changed))
        if mode=="raw":
            v=parse_paragraph(c["source"])
            return dict(status="parsed",data=v)
        src,snap=c["task"],c["snapshot"]
        if mode.startswith("proposal"):
            response=review_proposals(c["source"],{"option_1":src},snap,
                selected="option_1" if mode=="proposal_selected" else None)
            if mode=="proposal_selected":
                return dict(status=response["review"]["state"],human_selection=True,
                            source_bound="provenance" in response["paragraph"],execution_attempted=False)
            return dict(status=response["state"],human_selection=False,execution_attempted=False)
        ans=c["answers"];p=review(src,snap,ans)
        if p["state"]!="ready":
            return {k:v for k,v in p.items() if k!="state"}|dict(status=p["state"])
        if want!="run":return dict(status="ready",execution_attempted=False)
        key=lambda token:Ed25519PrivateKey.from_private_bytes(hashlib.sha256(("PUBLIC RC4 CONTRAST FIXTURE "+token).encode()).digest())
        authority=pubkey(key("authority"))
        actors={x["actor"] for x in p["steps"]}
        owners={x:pubkey(key(x)) for x in sorted(actors)}
        signed=dict(policy=sign(key("authority"),approval("policy",p)),
                    actors={x:sign(key(x),approval("actor",p,x)) for x in owners})
        unsigned=expect_failure(lambda:execute(src,snap,ans,dict(policy="BAD",actors=signed["actors"]),owners,authority))
        r=execute(src,snap,ans,signed,owners,authority)
        changed=deepcopy(r);changed["events"][0]["status"]="fabricated"
        out=dict(status="run",events=[[x["id"],x["object"],x["status"]] for x in r["events"]],
                 time=datetime.fromtimestamp(r["events"][0]["at"],UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
                 replay=replay(r,src,snap,ans,owners,authority),
                 tamper_blocked=not replay(changed,src,snap,ans,owners,authority),unsigned_blocked=unsigned)
        return out
    except ValueError as e:
        return dict(status="invalid",reason=str(e))
    except Exception as e:
        return dict(status="crash",reason=type(e).__name__+": "+str(e))

# Preserve the original fixture and baseline expectations verbatim. Only
# these eight feature-change expectations are replaced during a revision run.
NEW={
 "Q05":{"status":"clarifying","kind":"cardinality","key":"step.send.object",
        "candidates":[["draftK","draftM"],["draftK","draftQ"],["draftK","draftZ"],["draftM","draftQ"],["draftM","draftZ"],["draftQ","draftZ"]]},
 "Q06":{"status":"clarifying","kind":"selection policy","key":"step.send.object.policy","candidates":["first_by_id"]},
 "G07":{"status":"run","events":[["send","draftK","completed"]]},
 "P02":{"status":"run","value":{"numerator":7,"denominator":25}},
 "P03":{"status":"run","value":{"numerator":13,"denominator":50}},
 "P04":{"status":"run","value":{"numerator":27,"denominator":100}},
 "P05":{"status":"run","value":{"numerator":-27,"denominator":100}},
 "P09":{"status":"invalid","reason":"explicit scale and tie policy"},
}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path)
    ns=p.parse_args()
    data=(ROOT/"validation_rc4"/"contrast_cases.json").read_bytes()
    if hashbytes(data)!=FIXTURE_SHA:raise SystemExit("frozen contrast fixtures changed")
    cases=json.loads(data)
    rows=[]
    for c in cases:
        expected=NEW.get(c["id"],c["expected"])
        observed=process({**c,"expected":expected})
        passed=compare(expected,observed,c)
        if observed["status"]=="run":
            passed=passed and observed["replay"] and observed["tamper_blocked"] and observed.get("unsigned_blocked",True)
        rows.append(dict(id=c["id"],family=c["family"],passed=passed,expected=expected,observed=observed,
                         expectation_changed=c["id"] in NEW))
    for name,answer,statuses in (
        ("Q05",["draftM","draftQ"],[["send","draftM","completed"],["send","draftQ","denied"]]),
        ("Q06","first_by_id",[["send","draftK","completed"]])):
        c=deepcopy(next(x for x in cases if x["id"]==name))
        c["answers"]={"step.send.object" if name=="Q05" else "step.send.object.policy":answer}
        c["expected"]={"status":"run","events":statuses}
        observed=process(c)
        passed=compare(c["expected"],observed,c) and all(observed.get(x) for x in ("replay","tamper_blocked","unsigned_blocked"))
        rows.append(dict(id=name+"_answer",family="clarification_followthrough",passed=passed,expected=c["expected"],observed=observed))
    obs=[r["observed"] for r in rows if r["observed"]["status"]=="run"]
    stats=dict(python=platform.python_version(),baseline_sha256=ARCHIVE_BASELINE_SHA,frozen_fixture_sha256=FIXTURE_SHA,
       original_cases=len(cases),revised_expectations=len(NEW),followthrough=2,passed=sum(r["passed"] for r in rows),
       replays=sum(o["replay"] for o in obs),tamper_rejections=sum(o["tamper_blocked"] for o in obs),
       unsigned_workflow_rejections=sum(o.get("unsigned_blocked",False) for o in obs),cases=rows)
    if ns.output:ns.output.write_text(json.dumps(stats,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps({k:v for k,v in stats.items() if k!="cases"},ensure_ascii=False,indent=2))
    if stats["passed"]!=len(rows):
        for row in rows:
            if not row["passed"]:print(json.dumps(row,ensure_ascii=False))
        raise SystemExit(1)
if __name__=="__main__": main()
