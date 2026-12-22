"""C4 connected-clause review; grammar ambiguity never ranked by parse success."""
from dataclasses import asdict
from grammar.compound_rc4 import analyze as compound
from grammar.nonfinite_stems_rc4 import attach_affix,writing_forms,taking_forms
from rc6.morphology_c3 import nominal_analyses
from rc6.clause_c3 import analyze_sanskrit as c3,_analyze_sanskrit,_snapshot_entities
from rc6.clause import Entity
from rc6.review import fingerprint,label_safe,norm
from rc6.sandhi_c4 import analyze as segmentation
from morphology.engine import nfc
PROFILE="scl.rc6.c4.clause/1"
MAX_CANDIDATES=4096
# Prepared bases, not root-to-stem derivation. Inherited listed forms.
NONFINITE={}
for row,pred in [(attach_affix(a,"paṭhi"),"read") for a in ("ktvā","tumun")]+[(x,"write") for a in ("ktvā","tumun") for x in writing_forms(a)]+[(x,"take") for x in taking_forms()]:
    NONFINITE[row["surface"]]=dict(row,predicate=pred)
    if pred=="read":NONFINITE[row["surface"]].update(dhātu="paṭh",lexical_source="https://www.abhidharma.ru/A/Raznoe/Yaz/Ind/0001.pdf",basis="prepared base; reference attests ktvā, tumun formed locally")
REF_TYPES={"person":"person","wearer":"person","village":"location"}
def _out(source,status,**kw):
    return dict(schema=PROFILE,source=source,status=status,candidates=[],question=None,authorized=False,executed=False,**kw)
def compound_report(word):
    r=compound(word)
    return dict(r,readings=[dict(x,id=fingerprint(x)) for x in r["readings"]])
def _finish(source,es,session,snapshot,readings,grammar,**extra):
    unique={fingerprint(m):m for m in readings}
    if not unique:return _out(source,"needs_evidence",grammar=grammar,**extra)
    if len(unique)>MAX_CANDIDATES:return _out(source,"limit_exceeded",reason="no_truncation",grammar=grammar,**extra)
    cs=[dict(id=k,meaning=unique[k]) for k in sorted(unique)]
    status="represented" if len(cs)==1 else "needs_confirmation"
    o=_out(source,status,grammar=grammar,**extra);o["candidates"]=cs
    if len(cs)>1:o["question"]=dict(id=fingerprint([PROFILE,session,snapshot,source,[asdict(e) for e in sorted(es,key=lambda e:e.key)],grammar,extra,cs]),options=[x["id"] for x in cs])
    return o
def _nonfinite(source,words,es,session,snapshot,participants,seg):
    # Exact surface order: overt actor, singular object, nonfinite, main remainder.
    # No negation, passive, directive or implicit-control inference.
    hits=[i for i,w in enumerate(words) if w in NONFINITE]
    if hits!=[2] or "na" in words or len(words) not in (5,6):
        return _out(source,"unsupported",reason="outside_nonfinite_controlled_order",segmentation=seg)
    actor,obj,nf=words[:3];row=NONFINITE[nf]
    main=c3(" ".join([actor]+words[3:]),es,session=session,snapshot=snapshot,participants=participants)
    tam=main.get("tam",{})
    grammar=dict(main=main,nonfinite=row)
    if not (tam.get("voice")=="active" and tam.get("mood")=="indicative" and tam.get("puruṣa")=="prathama"):
        return _out(source,"unsupported",reason="nonfinite_requires_explicit_third_person_positive_indicative",grammar=grammar,segmentation=seg)
    if main["status"] not in ("represented","needs_confirmation"):
        return _out(source,main["status"],reason="main_clause_unresolved",grammar=grammar,segmentation=seg)
    if any(c["meaning"]["predicate_kind"]!="action" or "karta" not in c["meaning"]["roles"] or c["meaning"]["polarity"]!="positive" for c in main["candidates"]):
        return _out(source,"unsupported",reason="main_must_be_positive_action",grammar=grammar,segmentation=seg)
    objects=[x for x in nominal_analyses(obj) if (x["vibhakti"],x["vacana"])==("dvitīyā","ekavacana")]
    if len(objects)!=1:return _out(source,"grammar_ambiguous" if objects else "unsupported",reason="nonfinite_object_case",grammar=dict(grammar,objects=objects),segmentation=seg)
    lemma=objects[0]["lemma"]
    targets=[e for e in es if e.kind=="document" and norm(lemma) in map(norm,e.aliases)]
    grammar["object_morphology"]=objects[0]
    if not targets:return _out(source,"needs_evidence",reason="nonfinite_document_not_grounded",grammar=grammar,segmentation=seg)
    purpose=row["affix"]=="tumun"
    ids=["3.3.10"] if purpose else ["3.4.21"]+ (["7.1.37"] if row["affix"]=="lyap" else [])
    grammar["rule_ids"]=ids
    if len(targets)*len(main["candidates"])>MAX_CANDIDATES:
        return _out(source,"limit_exceeded",reason="no_truncation",grammar=grammar,segmentation=seg)
    meanings=[]
    for c in main["candidates"]:
        m=c["meaning"]
        for e in targets:
            # The actual role shape includes id and type; retain provenance in grammar/catalog.
            sub=dict(predicate=row["predicate"],roles={"karta":m["roles"]["karta"],"karman":{"id":e.key,"type":"document","provenance":e.provenance}},
                     affix=row["affix"],root=row.get("dhātu","paṭh"),prefix=row.get("prefix"),polarity="positive")
            relation=dict(kind="purpose" if purpose else "prior_to",same_actor=True,
                          nonfinite=sub,nonfinite_completion="not_asserted" if purpose else "relative_prior_in_text",
                          absolute_time=None,causation_inferred=False)
            meanings.append(dict(m,event_relation=relation))
    return _finish(source,es,session,snapshot,meanings,grammar,segmentation=seg)
