"""Stepwise ambiguity dialogue on synthetic examples; no live workflow."""
from copy import deepcopy
import argparse
import json
from pathlib import Path

from core080.paragraph_rc4 import execute
from core080.workflow_clarification_rc4 import confirm, dialogue, group_paragraphs, verify_dialogue
from rc4_workflow_carry_demo import OPS, DEADLINE, SHARE, approve_fixture, snapshot

MULTI = DEADLINE+". Then have Rama read it at 2026-12-07T18:15:00Z after the share."
OBJECT = ("Have Sita read noteA and noteB at 2026-12-07T17:25:00Z before 2026-12-07T18:00:00Z. "
          "Then have Sita read it at 2026-12-07T18:15:00Z.")
TRIGGER = SHARE+". Then have Rama read it at 2026-12-07T18:15:00Z after the share."


def reply(report, option):
    return dict(question_id=report["question"]["id"],option_id=option)


def run():
    cases={}
    r=dialogue(MULTI,operations=OPS)
    assert r["remaining_meanings"]==4 and r["question"]["kind"]=="deadline_scope"
    assert r["question"]["options"][1]["conflicts"][0]["step"]=="step2"
    cases["deadline_precedes_trigger_question"]=r
    narrowed=dialogue(MULTI,operations=OPS,answers=[reply(r,"option1")])
    assert narrowed["remaining_meanings"]==2 and narrowed["question"]["kind"]=="success_trigger"
    cases["remaining_trigger_question"]=narrowed
    stopped=dialogue(MULTI,operations=OPS,answers=[reply(r,"option2")])
    assert stopped["status"]=="revise_time_conflict" and len(stopped["history"])==1
    cases["infeasible_branch_stops_questions"]=stopped
    a=[reply(r,"option1"),reply(narrowed,"option2")]
    final=dialogue(MULTI,operations=OPS,answers=a)
    assert verify_dialogue(final,answers=a) and final["status"]=="confirm_interpretation"
    reviewed=confirm(MULTI,snapshot(),operations=OPS,answers=a,dialogue_digest=final["dialogue_digest"])
    assert reviewed["workflow"]["review"]["state"]=="ready"
    cases["confirmation_is_only_review"]=reviewed

    r=dialogue(OBJECT,operations=OPS)
    assert r["question"]["kind"]=="deadline_scope"
    cases["deadline_before_object"]=r
    after=dialogue(OBJECT,operations=OPS,answers=[reply(r,"option1")])
    assert after["question"]["kind"]=="object"
    assert {o["value"] for o in after["question"]["options"]}=={"noteA","noteB"}
    cases["two_identical_text_ids_stay_distinct"]=after

    initial=dialogue(TRIGGER,operations=OPS)
    outcomes={}
    for option in ("option1","option2"):
        s=snapshot()
        # Rama already holds his own authorized read copy; Sita cannot share.
        s["grants"]=[["Rama","read","noteB",None]]
        s["objects"]["noteB"]["holders"].append("Rama")
        a=[reply(initial,option)]
        selected=dialogue(TRIGGER,operations=OPS,answers=a)
        v=confirm(TRIGGER,s,operations=OPS,answers=a,dialogue_digest=selected["dialogue_digest"])["workflow"]
        proofs,owners,authority=approve_fixture(v["review"])
        local=execute(v["paragraph"],s,{},proofs,owners,authority)
        outcomes[option]=[e["status"] for e in local["events"]]
    assert outcomes=={"option1":["denied","completed"],"option2":["denied","blocked"]}
    cases["scheduled_order_and_verified_success_diverge"]=outcomes

    no_time=dialogue(SHARE+". Then have Rama read it after the share.",operations=OPS)
    assert no_time["remaining_meanings"]==0 and no_time["status"]=="clarify_source"
    cases["no_invented_read_time"]=no_time
    staged={"schema":"scl.paragraph/1","task":"example","scopes":[],"steps":[{"id":"x","object":"noteA"}]}
    aliases=group_paragraphs({"a":{"paragraph":staged,"native":"one spelling"},
                              "b":{"paragraph":deepcopy(staged),"native":"other spelling"}})
    assert len(aliases)==1 and aliases[0]["labels"]==["a","b"]
    cases["exact_paragraph_aliases_combine"]=aliases
    return dict(passed=len(cases),cases=cases)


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
