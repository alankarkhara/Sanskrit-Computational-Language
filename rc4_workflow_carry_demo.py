"""Local workflow scope examples; synthetic approval controls never dispatch work."""
from copy import deepcopy
import argparse
import json
from pathlib import Path

from core080.english_prose_rc4 import review_english, translate, verify_translation
from core080.grounded089 import pubkey, sign
from core080.paragraph_rc4 import approval, execute, parse_paragraph, review
from rc4_peer_demo import key

ROOT=Path(__file__).resolve().parent/"rc4_examples"
OPS={"observe":"read","share":"give","transfer":"transfer"}
SHARE="Have Sita share noteB with Rama at 2026-12-07T17:30:00Z"
FOLLOW="Then have Rama read it at 2026-12-07T18:15:00Z after step 1 succeeds."
DEADLINE=SHARE+" before 2026-12-07T18:00:00Z"
CASES={"deadline":DEADLINE+". "+FOLLOW,
       "boundary":"If supervisor_confirmed is true, "+SHARE+".\n\nThen have Rama read noteB at 2026-12-07T18:15:00Z after step 1 succeeds.",
       "actor":"Have Rama read noteB at 2026-12-07T18:05:00Z. Then have the same actor read noteB at 2026-12-07T18:10:00Z. Have Sita read noteB at 2026-12-07T18:15:00Z."}

NATIVE='''(pariccheda explicit_deadline_exception
 (vyāpti base
  (lakṣya (sūcī send readback))
  (antima "2026-12-07T18:00:00Z"))
 (vyāpti later
  (lakṣya (sūcī readback))
  (mātṛ base)
  (niṣedha base antima)
  (antima "2026-12-07T18:30:00Z"))
 (pada send (kartā Sita) (kriyā give) (karma noteB) (sampradāna Rama) (kāla "2026-12-07T17:30:00Z"))
 (pada readback (kartā Rama) (kriyā read) (karma (tad send)) (kāla "2026-12-07T18:15:00Z") (apekṣā send)))'''


def snapshot():
    return json.loads((ROOT/"snapshot.json").read_text())


def approve_fixture(plan):
    """Public test keys only. Do not use outside the synthetic demonstration."""
    owners={s["actor"]:key(s["actor"]) for s in plan["steps"]}
    authority=key("Authority")
    proofs=dict(policy=sign(authority,approval("policy",plan)),
                actors={a:sign(k,approval("actor",plan,a)) for a,k in owners.items()})
    return proofs,{a:pubkey(k) for a,k in owners.items()},pubkey(authority)


def picked(source,snap,report,label):
    return review_english(source,snap,operations=OPS,selected=label,translation_digest=report["translation_digest"])


def run():
    results={}
    s=snapshot()
    source=CASES["deadline"]
    r=translate(source,operations=OPS)
    assert verify_translation(r) and len(r["candidates"])==2
    assert r["ambiguities"][0]["options"]==[["step1"],["step1","step2"]]
    results["ambiguous_deadline"]=r
    short=picked(source,s,r,"reading1")
    shortplan=short["review"]
    assert shortplan["state"]=="ready" and shortplan["steps"][0]["end"] is not None
    assert shortplan["steps"][1]["end"] is None and shortplan["steps"][1]["needs"]==["step1"]
    results["share_only_keeps_required_success"]=shortplan
    try:
        picked(source,s,r,"reading2")
    except ValueError as exc:
        assert "exclusive deadline: step2" in str(exc)
        results["both_steps_conflict"]=str(exc)
    else:
        raise AssertionError("read scheduled after inherited deadline became reviewable")
    isolated=translate(DEADLINE+" for this step only. "+FOLLOW,operations=OPS)
    only,=isolated["candidates"].values()
    assert only["paragraph_scope_trace"][0]["stop"]["reason"]=="explicit_local_scope"
    assert only["paragraph"]["scopes"][0]["targets"]==["step1"]
    results["explicit_local_deadline"]=isolated

    r=translate(CASES["boundary"],operations=OPS)
    option,=r["candidates"].values()
    assert option["paragraph_scope_trace"][0]["stop"]["reason"]=="paragraph_boundary"
    assert option["paragraph"]["scopes"][0]["targets"]==["step1"]
    results["guard_stops_at_blank_line"]=r
    r=translate(CASES["actor"],operations=OPS)
    option,=r["candidates"].values()
    a,=option["paragraph_scope_trace"]
    assert a["stop"]["reason"]=="new_explicit_actor" and a["source_span"]["text"]=="Rama"
    assert [step["actor"] for step in option["paragraph"]["steps"]]==["Rama","Rama","Sita"]
    results["actor_carry_lineage"]=r
    r=translate(CASES["actor"].replace(". Then", ".\n\nThen",1),operations=OPS)
    assert (r["state"],r["code"])==("clarify_source","actor_carry_boundary")
    results["actor_cannot_leak"]=r

    t=parse_paragraph(NATIVE)
    p=review(t,s)
    assert p["steps"][0]["end"]<p["steps"][1]["at"]<p["steps"][1]["end"]
    assert p["steps"][1]["needs"]==["send"]
    scope=p["field_witnesses"]["readback"]["deadline"]
    assert scope["candidates"][0]["suppressed_by"][0]["by"]["id"]=="later"
    results["named_exception_changes_deadline_only"]=p

    try:
        execute(short["paragraph"],s,{}, {}, {}, "")
    except ValueError:
        results["approval_still_required"]={"test":"unsigned execution rejected"}
    else:
        raise AssertionError("a reviewed paragraph executed without approvals")
    missing_grant=deepcopy(s)
    missing_grant["grants"]=[]
    plan=review(short["paragraph"],missing_grant)
    proof,owner,authority=approve_fixture(plan)
    sim=execute(short["paragraph"],missing_grant,{},proof,owner,authority)
    assert [e["status"] for e in sim["events"]]==["denied","blocked"]
    results["synthetic_denial_blocks_read"]={"statuses":[e["status"] for e in sim["events"]],
                                           "mode":"signed local simulation only"}
    return dict(passed=len(results),cases=results)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path)
    a=p.parse_args()
    r=run()
    if a.output:
        a.output.write_text(json.dumps(r,ensure_ascii=False,sort_keys=True,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"passed":r["passed"]}))


if __name__=="__main__":
    main()