def analyze(source,entities,*,session,snapshot,vocabulary=None,participants=None,compound_bindings=None):
    if not isinstance(source,str) or not 1<=len(source)<=512 or not label_safe(session) or not label_safe(snapshot):
        return _out(source,"unsupported",reason="invalid_input")
    try:es=_snapshot_entities(entities)
    except (ValueError,TypeError):return _out(source,"needs_evidence",reason="invalid_catalog")
    bindings={} if compound_bindings is None else compound_bindings
    if not isinstance(bindings,dict) or not all(isinstance(k,str) and label_safe(v) for k,v in bindings.items()):
        return _out(source,"needs_evidence",reason="invalid_compound_bindings")
    seg=None
    if vocabulary is not None:
        seg=segmentation(source,vocabulary)
        if seg["status"]!="single":
            return _out(source,"grammar_ambiguous" if seg["status"]=="ambiguous" else seg["status"],reason="segmentation_not_unique",segmentation=seg)
        words=seg["readings"][0]["parts"]
    else:words=nfc(source).split()
    compounds={}
    for w in words:
        try:r=compound_report(w)
        except ValueError:return _out(source,"unsupported",reason="invalid_token",segmentation=seg)
        if r["readings"]:compounds[w]=r["readings"]
    if any(w in NONFINITE for w in words):
        if bindings or compounds:return _out(source,"unsupported",reason="mixed_compound_nonfinite_outside_profile",grammar=compounds,segmentation=seg)
        return _nonfinite(source,words,es,session,snapshot,participants,seg)
    if not compounds:
        if bindings:return _out(source,"needs_evidence",reason="unused_compound_binding",segmentation=seg)
        inner=c3(" ".join(words),es,session=session,snapshot=snapshot,participants=participants)
        if inner["status"] not in ("represented","needs_confirmation"):
            return _out(source,inner["status"],reason="c3_clause_unresolved",grammar=inner,segmentation=seg)
        return _finish(source,es,session,snapshot,[c["meaning"] for c in inner["candidates"]],inner,segmentation=seg)
    if len(compounds)!=1 or "asti" in words:return _out(source,"unsupported",reason="one_compound_action_frame_only",grammar=compounds,segmentation=seg)
    word,readings=next(iter(compounds.items()))
    if words.count(word)!=1 or len(readings)!=1 or nominal_analyses(word):
        return _out(source,"grammar_ambiguous",reason="preserve_compound_readings",grammar=compounds,segmentation=seg)
    r=readings[0];kind=REF_TYPES.get(r["referent"]["kind"])
    if kind is None or r["referent"]["scope"]=="group":
        return _out(source,"unsupported",reason="compound_referent_type_or_group_not_admitted",grammar=compounds,segmentation=seg)
    if set(bindings)!={r["id"]}:
        return _out(source,"needs_evidence",reason="explicit_compound_reading_identity_required",grammar=compounds,segmentation=seg)
    matches=[e for e in es if e.key==bindings[r["id"]] and e.kind==kind]
    marker="__C4_COMPOUND_"+r["id"]+"__"
    if len(matches)!=1 or any(norm(marker) in map(norm,e.aliases) for e in es):
        return _out(source,"needs_evidence",reason="compound_identity_type_or_alias_conflict",grammar=compounds,segmentation=seg)
    catalog=tuple(Entity(e.key,e.kind,e.aliases+(marker,) if e==matches[0] else e.aliases,e.provenance) for e in es)
    def lookup(w):
        if w!=word:return nominal_analyses(w)
        return [dict(surface=w,lemma=marker,vibhakti=x["case"],vacana=x["number"],liṅga=x["gender"],compound=r) for x in r["morphology"]]
    inner=_analyze_sanskrit(" ".join(words),catalog,session=session,snapshot=snapshot,participants=participants,nominal_lookup=lookup)
    grammar=dict(compound=compounds,clause=inner,binding=bindings)
    if inner["status"] not in ("represented","needs_confirmation"):
        return _out(source,inner["status"],reason="compound_clause_unresolved",grammar=grammar,segmentation=seg)
    # Marker must occupy exactly one role, and its host ID must agree.
    roles=[k for k,v in inner["frame"]["roles"].items() if v==marker]
    if len(roles)!=1:return _out(source,"unsupported",reason="compound_role_not_unique",grammar=grammar,segmentation=seg)
    role=roles[0]
    meanings=[dict(c["meaning"],compound_relation=dict(role=role,entity_id=matches[0].key,construction=r["family"],
        relation=r["relation"],scope=r["referent"]["scope"],member_lemmas=r["member_lemmas"],reading_id=r["id"])) for c in inner["candidates"]]
    return _finish(source,es,session,snapshot,meanings,grammar,segmentation=seg)
def resolve(source,entities,*,session,snapshot,receipt,trusted_receipt_lookup,**kwargs):
    o=analyze(source,entities,session=session,snapshot=snapshot,**kwargs)
    if o["status"]!="needs_confirmation" or receipt is None:return o
    picked=trusted_receipt_lookup(receipt,session,snapshot,o["question"]["id"])
    for c in o["candidates"]:
        if isinstance(picked,str) and picked==c["id"]:return dict(o,status="confirmed",candidates=[c],question=None)
    return dict(o,reason="no_current_verified_confirmation")
