"""Bind finite Sanskrit clause readings to independently supplied simulator IDs.

Kāraka analysis never grants authority and never supplies an unstated destination.
"""
from copy import deepcopy
from grammar.clause_tam_rc4 import analyze_clause
from grammar.workflow_vocab_rc4 import predicate_metadata

def req(value,message):
    if not value:
        raise ValueError(message)

def ident(s):
    return isinstance(s,str) and s.isidentifier()

def shape(x,fields):
    req(isinstance(x,dict) and set(x)==set(fields),"invalid clause context fields")

def validate_context(snapshot):
    ctx=snapshot.get("clause_context")
    if ctx is None:return
    required={"people","objects","places","predicates","positions","instrument_grants"}
    req(isinstance(ctx,dict) and required<=ctx.keys()<=required|{"morphology","predicate_effects"},"invalid clause context fields")
    if "morphology" in ctx:
        req(isinstance(ctx["morphology"],dict),"invalid clause morphology registry")
    custom=ctx.get("predicate_effects",{})
    req(isinstance(custom,dict) and len(custom)<=32,"invalid declared predicate effects")
    frames=ctx.get("morphology",{}).get("frames",{})
    vocab=predicate_metadata()
    for predicate, allowed in custom.items():
        req(ident(predicate) and predicate not in EFFECTS and predicate not in vocab and isinstance(frames,dict) and predicate in frames and
            isinstance(allowed,list) and 1<=len(allowed)<=3 and all(a in ("observe","share","transfer") for a in allowed)
            and len(set(allowed))==len(allowed),"invalid effect profile for declared predicate")
    for field,domain in (("people",set(snapshot["people"])),("objects",set(snapshot["objects"])),("places",None)):
        reg=ctx[field]
        req(isinstance(reg,dict) and len(reg)<=128,"invalid clause registry: "+field)
        for lemma,items in reg.items():
            req(ident(lemma) and isinstance(items,list) and 1<=len(items)<=16 and all(ident(x) for x in items)
                and len(set(items))==len(items),"invalid clause mapping")
            if domain is not None:req(set(items)<=domain,"clause registry contains unknown "+field)
    places={p for ps in ctx["places"].values() for p in ps}
    req(isinstance(ctx["predicates"],dict) and all(ident(k) and ident(v) for k,v in ctx["predicates"].items()),"invalid typed predicate mapping")
    req(isinstance(ctx["positions"],dict) and all(ident(k) and ident(v) and
        k in set(snapshot["people"])|set(snapshot["objects"]) and v in places
        for k,v in ctx["positions"].items()),"invalid frozen location data")
    grants=ctx["instrument_grants"]
    req(isinstance(grants,list) and len(grants)<=128,"malformed instrument grants")
    for g in grants:
        req(isinstance(g,list) and len(g)==3 and all(ident(x) for x in g) and g[0] in snapshot["people"] and
            g[1] in ctx["predicates"].values() and g[2] in snapshot["objects"],"malformed instrument grant")

# Explicit operation contracts. A lexical or parsed action without an appropriate
# simulator primitive remains review-only instead of being mapped to an unrelated effect.
EFFECTS={"paṭhati":{"observe"},"preṣayati":{"share","transfer"},"dadāti":{"share","transfer"},"ānayati":{"transfer"},"harati":{"transfer"}}

