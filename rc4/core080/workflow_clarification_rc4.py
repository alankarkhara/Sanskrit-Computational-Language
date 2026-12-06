"""One-question review dialogue over the existing bounded English translator.

The dialogue neither executes a task nor compares authorization based on a
snapshot. Equivalence requires exact canonical structured paragraphs. For a
scheduling explanation only, it can compare literal timestamps and cutoffs.
"""
from __future__ import annotations

import argparse
from copy import deepcopy
import json
from pathlib import Path

from grammar.rule_resolution_rc4 import resolve_menu
from .english_prose_rc4 import translate, review_english
from .grounded089 import canonical
from .paragraph_rc4 import absolute, digest


def _need(ok,reason):
    if not ok:
        raise ValueError(reason)


def group_paragraphs(candidates):
    """Retain all labels for exactly equal tasks, never for equal current effects."""
    groups={}
    for label,entry in sorted(candidates.items()):
        task=entry["paragraph"]
        key=canonical(task)
        group=groups.setdefault(key,dict(labels=[],paragraph=deepcopy(task)))
        group["labels"].append(label)
    return list(groups.values())


def _fields(task):
    fields={}
    for scope in task["scopes"]:
        if "deadline" in scope["set"] or "guard" in scope["set"]:
            kind="deadline_scope" if "deadline" in scope["set"] else "condition_scope"
            fields[kind+"."+scope["id"]]=scope["targets"]
    for step in task["steps"]:
        sid=step["id"]
        fields["success_trigger."+sid]=step.get("needs",[])
        fields["operation."+sid]=dict(operation=step["verb"],effect=step.get("expected_effect"))
        fields["object."+sid]=step["object"]
        fields["actor."+sid]=step.get("actor")
        fields["recipient."+sid]=step.get("recipient")
        fields["time."+sid]=step.get("at")
    return fields


def _literal_conflicts(task):
    """Sound test for the exclusive bound only when literal times suffice."""
    # Do not predeclare an impossible deadline when native overrides or a
    # hierarchy would require the actual workflow scope resolver.
    if any({"except","parent","carry"} & s.keys() for s in task["scopes"]) or any(
            {"except","override","schedule"} & s.keys() for s in task["steps"]):
        return []
    ats={step["id"]:step.get("at") for step in task["steps"]}
    deadlines=[(s["id"],step,s["set"]["deadline"])
               for s in task["scopes"] if "deadline" in s["set"] and isinstance(s["targets"],list)
               for step in s["targets"]]
    deadlines += [(step["id"],step["id"],step["deadline"]) for step in task["steps"] if "deadline" in step]
    issues=[]
    for owner,step,cutoff in deadlines:
        at=ats.get(step)
        if not (isinstance(cutoff,str) and isinstance(at,str)):
            continue
        try:
            violates=absolute(at)>=absolute(cutoff)
        except ValueError:
            continue
        if violates:
            issues.append(dict(step=step,at=at,cutoff=cutoff,source=owner))
    return issues


def _step(name):
    return "step "+name[4:] if name.startswith("step") and name[4:].isdigit() else name


def _description(kind, value, step):
    if kind=="deadline_scope":
        return "Apply the deadline to "+", ".join(map(_step,value))+"."
    if kind=="condition_scope":
        return "Require the condition for "+", ".join(map(_step,value))+"."
    if kind=="success_trigger":
        if value:
            return "Run "+_step(step)+" only if "+", ".join(map(_step,value))+" succeeds."
        return "Require scheduled order only; failure of the earlier step does not itself block this step."
    if kind=="object":
        if isinstance(value,str):
            return f"Use object ID {value}."
        if isinstance(value,dict) and "same_as" in value:
            return "Use the same object as "+_step(value["same_as"])+"."
        if isinstance(value,dict) and value.get("quantifier")=="one":
            return "Choose one registered object of type "+value["type"]+" during plan review."
    if kind=="operation" and isinstance(value,dict):
        return "Use "+value["operation"]+" ("+str(value["effect"])+")."
    return "Use "+(value if isinstance(value,str) else canonical(value).decode("utf-8"))+"."


def _questions(groups,translation_digest):
    projections=[_fields(g["paragraph"]) for g in groups]
    all_keys=set().union(*(p.keys() for p in projections))
    order={"deadline_scope":0,"condition_scope":1,"success_trigger":2,"operation":3,"object":4,
           "actor":5,"recipient":6,"time":7}
    variable=[]
    for name in sorted(all_keys,key=lambda x:(order.get(x.split(".",1)[0],99),x)):
        values=[p.get(name) for p in projections]
        menu=resolve_menu(values)
        if menu["status"]=="clarification_required":
            variable.append((name,values,menu))
    if variable:
        name,values,menu=variable[0]
    else:
        # Unknown future extensions do not silently merge different tasks.
        name="paragraph.other"
        values=[g["labels"][0] for g in groups]
        menu=resolve_menu(values)
    kind,step=name.split(".",1)
    options=[]
    for n,reading in enumerate(menu["surviving"],1):
        value=reading["value"]
        subset=[g for g,v in zip(groups,values,strict=True) if canonical(v)==canonical(value)]
        issues=[_literal_conflicts(g["paragraph"]) for g in subset]
        # Report an unavoidable conflict for this option only when every
        # branch remaining under it has the same literal cutoff conflict.
        shared={canonical(e):e for e in issues[0]} if issues else {}
        for claims in issues[1:]:
            shared={k:e for k,e in shared.items() if k in {canonical(x) for x in claims}}
        options.append(dict(id=f"option{n}",value=value,description=_description(kind,value,step),
                            conflicts=list(shared.values()),remaining_meanings=len(subset)))
    prompts={"deadline_scope":"Which steps should the deadline apply to?",
             "condition_scope":"Which steps should require this condition?",
             "success_trigger":"Should "+_step(step)+" wait for success, or only follow the scheduled step?",
             "operation":"Which action did you mean for "+_step(step)+"?",
             "object":"Which object did you mean for "+_step(step)+"?",
             "actor":"Who should carry out "+_step(step)+"?",
             "recipient":"Who should receive the result of "+_step(step)+"?",
             "time":"When should "+_step(step)+" occur?",
             "paragraph":"Which remaining structured reading did you mean?"}
    q=dict(kind=kind,field=name,question=prompts[kind],options=options)
    q["id"]=digest(dict(translation_digest=translation_digest,
                        remaining=[g["labels"] for g in groups],menu=q))
    return q,values


