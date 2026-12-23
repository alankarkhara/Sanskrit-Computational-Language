"""Additive RC5/CERT43 document coordinator with exact legacy replay.

Legacy semantics remain in their own schema. SCL-L1 is a review-only transport
for complete RC5 candidate data, not a conversion to C1 or execution permit.
SCL-D1 remains the independent CERT43 language. No unsupported semantic
crosswalk or automatic promotion of fallback is asserted.
"""
import json
from copy import deepcopy
from rc5 import runtime as legacy
from rc5.e436_semantics import digest
from rc6 import alankar43 as extended
from rc6.analyzer31 import analyze as workflow_review
from rc6.clause import _no_duplicates, Entity
from rc6.review import Document, label_safe, fingerprint
from rc6.workflow import Person
from rc6.alankar46 import analyze_constructions
from rc6.alankar47 import analyze_constructions_v2

SCHEMA='scl.rc6.alankar44/1'
PREFIX='SCL-L1 '
MAX_WIRE=524288
RULE={'compat':'AL-INT-001','legacy':'AL-INT-002','isolate':'AL-INT-003',
      'dialogue':'AL-INT-004','context':'AL-INT-005','replay':'AL-CMP-005'}

def _validate(packet,session,snapshot):
    if type(packet) is not dict or set(packet)!={'language','source','context'} or type(packet['source']) is not str or type(packet['context']) is not dict or not label_safe(session) or not label_safe(snapshot):
        raise ValueError('invalid packet or session/snapshot')
    packet['source'].encode('utf8')

def _canonical(value):
    return json.dumps(value,ensure_ascii=True,sort_keys=True,separators=(',',':'),allow_nan=False)

def compile_legacy_document(packet, *, session, snapshot, history=None,
                            anchor=None, controller_pub=None):
    """Exact RC5 whole-source candidate, including native/semantic details.

    When history is supplied, use RC5's independently anchored signature
    verification, not an untrusted candidate selection or arbitrary text.
    Semantic review readiness never grants execution.
    """
    _validate(packet,session,snapshot)
    if packet['language']!='english':raise ValueError('legacy English packet required')
    r=legacy.analyze_prose(deepcopy(packet))
    base=dict(source=packet['source'],status='needs_clarification',wire=None,
              legacy_report=r,questions=[],authorized=False,executed=False,
              execution_eligible=False)
    if r['mode']!='full_scl':return dict(base,status='not_whole_legacy_review')
    w=r['whole_review'];review=w['review'];cs=review.get('candidates',[])
    route=w['route'];selection=None;history_binding=None
    if history is not None:
        if route!='communication' or anchor is None or controller_pub is None:
            return dict(base,status='invalid_legacy_dialogue')
        # The caller holds the current trusted anchor and verification key.
        # resume_prose validates the signed history through RC5.
        try:q=legacy.resume_prose(deepcopy(packet),session,deepcopy(history),anchor,controller_pub)
        except (ValueError,TypeError,KeyError,IndexError,RecursionError):
            return dict(base,status='invalid_legacy_dialogue')
        if q.get('status')!='unique_candidate':
            return dict(base,questions=[q],dialogue=q)
        selection=q.get('candidate')
        if selection not in cs:return dict(base,status='legacy_selection_not_in_original_set')
        history_binding=digest(history)
    elif route=='communication':
        q=r.get('clarification_preview') or {}
        if review.get('status')!='single' or review.get('issue') or q.get('status')!='unique_candidate' or len(cs)!=1:
            return dict(base,questions=[q] if q else [])
        selection=cs[0]
    else:
        # Math and transactional operations keep the exact native input and
        # original review; require the pre-existing controlled readiness gate.
        if review.get('status')!='single' or len(cs)!=1 or w.get('ready') is not True:
            return base
        selection=cs[0]
    p=dict(schema='scl.rc6.legacy-document/1',purpose='semantic_review_only',
           source=packet['source'],language='english',session=session,snapshot=snapshot,
           context_digest=digest(packet['context']),report_digest=digest(r),
           route=route,candidate=selection,history_digest=history_binding,
           rules=[RULE['legacy'],RULE['dialogue'],RULE['replay']])
    # For operations/math preserve exact compiled execution *input* as review
    # data; it remains inert and can never be consumed here as a permit.
    if route!='communication':
        p['native_input']=w.get('execution_input',w.get('native'))
    else:p['native_input']=None
    wire=PREFIX+_canonical(p)
    if len(wire)>MAX_WIRE:return dict(base,status='wire_limit')
    return dict(base,status='compiled_legacy_review',wire=wire)

def verify_legacy_document(wire, packet, *, session,snapshot,history=None,
                           anchor=None,controller_pub=None):
    """Independent packet and trusted session/history required at receiver."""
    try:
        if type(wire) is not str or len(wire)>MAX_WIRE or not wire.startswith(PREFIX):return None
        p=json.loads(wire[len(PREFIX):],object_pairs_hook=_no_duplicates,
                     parse_constant=lambda x:(_ for _ in ()).throw(ValueError(x)))
        if type(p) is not dict or PREFIX+_canonical(p)!=wire:return None
        r=compile_legacy_document(packet,session=session,snapshot=snapshot,
                                  history=history,anchor=anchor,controller_pub=controller_pub)
        return p if r['wire']==wire else None
    except (ValueError,TypeError,KeyError,IndexError,RecursionError,OverflowError):return None

