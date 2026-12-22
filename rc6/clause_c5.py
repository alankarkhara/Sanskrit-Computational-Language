"""C5 bounded recursive clause composition and explicit group/reference scope.
Reports are semantic reviews, never execution plans or verified world facts.
"""
import re
from dataclasses import asdict
from itertools import product
from rc6.review import fingerprint,label_safe,norm
from rc6.clause import analyze_frame,analyze_english as c1e,PREDICATES,LEXICON
from rc6.clause_c3 import analyze_english as c3e,_snapshot_entities,_tam
from rc6.clause_c4 import analyze as c4
from rc6.morphology_c3 import nominal_analyses,verb_analyses
from rc6.panini_definitions import vacana
from rc6.panini_c5 import license_special
from grammar.participial_relations_rc4 import analyze_context_participle,is_context_participle
from morphology.engine import nfc
PROFILE="scl.rc6.c5.clause/1"
MAX_NODES=32;MAX_DEPTH=6;MAX_CANDIDATES=4096
def _out(source,status,**kw):
    return dict(schema=PROFILE,source=source,status=status,candidates=[],question=None,authorized=False,executed=False,**kw)
def _finish(source,es,session,snapshot,meanings,evidence):
    uniq={fingerprint(m):m for m in meanings}
    if len(uniq)>MAX_CANDIDATES:return _out(source,"limit_exceeded",evidence=evidence)
    cs=[dict(id=k,meaning=uniq[k]) for k in sorted(uniq)]
    if not cs:return _out(source,"needs_evidence",evidence=evidence)
    o=_out(source,"represented" if len(cs)==1 else "needs_confirmation",evidence=evidence);o["candidates"]=cs
    if len(cs)>1:o["question"]=dict(id=fingerprint([PROFILE,session,snapshot,source,[asdict(e) for e in sorted(es,key=lambda e:e.key)],evidence,cs]),options=[c["id"] for c in cs])
    return o
def _entity(e):return dict(id=e.key,type=e.kind,provenance=e.provenance)
def _matches(alias,kind,es):return [_entity(e) for e in es if e.kind==kind and norm(alias) in map(norm,e.aliases)]
def _nom(word,case):return [n for n in nominal_analyses(word) if n["vibhakti"]==case and n["vacana"]=="ekavacana"]
def _group_read(source,words,es,session,snapshot,distribution):
    # Controlled citation-order ca profile, not general Sanskrit word order.
    if len(words)==5 and words[2]=="ca":aw=words[:2];ow=words[3:4]
    elif len(words)==5 and words[3]=="ca":aw=words[:1];ow=words[1:3]
    elif len(words)==7 and words[2]==words[5]=="ca":aw=words[:2];ow=words[3:5]
    else:return _out(source,"unsupported",reason="outside_ca_profile")
    verbs=verb_analyses(words[-1]);num=vacana(len(aw),ordinary_counting=True)
    valid=[v for v in verbs if (v["predicate"],v["voice"],v["mood"],v["puruṣa"],v["vacana"])==("paṭhati","active","indicative","prathama",num["vacana"])]
    if len(valid)!=1 or len(verbs)!=1:return _out(source,"unsupported",reason="verb_or_number_not_unique",grammar=verbs)
    ns=[_nom(w,"prathamā") for w in aw]+[_nom(w,"dvitīyā") for w in ow]
    if any(len(x)!=1 for x in ns):return _out(source,"grammar_ambiguous" if all(ns) else "unsupported",reason="group_case",grammar=ns)
    aliases=[x[0]["lemma"] for x in ns]
    from rc6.panini_case import license_cases
    licenses=[license_cases(dict(role="karta",expressed=True,motion_goal=None,route=None,nominal_only=True)),license_cases(dict(role="karman",expressed=False,motion_goal=False,route=None,nominal_only=False))]
    evidence=dict(nominal=ns,verb=valid[0],number=num,licenses=licenses,group_scope="not_inferred_from_ca")
    opts=[_matches(x,"person" if i<len(aw) else "document",es) for i,x in enumerate(aliases)]
    evidence["entity_options"]=opts
    if not all(opts):return _out(source,"needs_evidence",evidence=evidence,reason="group_member_not_grounded")
    if distribution is None:
        return _out(source,"needs_clarification",evidence=evidence,reason="group_distribution_not_fixed_by_morphology")
    if distribution not in ("collective","all_combinations","paired") or (distribution=="paired" and len(aw)!=len(ow)):
        return _out(source,"unsupported",evidence=evidence,reason="invalid_explicit_distribution")
    from math import prod
    if prod(map(len,opts))>MAX_CANDIDATES:return _out(source,"limit_exceeded",evidence=evidence)
    meanings=[]
    for assignment in product(*opts):
        a=list(assignment[:len(aw)]);b=list(assignment[len(aw):])
        if len({x["id"] for x in a})!=len(a) or len({x["id"] for x in b})!=len(b):continue
        # Preserve named members; paired explicitly uses source order.
        pairs=None if distribution=="collective" else list(zip(a,b)) if distribution=="paired" else list(product(a,b))
        meanings.append(dict(speech_act="assert",predicate="read",predicate_kind="action",polarity="positive",
                             grammatical_tam=_tam(valid[0]),group_roles={"karta":a,"karman":b},distribution=distribution,
                             explicit_pairs=[{"karta":x,"karman":y} for x,y in pairs] if pairs is not None else None))
    return _finish(source,es,session,snapshot,meanings,dict(evidence,distribution=distribution))
