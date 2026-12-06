"""Cross-check the bounded resolver in real RC4 grammar and workflow reviews."""
import argparse
from copy import deepcopy
import json
from pathlib import Path

from core080.paragraph_rc4 import _runtime_guard, parse_paragraph, review
from grammar.compound_rc4 import analyze as compound
from grammar.rule_resolution_rc4 import menu_model, resolve, verify_report
from grammar.sandhi_rc4 import derive, resolution_model

EX=Path(__file__).resolve().parent/"rc4_examples"


def _fixture(text,snapshot):
    return parse_paragraph((EX/text).read_text()), json.loads((EX/snapshot).read_text())


def _scope_model(task, target):
    """A review comparison for the existing, literal-window example only."""
    scopes={s["id"]:dict(parent=s.get("parent"),targets=s["targets"],requires={}) for s in task["scopes"]}
    candidates={s["id"]:dict(scope=s["id"],requires={},value=s["set"]["window"]) for s in task["scopes"]}
    exceptions={f'{s["id"]}.{e["scope"]}':dict(by=s["id"],suppresses=e["scope"],
                 reason="explicit exception names the inherited window")
                for s in task["scopes"] for e in s.get("except",[]) if "window" in e["fields"]}
    return dict(target=target,stage=0,scopes=scopes,candidates=candidates,exceptions=exceptions,facts={})


def run():
    reports={}
    for label,left,right,expected,suppressed in (
        ("sandhi_real_overlap","dadhi","indraḥ","dadhīndraḥ","suppressed"),
        ("sandhi_no_false_suppression","rāma","atra","rāmātra","premise_not_met"),
    ):
        d=derive(left,right)
        model=resolution_model(left,right)[-1]
        r=d["rule_resolution"]
        assert verify_report(model,r) and d["output"]==expected
        assert r["decisions"]["6.1.77"]["decision"]==suppressed
        reports[label]=dict(output=d["output"],model=model,report=r)
    source="pītāmbaram"
    observed=compound(source)
    candidates=[r["referent"]["kind"] for r in observed["readings"]]
    model=menu_model(candidates)
    trace=resolve(model)
    assert observed["status"]=="ambiguous" and trace["status"]=="clarification_required"
    assert {x["value"] for x in trace["surviving"]}=={"wearer","garment"}
    reports["compound_unresolved"]=dict(source=source,model=model,report=trace)

    parsed,snapshot=_fixture("scope_and_time.scl","snapshot.json")
    current=review(parsed,snapshot,{"scope.deadline":["send"]})
    assert (current["state"],current["key"])==("clarifying","step.send.object")
    model=menu_model(current["candidates"])
    traced=resolve(model)
    assert traced["status"]=="clarification_required"
    assert [x["value"] for x in traced["surviving"]]==["noteA","noteB"]
    reports["workflow_reference_unresolved"]=dict(review=current,model=model,report=traced)
    for option in current["candidates"]:
        plan=review(parsed,snapshot,{"scope.deadline":["send"],current["key"]:option})
        assert plan["state"]=="ready" and {x["object"] for x in plan["steps"]}=={option}
        reports["explicit_"+option]={"workflow_review":"ready", "reviewed_object":option,
                                    "authority_inferred":False,"executed":False}
    try:
        review(parsed,snapshot,{"scope.deadline":["send"],current["key"]:"not_in_menu"})
    except ValueError:
        reports["out_of_menu"]={"rejected":True}
    else:
        raise AssertionError("workflow adopted an unlicensed answer")

    parsed,snapshot=_fixture("sanskrit_nested.scl","snapshot_sanskrit.json")
    plan=review(parsed,snapshot)
    for target in ("read_main","read_exception"):
        model=_scope_model(parsed,target)
        traced=resolve(model)
        actual=plan["field_witnesses"][target]["window"]
        assert traced["status"]=="selected" and traced["selected"]["value"]==actual["value"]
        exclusions={x["source"]["id"] for x in actual["candidates"] if x["suppressed_by"]}
        assert exclusions=={c for c,d in traced["decisions"].items() if d["decision"]=="suppressed"}
        reports["workflow_scope_"+target]=dict(model=model,report=traced,existing_field_witness=actual)
    reading=next(s for s in plan["steps"] if s["id"]=="carry_fruit")
    guard=reading["outcome_guard"]
    sid=guard["step"]
    # Runtime guard is evaluated over fictional traces only. Nothing executes.
    try:
        _runtime_guard(guard,{sid:[]},{sid:1})
    except ValueError:
        pass
    else:
        raise AssertionError("existing guard read a nonterminal result")
    base=dict(target="effect_review",stage=0,
        scopes={"local":{"parent":None,"targets":["effect_review"],"requires":{}}},
        facts={"producer_succeeded":dict(value=True,stage=1)},exceptions={},
        candidates={"success_branch":{"scope":"local","requires":{"producer_succeeded":True},"value":"guard_true"},
                    "failure_branch":{"scope":"local","requires":{"producer_succeeded":False},"value":"guard_false"}})
    for label,model,expected in (("preterminal",base,"needs_evidence"),
        ("terminal_success",{**deepcopy(base),"stage":1},"guard_true"),
        ("terminal_failure",{**deepcopy(base),"stage":1,"facts":{"producer_succeeded":{"value":False,"stage":1}}},"guard_false")):
        trace=resolve(model)
        if label=="preterminal":
            assert trace["status"]==expected and "selected" not in trace
        else:
            actual=_runtime_guard(guard,{sid:["completed" if label=="terminal_success" else "failed"]},{sid:1})
            assert trace["selected"]["value"]==expected and actual==(label=="terminal_success")
        reports["guard_"+label]=dict(model=model,report=trace,existing_guard=guard)
    return dict(passed=len(reports),cases=reports)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path)
    a=p.parse_args()
    r=run()
    if a.output:
        a.output.write_text(json.dumps(r,ensure_ascii=False,sort_keys=True,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"passed":r["passed"]},sort_keys=True))


if __name__=="__main__":
    main()