def bind(source, snapshot, choice, key, *, mode="explicit_present_template"):
    ctx=snapshot.get("clause_context")
    req(ctx is not None,"Sanskrit execution requires a trusted clause context")
    report=analyze_clause(source,ctx.get("morphology"),workflow_roles=True)
    analyses=report["analyses"]
    req(all(r["finite_verb"]["puruṣa"]!="madhyama" for r in analyses),
        "review only: a second-person form does not bind a trusted actor; no plan was created")
    req(mode in ("explicit_present_template","directive"),"invalid clause binding mode")
    def permitted_reading(candidate):
        f=candidate["finite_verb"]
        if mode=="directive":
            return f["force"]=="directive" and f["mood"]=="imperative"
        return f["force"]=="statement" and f["mood"]=="indicative" and f["tense"]=="present"
    req(all(r["finite_verb"].get("execution_class") in (None,"typed_dispatch","typed_read") for r in analyses),
        "review only: this workflow vocabulary term cannot create an action, approval or grant")
    req(all(permitted_reading(r) for r in analyses),
        "review only: tense or mood cannot enter this action form; no plan was created")
    options=[{"reading":i+1,"force":v["finite_verb"]["force"],"roles":{r:{k:b[k] for k in ("lemma","surface","vibhakti","vacana")} for r,b in v["bindings"].items()}}
            for i,v in enumerate(analyses)]
    option=choice.select(key+".reading","clause reading",options,"Which Sanskrit clause reading is intended?")
    selected=analyses[option["reading"]-1]
    roles=selected["bindings"]
    pred=selected["finite_verb"]["predicate"]
    req("karma" in roles,"this grammatical clause has no supported typed action object; review only")
    allowed=sorted(EFFECTS[pred]) if pred in EFFECTS else ctx.get("predicate_effects",{}).get(pred)
    req(bool(allowed) and pred in ctx["predicates"],"no compatible typed operation for this grammatical predicate; review only")
    bindings={}
    fields={"kartā":("actor","people"),"karma":("object","objects"),"sampradāna":("recipient","people"),
            "karaṇa":("instrument","objects"),"apādāna":("source","places"),"adhikaraṇa":("location","places")}
    req(set(roles)<=fields.keys(),"unsupported clause role")
    for role,label in fields.items():
        if role not in roles:continue
        field,registry=label
        noun=roles[role]
        req(noun["vacana"] in ("sg","ekavacana","singular"),"typed clause bridge requires explicit singular referents")
        matches=ctx[registry].get(noun["lemma"],[])
        req(matches,"missing trusted referent for "+role+" "+noun["lemma"])
        bindings[field]=choice.select(key+"."+field,field,sorted(matches),"Which registered "+field+" does "+noun["surface"]+" refer to?")
    # Passive instrumental agents require an independent person mapping.
    # Omitted roles have no morphological witness: pin an owner choice even
    # when there is only one registered candidate. Never infer from a grant.
    supplied={}
    missing=selected.get("unexpressed_workflow_roles",[])
    if "actor" not in bindings:
        req("kartā" in missing,"missing supported grammatical actor; review only")
        bindings["actor"]=choice.confirm(key+".actor","actor",sorted(snapshot["people"]),
                                         "Who performs the action? The clause does not name an actor.")
        supplied["actor"]=bindings["actor"]
    if "sampradāna" in missing and bindings.get("recipient") is None:
        bindings["recipient"]=choice.confirm(
            key+".recipient","recipient",sorted(p for p in snapshot["people"] if p!=bindings["actor"]),
            "Who receives the object? The clause does not name a recipient.")
        supplied["recipient"]=bindings["recipient"]
    extras={k:bindings.pop(k) for k in ("instrument","source","location") if k in bindings}
    bindings["verb"]=ctx["predicates"][pred]
    if not missing:
        selected={k:v for k,v in selected.items() if k!="unexpressed_workflow_roles"}
    return bindings,{"source":report["input"],"predicate":pred,"analysis":deepcopy(selected),
                     "mode":mode,"morphology_digest":report["config_digest"],"vocabulary_digest":report["vocabulary_digest"],"resolved_context":extras,"effect_profile":allowed,
                     **({"clarified_roles":supplied} if supplied else {})}

def effect_matches(linguistic,effect):
    return effect in linguistic["effect_profile"]

def effect_context_allowed(s,snapshot,objects):
    ling=s.get("linguistic")
    if not ling:return True
    x=ling["resolved_context"]
    ctx=snapshot["clause_context"]; actor=s["actor"]
    if "instrument" in x:
        tool=x["instrument"]
        if actor not in objects[tool]["holders"] or [actor,s["verb"],tool] not in ctx["instrument_grants"]:
            return False
    if "source" in x and ctx["positions"].get(s["object"])!=x["source"]:
        return False
    if "location" in x and ctx["positions"].get(actor)!=x["location"]:
        return False
    return True