def _genitive(source,words,es,session,snapshot,genitive_relation):
    # Explicit citation order [actor possessor object verb], not inferred attachment.
    if len(words)!=4:return None
    gen=_nom(words[1],"ṣaṣṭhī")
    if not gen:return None
    # Other nominal case readings must not be discarded from unrestricted Sanskrit.
    grammar=dict(genitive=gen,other_nominal_readings=nominal_analyses(words[1]))
    if genitive_relation is None:return _out(source,"needs_clarification",reason="genitive_attachment_and_relation_require_evidence",evidence=grammar)
    if genitive_relation not in ("owner_of_object","associated_with_object") or len(gen)!=1:
        return _out(source,"unsupported",reason="outside_genitive_relation_profile",evidence=grammar)
    main=c4(" ".join([words[0],words[2],words[3]]),es,session=session,snapshot=snapshot)
    grammar["main"]=main
    if main["status"] not in ("represented","needs_confirmation"):return _out(source,main["status"],reason="main_unresolved",evidence=grammar)
    if any(c["meaning"].get("predicate")!="read" or c["meaning"].get("grammatical_tam",{}).get("voice")!="active" for c in main["candidates"]):
        return _out(source,"unsupported",reason="genitive_read_frame_only",evidence=grammar)
    people=_matches(gen[0]["lemma"],"person",es)
    grammar["case_license"]=license_special("2.3.50",dict(unexpressed=True,residual_nominal_relation=True,verbal_karaka=False))
    if not people:return _out(source,"needs_evidence",evidence=grammar)
    if len(people)*len(main["candidates"])>MAX_CANDIDATES:return _out(source,"limit_exceeded",evidence=grammar)
    ms=[dict(c["meaning"],nominal_relation=dict(kind=genitive_relation,related_person=p,head=c["meaning"]["roles"]["karman"],world_truth="not_verified")) for c in main["candidates"] for p in people]
    return _finish(source,es,session,snapshot,ms,dict(grammar,explicit_relation=genitive_relation))