def dialogue(source, *, addressee=None, operations=None, answers=None):
    """Replay explicit answers to ordered, content-bound question IDs."""
    _need(answers is None or (type(answers) is list and len(answers)<=32),"invalid ordered clarification answers")
    answers=[] if answers is None else deepcopy(answers)
    translation=translate(source,addressee=addressee,operations=operations)
    base=dict(schema="scl.workflow-clarification.rc4/1",state="review_only",source=source,
              context=translation["context"],translation_digest=translation["translation_digest"],
              executable_candidates=[],authority_inferred=False)
    groups=group_paragraphs(translation["candidates"])
    history=[]
    for index in range(len(answers)+1):
        base["history"]=history.copy()
        base["remaining_meanings"]=len(groups)
        if not groups:
            _need(not answers,"revise the source before answering a workflow question")
            result=dict(status=translation["state"],question=translation.get("message"))
        else:
            impossible=[_literal_conflicts(g["paragraph"]) for g in groups]
            if all(impossible):
                result=dict(status="revise_time_conflict",
                            question="The chosen timing conflicts with an explicit deadline. Which time or scope should change?",
                            conflicts=list({canonical(x):x for row in impossible for x in row}.values()))
            elif len(groups)==1:
                group=groups[0]
                result=dict(status="confirm_interpretation",question="Is this the intended workflow?",
                            reading=group["labels"][0],equivalent_readings=group["labels"],
                            paragraph=group["paragraph"])
            else:
                q,values=_questions(groups,translation["translation_digest"])
                if index==len(answers):
                    result=dict(status="clarification_required",question=q)
                else:
                    reply=answers[index]
                    _need(type(reply) is dict and set(reply)=={"question_id","option_id"} and reply["question_id"]==q["id"],
                          "stale, out-of-order, or malformed clarification answer")
                    option=next((o for o in q["options"] if o["id"]==reply["option_id"]),None)
                    _need(option is not None,"answer not in the current clarification menu")
                    groups=[g for g,v in zip(groups,values,strict=True) if canonical(v)==canonical(option["value"])]
                    history.append(dict(question_id=q["id"],option_id=option["id"],field=q["field"],value=option["value"]))
                    continue
        _need(index==len(answers),"extra answers after dialogue resolution")
        payload={**base,**result}
        return {**payload,"dialogue_digest":digest(payload)}
    raise AssertionError("bounded answer loop did not terminate")


def verify_dialogue(report, *, answers=None):
    try:
        return type(report) is dict and canonical(report)==canonical(dialogue(report["source"],
            addressee=report["context"]["addressee"],operations=report["context"]["operations"],answers=answers))
    except (ValueError,KeyError,TypeError):
        return False


def confirm(source, snapshot, *, dialogue_digest, addressee=None, operations=None, answers=None, planner_answers=None):
    """Confirm a unique interpretation, then enter review. Never authorize it."""
    r=dialogue(source,addressee=addressee,operations=operations,answers=answers)
    _need(r["status"]=="confirm_interpretation" and r["dialogue_digest"]==dialogue_digest,
          "confirm the current unique dialogue fingerprint first")
    return dict(dialogue=r, workflow=review_english(source,snapshot,addressee=addressee,
                operations=operations,selected=r["reading"],translation_digest=r["translation_digest"],
                answers=planner_answers))


def main():
    from paragraph_rc4_cli import read
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source",type=Path)
    p.add_argument("--answers")
    p.add_argument("--addressee")
    p.add_argument("--operations")
    p.add_argument("--confirm-digest")
    p.add_argument("--snapshot")
    p.add_argument("--planner-answers")
    a=p.parse_args()
    try:
        _need(bool(a.confirm_digest)==bool(a.snapshot) and (a.confirm_digest or not a.planner_answers),
              "confirmation requires both digest and snapshot; planner answers are only for review")
        with a.source.open(encoding="utf-8",newline="") as f:
            source=f.read(4097)
        kwargs=dict(answers=read(a.answers) if a.answers else None,addressee=a.addressee,
                    operations=read(a.operations) if a.operations else None)
        result=(confirm(source,read(a.snapshot),dialogue_digest=a.confirm_digest,
                        planner_answers=read(a.planner_answers) if a.planner_answers else None,**kwargs)
                if a.confirm_digest else dialogue(source,**kwargs))
    except (ValueError,KeyError,OSError,UnicodeError) as e:
        p.exit(2,json.dumps(dict(state="invalid",reason=str(e)),ensure_ascii=False)+"\n")
    print(json.dumps(result,ensure_ascii=False,indent=2,sort_keys=True))


if __name__=="__main__":
    main()
