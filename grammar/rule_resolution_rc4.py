"""Bounded, replayable precedence evidence for one review decision.

No global rule ranking. A declaration's position is never a tiebreaker.
This module checks a supplied model; it cannot establish that its premises
are true, read a future event, or authorize a workflow.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import re


_ID=re.compile(r"[A-Za-z0-9_.:-]{1,96}\Z")
_MAX=256


def canonical(value):
    try:
        return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False)
    except (TypeError,ValueError,RecursionError) as exc:
        raise ValueError("resolution needs finite JSON values") from exc


def _need(ok,reason):
    if not ok:
        raise ValueError(reason)


def _identifier(value):
    return isinstance(value,str) and _ID.fullmatch(value) is not None


def _mapping(value, reason):
    _need(type(value) is dict and len(value)<=_MAX and all(_identifier(k) for k in value),reason)
    return value


def _json_shape(value, depth=0):
    _need(depth<=40,"JSON evidence exceeds the nesting budget")
    if type(value) is dict:
        _need(all(type(k) is str for k in value),"JSON evidence needs string keys")
        for piece in value.values():
            _json_shape(piece,depth+1)
    elif type(value) is list:
        for piece in value:
            _json_shape(piece,depth+1)
    else:
        _need(value is None or type(value) in (str,int,float,bool),"invalid JSON evidence value")


def _hash(value):
    return sha256(canonical(value).encode("utf-8")).hexdigest()


def resolve(model):
    """Classify candidates and return a witness tied to the supplied model.

    Scope premises accumulate along an acyclic chain. Each required fact is
    inspected only if its declared stage is visible. Exception edges are
    explicit and local to the same scope or one of its ancestors.
    """
    _need(type(model) is dict and set(model)=={"target","stage","scopes","facts","candidates","exceptions"},
          "bad resolution request fields")
    _json_shape(model)
    _need(len(canonical(model).encode("utf-8"))<=262144,"resolution input exceeds the budget")
    target,stage=model["target"],model["stage"]
    _need(_identifier(target) and type(stage) is int and 0<=stage<=_MAX,"invalid target or evidence stage")
    scopes=_mapping(model["scopes"],"invalid scope registry")
    facts=_mapping(model["facts"],"invalid fact registry")
    candidates=_mapping(model["candidates"],"invalid candidate registry")
    edges=_mapping(model["exceptions"],"invalid named exception registry")
    _need(scopes,"a declared scope is required")
    for name,fact in facts.items():
        _need(type(fact) is dict and set(fact)=={"value","stage"} and type(fact["stage"]) is int
              and 0<=fact["stage"]<=_MAX,"invalid staged fact: "+name)

    paths={}
    def path(name, visiting):
        if name in paths:
            return paths[name]
        _need(name not in visiting,"scope inheritance cycle")
        _need(name in scopes,"unknown parent scope")
        s=scopes[name]
        _need(type(s) is dict and set(s)=={"parent","targets","requires"},"invalid scope record")
        targets=s["targets"]
        _need(type(targets) is list and 1<=len(targets)<=_MAX and all(_identifier(x) for x in targets)
              and len(set(targets))==len(targets),"invalid scope targets")
        _mapping(s["requires"],"invalid inherited premises")
        owner=s["parent"]
        if owner is None:
            chain=[name]
        else:
            _need(_identifier(owner),"invalid parent scope")
            chain=path(owner,visiting|{name})+[name]
            _need(set(targets)<=set(scopes[owner]["targets"]),"child scope cannot widen its parent")
        paths[name]=chain
        return chain
    for name in sorted(scopes):
        path(name,set())

    classification={}
    for name,candidate in sorted(candidates.items()):
        _need(type(candidate) is dict and set(candidate)=={"scope","requires","value"},"invalid reading candidate")
        sname=candidate["scope"]
        _need(_identifier(sname) and sname in paths,"unknown candidate scope")
        chain=paths[sname]
        direct=_mapping(candidate["requires"],"invalid candidate premises")
        evidence=[]
        code="eligible"
        if target not in scopes[sname]["targets"]:
            code="out_of_scope"
        else:
            conditions=[("scope:"+n,scopes[n]["requires"]) for n in chain]+[("candidate:"+name,direct)]
            for source,premises in conditions:
                for key,expected in sorted(premises.items()):
                    fact=facts.get(key)
                    if fact is None:
                        check=dict(fact=key,source=source,test="missing")
                    elif fact["stage"]>stage:
                        check=dict(fact=key,source=source,test="not_yet_visible",available_at=fact["stage"])
                    else:
                        match=canonical(fact["value"])==canonical(expected)
                        check=dict(fact=key,source=source,test="matched" if match else "contradicted",
                                   actual=deepcopy(fact["value"]),expected=deepcopy(expected))
                    evidence.append(check)
            checks={x["test"] for x in evidence}
            if "contradicted" in checks:
                code="premise_not_met"
            elif checks.intersection({"missing","not_yet_visible"}):
                code="evidence_pending"
        classification[name]=dict(scope=sname,lineage=chain,decision=code,premises=evidence)

    incoming=defaultdict(set)
    outgoing=defaultdict(set)
    edge_ids={}
    for eid,edge in sorted(edges.items()):
        _need(type(edge) is dict and set(edge)=={"by","suppresses","reason"} and
              isinstance(edge["reason"],str) and 1<=len(edge["reason"])<=512,"invalid exception")
        higher,lower=edge["by"],edge["suppresses"]
        _need(_identifier(higher) and _identifier(lower) and higher!=lower and
              higher in candidates and lower in candidates,"bad exception endpoint")
        _need(candidates[lower]["scope"] in paths[candidates[higher]["scope"]],
              "an exception cannot escape its own scope and ancestors")
        _need((higher,lower) not in edge_ids,"duplicate exception for the same pair")
        incoming[lower].add(higher)
        outgoing[higher].add(lower)
        edge_ids[higher,lower]=eid
    # Descending exception order (edges point from excepting to excepted).
    # An excepting candidate that was itself suppressed cannot suppress others.
    indegree={n:len(incoming[n]) for n in candidates}
    active=set()
    processed=set()
    while len(processed)<len(candidates):
        ready=sorted(n for n in candidates if n not in processed and indegree[n]==0)
        _need(ready,"exception relation has a cycle")
        for name in ready:
            row=classification[name]
            higher=sorted(incoming[name]&active)
            if row["decision"]=="eligible":
                if higher:
                    row["decision"]="suppressed"
                    row["suppressed_by"]=[dict(candidate=h,exception=edge_ids[h,name],
                                                reason=edges[edge_ids[h,name]]["reason"]) for h in higher]
                else:
                    row["decision"]="survives"
                    active.add(name)
            processed.add(name)
            for lower in outgoing[name]:
                indegree[lower]-=1

    groups={}
    for name in sorted(active):
        value=candidates[name]["value"]
        group=groups.setdefault(canonical(value),{"value":deepcopy(value),"sources":[]})
        group["sources"].append(name)
    surviving=list(groups.values())
    pending=sorted(n for n,row in classification.items() if row["decision"]=="evidence_pending")
    status=("needs_evidence" if pending else "no_reading" if not surviving else
            "selected" if len(surviving)==1 else "clarification_required")
    report=dict(schema="scl.rule-resolution.rc4/1",state="review_only",target=target,stage=stage,
                input_digest=_hash(model),status=status,decisions=classification,surviving=surviving,
                pending=pending,executable_candidates=[],authority_inferred=False)
    if status=="selected":
        report["selected"]=deepcopy(surviving[0])
    elif status=="clarification_required":
        report["question"]="Which of the remaining readings applies to "+target+"?"
    return {**report,"report_digest":_hash(report)}


def menu_model(values):
    """Model an already licensed workflow menu without granting or choosing."""
    _need(type(values) is list and 1<=len(values)<=_MAX,"invalid finite menu")
    return dict(target="intent",stage=0,scopes={"menu":{"parent":None,"targets":["intent"],"requires":{}}},
                facts={},exceptions={},candidates={f"option_{i:03}":dict(scope="menu",requires={},value=value)
                                                    for i,value in enumerate(values)})


def resolve_menu(values):
    return resolve(menu_model(values))


def verify_report(model, report):
    try:
        _json_shape(report)
        return type(report) is dict and canonical(report)==canonical(resolve(model))
    except (ValueError,TypeError,KeyError,RecursionError):
        return False


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model",type=Path)
    args=parser.parse_args()
    try:
        _need(args.model.stat().st_size<=262144,"resolution input exceeds the budget")
        result=resolve(json.loads(args.model.read_text(encoding="utf-8")))
    except (ValueError,OSError) as e:
        parser.exit(2,str(e)+"\n")
    print(json.dumps(result,ensure_ascii=False,sort_keys=True,indent=2))


if __name__=="__main__":
    main()