def _participle(source,words,es,session,snapshot):
    # Inherited source-linked case/affix profiles; do not infer a shared
    # background actor from a passive locative absolute.
    spans=[dict(start=m.start(),end=m.end(),text=m.group()) for m in re.finditer(r"\S+",source)]
    try:r=analyze_context_participle(spans,words)
    except (ValueError,TypeError,KeyError):return _out(source,"unsupported",reason="outside_inherited_participial_profile")
    reading=r["readings"][0];relation=reading["relation"];bindings=reading["bindings"]
    if r["construction"]=="locative_absolute":
        r["case_license"]=license_special("2.3.37",dict(unexpressed=True,event_marks_main_event=True,background_participant=True))
        # The C3/C4 catalog does not model animals or verified group identities.
        return _out(source,"needs_evidence",reason="background_participant_and_group_identity_not_in_catalog",evidence=r)
    if "śayānāḥ" in words:return _out(source,"needs_evidence",reason="plural_actor_group_identity_required",evidence=r)
    if reading["questions"]:return _out(source,"needs_clarification",reason="inherited_participial_questions",evidence=r)
    a=bindings.get("main_actor")
    opts=_matches(a["lemma"],"person",es) if a else []
    if not opts:return _out(source,"needs_evidence",reason="participle_actor_not_grounded",evidence=r)
    # Source-linked object may not be a person/document in current lexicon.
    if "participle_object" in bindings:return _out(source,"needs_evidence",reason="participle_object_type_not_admitted",evidence=r)
    if len(opts)>MAX_CANDIDATES:return _out(source,"limit_exceeded",evidence=r)
    ms=[dict(speech_act="assert",predicate=relation["main_action"],roles={"karta":x},predicate_kind="action",
             participial_relation=dict(relation,related_roles={"karta":x}),grammatical_tam={"tense":"present","voice":"active","mood":"indicative"}) for x in opts]
    return _finish(source,es,session,snapshot,ms,r)
def analyze_sanskrit(source,entities,*,session,snapshot,distribution=None,genitive_relation=None,**c4_options):
    if not isinstance(source,str) or not 1<=len(source)<=512 or not label_safe(session) or not label_safe(snapshot):
        return _out(source,"unsupported",reason="invalid_input")
    try:es=_snapshot_entities(entities)
    except (ValueError,TypeError):return _out(source,"needs_evidence",reason="invalid_catalog")
    words=nfc(source).split()
    if not set(c4_options)<={"vocabulary","participants","compound_bindings"}:return _out(source,"unsupported",reason="unknown_options")
    # C5 natural extensions are separated citation profiles. Preserve C4
    # connected input; no mixed segmentation/group/participial inference.
    if not c4_options:
        if "ca" in words:
            if genitive_relation is not None:return _out(source,"unsupported",reason="mixed_extensions")
            return _group_read(source,words,es,session,snapshot,distribution)
        if distribution is not None:return _out(source,"unsupported",reason="unused_distribution")
        if any(is_context_participle(w) for w in words):
            if genitive_relation is not None:return _out(source,"unsupported",reason="mixed_extensions")
            return _participle(source,words,es,session,snapshot)
        g=_genitive(source,words,es,session,snapshot,genitive_relation)
        if g is not None:return g
    if distribution is not None or genitive_relation is not None:return _out(source,"unsupported",reason="unused_explicit_scope")
    return c4(source,es,session=session,snapshot=snapshot,**c4_options)
def _english_leaf(s,es,session,snapshot):
    a=c1e(s,es,session=session,snapshot=snapshot)
    return c3e(s,es,session=session,snapshot=snapshot) if a["status"]=="unsupported" else a
