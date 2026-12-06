"""Two local programs exchange and replay Sanskrit context review evidence."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import subprocess
import sys

from core080.grounded088 import digest
from core080.wire100 import VERSION, MAX_FRAME_BYTES, ReceiveSequence, decode, encode
from grammar.causal_roles_rc4 import analyze_cause

CASES = {
    "circumstance": ("yavanāḥ śayānāḥ bhuñjate", "accompanying_circumstance_in_text"),
    "reason": ("harim paśyan mucyate", "reason_presented_in_text"),
    "purpose": ("arjayan vasati", "purpose_expressed_in_text"),
    "background": ("saḥ goṣu duhyamānāsu gataḥ", "temporal_background_in_text"),
    "ambiguous": ("harim paśyan gacchati", "relation_needs_clarification"),
    "altered": ("saḥ goṣu duhyamānāsu gataḥ", "temporal_background_in_text"),
}
ROOT = Path(__file__).resolve().parent


def _need(ok, why):
    if not ok:
        raise ValueError(why)


def frame(case, sender, kind, **payload):
    return dict(version=VERSION, session=f"rc4-context-{case}", sequence=0,
                sender=sender, kind=kind, payload=payload)


def stdin_frame():
    raw=sys.stdin.buffer.read(MAX_FRAME_BYTES+1)
    parsed=decode(raw)
    _need(encode(parsed)==raw,"expected a canonical review frame")
    return parsed


def respond(case, request):
    # Source is independently pinned by this synthetic demo, not trusted from
    # the request, and the wire never grants action authority.
    source,_=CASES[case]
    _need(request==frame(case,"Verifier","request",source_digest=digest(source)),
          "unmatched review request")
    result=analyze_cause(source)
    if case=="altered":
        # A contrast fixture: change a label and rehash to show a checksum
        # cannot substitute for independent grammatical replay.
        result["readings"][0]["relation"]["kind"]="reason_presented_in_text"
        result["report_digest"]=digest({k:v for k,v in result.items() if k!="report_digest"})
    return frame(case,"Reviewer","result",report=result)


def receive(case,response):
    source,_=CASES[case]
    _need(response==frame(case,"Reviewer","result",**response["payload"]),"unexpected response routing")
    ReceiveSequence().accept(response)
    payload=response["payload"]
    _need(set(payload)=={"report"},"invalid evidence payload")
    exact=payload["report"]==analyze_cause(source)
    return {"replayed":exact,"reason":"exact_review_replay" if exact else "recomputed_report_mismatch"}


def run(case):
    source,expected=CASES[case]
    req=frame(case,"Verifier","request",source_digest=digest(source))
    child=subprocess.run([sys.executable,"-B",str(__file__),"--reviewer",case],
                         input=encode(req),capture_output=True,check=True,timeout=10,cwd=ROOT)
    response=decode(child.stdout)
    _need(encode(response)==child.stdout,"reviewer response was not canonical")
    verdict=receive(case,response)
    r=response["payload"]["report"]
    actual=r["readings"][0]["relation"]["kind"]
    if case=="altered":
        passed=verdict=={"replayed":False,"reason":"recomputed_report_mismatch"} and actual!=expected
    else:
        passed=(verdict["replayed"] and actual==expected and r["state"]=="review_only"
                and r["executable_candidates"]==[] and r["causal_link_verified"] is False
                and r["authority_inferred"] is False)
    if case=="background":
        roles=r["readings"][0]["bindings"]
        passed=passed and "background_actor" not in roles and roles["background_patient"]["lemma"]=="go"
    return dict(passed=passed,expected_relation=expected,observed_relation=actual,
                request=req,response=response,verdict=verdict)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--reviewer",choices=CASES,help=argparse.SUPPRESS)
    p.add_argument("--output",type=Path)
    a=p.parse_args()
    if a.reviewer:
        sys.stdout.buffer.write(encode(respond(a.reviewer,stdin_frame())))
        return 0
    cases={n:run(n) for n in CASES}
    report={"schema":"scl.rc4.context-peer-demo/1","passed":sum(r["passed"] for r in cases.values()),
            "total":len(cases),"cases":cases}
    if a.output:
        with a.output.open("x",encoding="utf-8") as out:
            json.dump(report,out,ensure_ascii=False,indent=2)
            out.write("\n")
    print(json.dumps({k:v for k,v in report.items() if k!="cases"},indent=2))
    return 0 if all(r["passed"] for r in cases.values()) else 1


if __name__=="__main__":
    raise SystemExit(main())