def analyze_document(packet, documents=(), people=(), *, session,snapshot,
                     entities=(), grammar=None,catalog=None,encoding='IAST',
                     participants=None,antecedents=None,vocabulary=None,
                     relation_premises=None,reference_premises=None,
                     receipts=(),trusted_lookup=None,history=None,anchor=None,
                     controller_pub=None):
    """Inspect all four layers, keep both profiles and their original evidence.

    No implicit translation between differing catalogs. Nonempty legacy
    context, a legacy hybrid, or a competing bounded workflow prevents D1
    promotion until a verified common semantic crosswalk exists.
    """
    _validate(packet,session,snapshot)
    docs,persons=tuple(documents),tuple(people)
    if not all(isinstance(d,Document) for d in docs) or not all(isinstance(p,Person) for p in persons):
        raise ValueError('invalid inventory')
    es=tuple(entities)+tuple(Entity(x.key,'document',x.aliases,x.provenance) for x in docs)+tuple(Entity(x.key,'person',x.aliases,x.provenance) for x in persons)
    c=dict(language=packet['language'],session=session,snapshot=snapshot,entities=es,
           grammar=grammar,catalog=catalog,encoding=encoding,participants=participants,
           antecedents=antecedents,vocabulary=vocabulary,relation_premises=relation_premises,
           reference_premises=reference_premises)
    old=workflow_review(deepcopy(packet),docs,persons,session=session,snapshot=snapshot,
            grammar=grammar,catalog=catalog,encoding=encoding,participants=participants,
            antecedents=antecedents,vocabulary=vocabulary)
    new=extended.compile_prose(packet['source'],receipts=receipts,trusted_lookup=trusted_lookup,**c)
    b=dict(schema=SCHEMA,source=packet['source'],context=deepcopy(packet['context']),
           clause=[x['leaves'] for x in new['review']['sentences']],
           sentence=new['review']['sentences'],paragraph=new['review'],
           workflow=old['workflow'],compatibility=old,
           legacy=None,extended=new,wire=None,route=None,
           questions=[],rules=list(RULE.values()),authorized=False,executed=False,
           execution_eligible=False,status='needs_clarification')
    # Supplemental bounded construction review is not an equivalence crosswalk.
    b['construction_review']=None if packet['context'] else analyze_constructions(
        packet['source'],language=packet['language'],session=session,snapshot=snapshot,entities=es)
    b['construction_review_v2']=None if packet['context'] else analyze_constructions_v2(
        packet['source'],language=packet['language'],session=session,snapshot=snapshot,entities=es)
    if packet['language']=='english':
        try:lr=compile_legacy_document(packet,session=session,snapshot=snapshot,
                          history=history,anchor=anchor,controller_pub=controller_pub)
        except (ValueError,TypeError,KeyError,IndexError,RecursionError):
            return dict(b,questions=[{'kind':'legacy_context','question':'Supply a valid legacy context.'}])
        b['legacy']=lr
        mode=lr['legacy_report']['mode']
        if mode=='full_scl':
            # Do not choose one parser's conflicting meaning. Keep legacy
            # wire available through its explicit API, withhold unified output.
            if new['wire'] is not None or new['review']['candidates']:
                return dict(b,questions=[{'kind':'cross_profile','question':'Which grammar profile is intended? Their meanings are not yet proven equivalent.'}])
            if lr['wire'] is not None:
                return dict(b,wire=lr['wire'],route='legacy',status='compiled_bounded_review')
            return dict(b,questions=lr['questions'] or [{'kind':'legacy_review','question':'Resolve the inherited whole-source review first.'}])
        if mode=='hybrid_scl':
            return dict(b,questions=[{'kind':'hybrid_scope','question':'Clarify the whole document; local legacy hypotheses cannot establish complete scope.'}])
    if packet['context']:
        return dict(b,questions=[{'kind':'uncompiled_context','question':'How does the supplied context constrain this document?'}])
    if old['workflow'].get('report',{}).get('status') not in (None,'unsupported'):
        return dict(b,questions=[{'kind':'workflow_scope','question':'Resolve the independent workflow analysis before document conversion.'}])
    if new['wire'] is not None:return dict(b,wire=new['wire'],route='extended',status='compiled_bounded_review')
    return dict(b,questions=new['review']['questions'] or old['questions'])

def compile_document(packet,documents=(),people=(),**context):
    return analyze_document(packet,documents,people,**context)

def verify_document(wire,packet,documents=(),people=(),**context):
    """Replay the unified routing decision, not just inner wire syntax."""
    try:
        if type(wire) is not str or len(wire)>MAX_WIRE:return None
        r=compile_document(packet,documents,people,**context)
        return r if r['wire']==wire and r['status']=='compiled_bounded_review' else None
    except (ValueError,TypeError,KeyError,IndexError,RecursionError,OverflowError):return None