BINARY={"and","or","implies","before","because"}
def analyze_tree(tree,entities,*,session,snapshot):
    if not label_safe(session) or not label_safe(snapshot):return _out(tree,"unsupported",reason="invalid_context")
    try:es=_snapshot_entities(entities)
    except (ValueError,TypeError):return _out(tree,"needs_evidence",reason="invalid_catalog")
    import json
    try:
        if len(json.dumps(tree,ensure_ascii=False,allow_nan=False))>65536:return _out(None,"limit_exceeded",reason="input_size")
    except (TypeError,ValueError,RecursionError):return _out(None,"unsupported",reason="tree_not_json")
    count=0
    def walk(t,depth):
        nonlocal count
        count+=1
        if count>MAX_NODES or depth>MAX_DEPTH:return dict(status="limit_exceeded",report=None,all_assert=False,meanings=[])
        def fail(reason,status="unsupported",report=None):return dict(status=status,report={"reason":reason,"children":report},all_assert=False,meanings=[])
        if not isinstance(t,dict) or not isinstance(t.get("op"),str):return fail("invalid_node")
        op=t["op"]
        if op=="leaf":
            if not {"op","language","source"}<=set(t) or set(t)-{"op","language","source","options"}:return fail("leaf_fields")
            lang=t["language"];opts=t.get("options",{})
            if not isinstance(opts,dict):return fail("leaf_options")
            if lang=="en" and not opts:r=_english_leaf(t["source"],es,session,snapshot)
            elif lang=="frame" and not opts:r=analyze_frame(t["source"],es,session=session,snapshot=snapshot)
            elif lang=="sa":r=analyze_sanskrit(t["source"],es,session=session,snapshot=snapshot,**opts)
            else:return fail("unknown_language_or_options")
            ms=[dict(op="leaf",clause=c["meaning"]) for c in r["candidates"]] if r["status"] in ("represented","needs_confirmation") else []
            return dict(status=r["status"],report=r,all_assert=bool(ms) and all(x["clause"].get("speech_act")=="assert" for x in ms),meanings=ms)
        if op in BINARY and set(t)=={"op","args"} and isinstance(t["args"],list) and len(t["args"])==2:args=t["args"]
        elif op=="not" and set(t)=={"op","arg"}:args=[t["arg"]]
        elif op=="modal" and set(t)=={"op","modal","arg"} and t["modal"] in ("must","may","can"):args=[t["arg"]]
        else:return fail("unknown_operator_or_arity")
        children=[walk(x,depth+1) for x in args]
        reports=[c["report"] for c in children]
        if any(not c["meanings"] for c in children):
            # No parent candidate may omit a blocked subtree. Preserve reports.
            blocked=[c["status"] for c in children if not c["meanings"]]
            status=next((s for s in ("limit_exceeded","unsupported","grammar_ambiguous","needs_clarification","needs_evidence") if s in blocked),"needs_evidence")
            return fail("blocked_subtree",status,reports)
        if not all(c["all_assert"] for c in children):return fail("logical_relations_require_assertions",report=reports)
        from math import prod
        if prod(len(c["meanings"]) for c in children)>MAX_CANDIDATES:return fail("candidate_limit_no_truncation","limit_exceeded",reports)
        ms=[dict(op=op,args=list(xs),**({"modal":t["modal"]} if op=="modal" else {})) for xs in product(*(c["meanings"] for c in children))]
        return dict(status="represented" if len(ms)==1 else "needs_confirmation",report={"op":op,"children":reports},all_assert=True,meanings=ms)
    try:r=walk(tree,1)
    except (ValueError,TypeError,KeyError,RecursionError):return _out(None,"unsupported",reason="malformed_tree")
    if not r["meanings"]:return _out(tree,r["status"],evidence=r["report"])
    return _finish(tree,es,session,snapshot,r["meanings"],r["report"])
def parse_english(source):
    """Exact two-clause constructions; nested or ambiguous surface syntax
    requires the explicitly scoped tree, not guessed punctuation."""
    if not isinstance(source,str) or len(source)>1024 or not source.isascii() or not source.endswith("."):return None
    body=source[:-1];m=re.fullmatch(r"If (.+), then (.+)",body)
    if m:op="implies";a,b=m.groups()
    else:
        hits=list(re.finditer(r" (and|or|before|because) ",body))
        if len(hits)!=1:return None
        hit=hits[0];op=hit.group(1);a,b=body[:hit.start()],body[hit.end():]
    if not a or not b or any(re.search(r"\b(?:if|then|and|or|before|because)\b|[,.;]",x,re.I) for x in (a,b)):return None
    # before(A,B) means A before B; because(A,B) means A stated as because B.
    return dict(op=op,args=[dict(op="leaf",language="en",source=x+".") for x in (a,b)])
def analyze_english(source,entities,*,session,snapshot):
    tree=parse_english(source)
    if tree is None:return _out(source,"unsupported",reason="outside_two_clause_adapter")
    o=analyze_tree(tree,entities,session=session,snapshot=snapshot)
    return dict(o,source=source,tree=tree)
def resolve_tree(tree,entities,*,session,snapshot,receipt,trusted_receipt_lookup):
    o=analyze_tree(tree,entities,session=session,snapshot=snapshot)
    if o["status"]!="needs_confirmation" or receipt is None:return o
    picked=trusted_receipt_lookup(receipt,session,snapshot,o["question"]["id"])
    for c in o["candidates"]:
        if isinstance(picked,str) and picked==c["id"]:return dict(o,status="confirmed",candidates=[c],question=None)
    return dict(o,reason="no_current_verified_confirmation")
