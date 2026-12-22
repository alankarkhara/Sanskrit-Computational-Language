"""Ground G3 structural candidates in an explicitly scoped identity catalog.
Identity grounding, not factual truth, workflow execution, or authorization.
"""
import unicodedata
from itertools import product
from math import prod
from rc6.g3_clause import Grammar,SORTS
from rc6.review import fingerprint,label_safe

SCHEMA="scl.rc6.g4.grounded/1"
MAX_ENTITIES=256
MAX_CANDIDATES=4096
KIND_SORT={"person":"human","document":"document","food":"food","liquid":"liquid",
           "location":"location","instrument":"instrument"}
def _n(s):return unicodedata.normalize("NFC",s)
def catalog_index(catalog):
    if not isinstance(catalog,list) or not 1<=len(catalog)<=MAX_ENTITIES:raise ValueError("catalog size")
    ix={}
    for e in catalog:
        if not isinstance(e,dict) or set(e)!={"id","kind","aliases","provenance","members"}:raise ValueError("catalog fields")
        if not label_safe(e["id"]) or not label_safe(e["provenance"]) or e["kind"] not in KIND_SORT or not isinstance(e["aliases"],list) or not 1<=len(e["aliases"])<=64 or not all(label_safe(a) for a in e["aliases"]) or not isinstance(e["members"],list) or len(e["members"])>64 or not all(label_safe(x) for x in e["members"]):raise ValueError("catalog entry")
        if e["id"] in ix or len(set(e["members"]))!=len(e["members"]):raise ValueError("duplicate identity/member")
        if len(e["members"])==1:raise ValueError("singleton membership is not a group")
        ix[e["id"]]=e
    for e in ix.values():
        if any(m not in ix or ix[m]["members"] or ix[m]["kind"]!=e["kind"] for m in e["members"]):raise ValueError("group requires explicit same-kind individual members")
    return ix

def analyze(source,catalog,*,session,snapshot,encoding="IAST",participants=None,antecedents=None,vocabulary=None,grammar=None):
    base=dict(schema=SCHEMA,source=source,status="unsupported",candidates=[],authorized=False,executed=False,truth_verified=False)
    if not label_safe(session) or not label_safe(snapshot):return dict(base,reason="invalid_session_or_snapshot")
    try:ix=catalog_index(catalog)
    except (TypeError,ValueError,KeyError):return dict(base,reason="invalid_catalog")
    g=grammar or Grammar()
    r=g.analyze(source,encoding=encoding,participants=participants,antecedents=antecedents) if vocabulary is None else g.analyze_connected(source,vocabulary,encoding=encoding,participants=participants,antecedents=antecedents)
    base["structural_report"]=r
    if not r["candidates"]:return dict(base,status=r["status"],reason="structural_input_blocked")
    # Preserve every structural candidate, including ones for which catalog
    # evidence is missing. Catalog failure must not manufacture uniqueness.
    analyses={a["id"]:a for t in r["lattice"] for a in t["nominals"]}
    results={};blocked=[]
    def options(b,role=None,predicate=None):
        aid=b.get("analysis_id");a=analyses.get(aid,{})
        ref=b.get("reference")
        # Explicit pronoun/implicit references only, no arbitrary alias match.
        if b.get("implicit") or a.get("category")=="pronoun":
            matches=[ix[ref]] if isinstance(ref,str) and ref in ix else []
        else:matches=[e for e in ix.values() if _n(b["lemma"]) in map(_n,e["aliases"])]
        lexical=a.get("sort","human" if b.get("implicit") else "unknown")
        allowed=(SORTS["karman"] if predicate=="exist" and role=="karta" else SORTS.get(role,set(KIND_SORT.values()))) - {"unknown"}
        if lexical!="unknown":allowed=allowed&{lexical}
        n=b.get("number")
        def number(e):return "Eka" if not e["members"] else "Dvi" if len(e["members"])==2 else "Bahu"
        return [e for e in matches if KIND_SORT[e["kind"]] in allowed and (n is None or n==number(e))]
    for c in r["candidates"]:
        m=c["meaning"]; roles=m["roles"]; opts=[]; names=[]; missing=[]
        for role,b in roles.items():
            names.append(("role",role));choices=options(b,role,m["predicate"])
            if not choices:missing.append("role:"+role)
            opts.append(choices or [None])
        # A genitive modifier is a nominal entity, not a guessed ownership
        # relation. Adjectives are properties and need no separate identity.
        for i,mod in enumerate(m["modifiers"]):
            if mod["relation"]=="adjectival_property":continue
            names.append(("modifier",i));choices=options(mod["modifier"])
            if not choices:missing.append("modifier:"+str(i))
            opts.append(choices or [None])
        if len(results)+prod(map(len,opts))>MAX_CANDIDATES:return dict(base,status="limit_exceeded",reason="no_truncation")
        for combo in product(*opts):
            entity_roles={};entity_mods={};pending=set(m["unresolved"])
            for (kind,key),e in zip(names,combo):
                if e is None:continue
                b=roles[key] if kind=="role" else m["modifiers"][key]["modifier"]
                if kind=="role":entity_roles[key]=e
                else:entity_mods[str(key)]=e
                # Only remove group membership blockers if that exact slot
                # has catalog-supported membership. No other semantics erased.
                if e["members"]:
                    pending.discard("reference_group_membership:"+str(b.get("token")))
                    if b.get("implicit"):pending.discard("implicit_participant_group_membership")
            pending.update(missing)
            data=dict(structural_id=c["id"],structural_meaning=m,entity_roles=entity_roles,entity_modifiers=entity_mods,unresolved=sorted(pending))
            k=fingerprint(data);results[k]=dict(id=k,meaning=data)
            if pending:blocked.append(k)
    rows=[results[k] for k in sorted(results)]
    status="needs_evidence" if blocked else "needs_confirmation" if len(rows)>1 else "grounded_single"
    out=dict(base,status=status,candidates=rows,blocked_candidate_ids=sorted(blocked),
             catalog_digest=fingerprint(sorted(ix.values(),key=lambda e:e["id"])),
             scope="grounded_relative_to_supplied_catalog_not_verified_world_truth")
    if len(rows)>1:out["question"]=dict(id=fingerprint([SCHEMA,session,snapshot,source,out["catalog_digest"],r["profile"],[x["id"] for x in rows]]),options=[x["id"] for x in rows])
    return out
