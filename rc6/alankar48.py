"""Compose existing C4/C5 clause evidence within source-bound CERT47 scope.

This is an additive integration profile, not a new Sanskrit grammar engine.
Options are trusted caller premises scoped to exact leaf offsets. The older
profiles, identifiers and transport formats remain unchanged.
"""
from dataclasses import asdict
from copy import deepcopy
import json, re, unicodedata
from rc6 import alankar47 as embedded
from rc6 import alankar46 as scope
from rc6.clause_c3 import _snapshot_entities
from rc6.clause_c5 import analyze_sanskrit
from rc6.review import fingerprint, label_safe

SCHEMA='scl.rc6.composed-review/1'
PREFIX='SCL-E3 '
MAX_SOURCE=4096
MAX_DEPTH=8
MAX_CANDIDATES=128
MAX_WIRE=524288
PAIRS=(('yadi','tarhi','if_then'),('yadā','tadā','when_then'),
       ('yasmāt','tasmāt','stated_reason'),('yadyapi','tathāpi','concessive_contrast'))
OPTIONS={'vocabulary','compound_bindings','distribution','genitive_relation'}

class Block(ValueError):pass

def _span(s,a,b):return dict(start=a,end=b,text=s[a:b])

def analyze_composed(source,*,session,snapshot,entities=(),leaf_options=None):
    """Recognize existing explicit paired subordination, recursively lifting
    earlier C5/C4 review reports. Options use 'start:end' code-point offsets
    of exact leaf source (excluding parentheses and sentence terminator).
    A blocked child blocks the whole construction; never prefer a parsable
    segmentation, drop a child, resolve a group or choose an interpretation.
    """
    base=dict(schema=SCHEMA,source=source,candidates=[],leaves=[],questions=[],
              status='needs_clarification',wire=None,authorized=False,executed=False,
              execution_eligible=False)
    reports=base['leaves'];used=set()
    try:
        if not isinstance(source,str) or not label_safe(session) or not label_safe(snapshot):
            raise Block('invalid_source_or_context')
        if not 1<=len(source)<=MAX_SOURCE or source!=source.strip() or source[-1] not in '.।' or any(c in source[:-1] for c in '.।') or unicodedata.normalize('NFC',source)!=source:
            raise Block('one_NFC_IAST_sentence_required')
        es=_snapshot_entities(entities)
        opts=deepcopy({} if leaf_options is None else leaf_options)
        if not isinstance(opts,dict) or any(not isinstance(k,str) or not re.fullmatch(r'(0|[1-9][0-9]*):(0|[1-9][0-9]*)',k) or not isinstance(v,dict) or not v or set(v)-OPTIONS for k,v in opts.items()):
            raise Block('invalid_leaf_options')
        for v in opts.values():
            for key,value in v.items():
                if key=='vocabulary' and (not isinstance(value,(list,tuple)) or not value):raise Block('invalid_vocabulary_premise')
                if key=='compound_bindings' and (not isinstance(value,dict) or not value):raise Block('invalid_compound_premise')
                if key in ('distribution','genitive_relation') and not isinstance(value,str):raise Block('invalid_scope_premise')
        if len(json.dumps(opts,ensure_ascii=False,allow_nan=False))>65536:raise Block('leaf_options_limit')
        # C4 accepts ordered vocabulary; normalize nothing in the binding.
        binding=fingerprint([SCHEMA,source,session,snapshot,[asdict(e) for e in sorted(es,key=lambda e:e.key)],opts])
        base['binding']=binding
        def walk(a,b,depth):
            if depth>MAX_DEPTH:raise Block('depth_limit')
            t=source[a:b]
            if not t or t!=t.strip():raise Block('empty_or_padded_operand')
            top=scope._top(t)
            if t.startswith('(') and t.endswith(')') and top=={0}:
                return walk(a+1,b-1,depth+1)
            for begin,end,op in PAIRS:
                if not t.startswith(begin+' '):continue
                if any(t[i]=='"' for i in top):raise Block('quote_operand_requires_explicit_grouping')
                hits=[m for m in re.finditer(r',? '+end+r' ',t) if m.start() in top]
                if len(hits)!=1:raise Block('paired_subordinate_delimiter_required')
                h=hits[0]
                left=walk(a+len(begin)+1,a+h.start(),depth+1)
                right=walk(a+h.end(),b,depth+1)
                # Visit both branches before blocking to retain diagnostics.
                if not left or not right:return []
                if len(left)*len(right)>MAX_CANDIDATES:raise Block('candidate_limit_no_truncation')
                return [dict(op=op,args=[x,y],argument_order=['subordinate','matrix'],
                             markers=[begin,end],source_span=_span(source,a,b),
                             rule=embedded.RULE['subordinate'])
                        for x,y in embedded._product(left,right)]
            k=f'{a}:{b}'
            span=_span(source,a,b)
            # CERT47 handles existing embedded syntax. Do not apply a leaf
            # option to a whole embedded construction or silently ignore it.
            if any(c in t for c in '(),"') or set(t.split()) & (set(embedded.REL)|set(embedded.COR)|{'iti'}):
                if k in opts:raise Block('options_require_atomic_C5_leaf')
                try:
                    trees=embedded._sa_parse(t,es,session,snapshot)
                except (embedded.Block,scope.Block) as e:
                    reports.append(dict(span=span,profile='CERT47',status='needs_clarification',reason=str(e)))
                    return []
                reports.append(dict(span=span,profile='CERT47',status='analyzed',candidates=trees))
                return [dict(op='embedded_evidence',source_span=span,construction=x) for x in trees]
            if k in opts:used.add(k)
            r=analyze_sanskrit(t,es,session=session,snapshot=snapshot,**opts.get(k,{}))
            reports.append(dict(span=span,profile='C5/C4/C3',report=r))
            if r['status'] not in ('represented','needs_confirmation') or not r['candidates']:
                return []
            if len(r['candidates'])>MAX_CANDIDATES:raise Block('candidate_limit_no_truncation')
            if any(c['meaning'].get('speech_act')!='assert' for c in r['candidates']):
                reports[-1]['blocked']='logical_operand_requires_assertion'
                return []
            return [dict(op='clause_evidence',source_span=span,meaning=c['meaning']) for c in r['candidates']]
        trees=walk(0,len(source)-1,0)
        if set(opts)!=used:raise Block('unused_or_misaligned_leaf_options')
        if not trees:raise Block('blocked_subtree')
        if len(trees)>MAX_CANDIDATES:raise Block('candidate_limit_no_truncation')
        # Only composition is new; use inherited clause APIs for atomic sources.
        if all(x['op'] not in {p[2] for p in PAIRS} for x in trees):
            raise Block('use_existing_atomic_or_embedded_profile')
        cs={fingerprint(t):t for t in trees}
        unresolved=sorted({f for t in cs.values() for n in embedded._walk_values(t) for f in n.get('unresolved',[])})
        candidates=[dict(id=k,meaning=cs[k]) for k in sorted(cs)]
        ready=len(candidates)==1 and not unresolved
        base.update(candidates=candidates,unresolved=unresolved,
                    status='bounded_review_ready' if ready else 'needs_clarification')
        if not ready:base['questions']=[dict(kind='resolve_composition',options=[x['id'] for x in candidates],unresolved=unresolved,id=fingerprint([binding,candidates,unresolved]))]
        return base
    except (Block,embedded.Block,scope.Block,ValueError,TypeError,KeyError,RecursionError,OverflowError) as e:
        return dict(base,reason=str(e),questions=[dict(kind='clarify_or_restate',reason=str(e))])

def compile_composed(source,**ctx):
    r=analyze_composed(source,**ctx)
    if r['status']!='bounded_review_ready':return r
    wire=PREFIX+scope._canonical(dict(schema=SCHEMA,source=source,binding=r['binding'],
        candidate=r['candidates'][0],evidence_digest=fingerprint(r['leaves']),purpose='semantic_review_only'))
    if len(wire)>MAX_WIRE:return dict(r,status='needs_clarification',reason='wire_limit')
    return dict(r,status='compiled_bounded_review',wire=wire)

def verify_composed(wire,source,**ctx):
    if not isinstance(wire,str) or not wire.startswith(PREFIX) or len(wire)>MAX_WIRE:return None
    r=compile_composed(source,**ctx)
    return r if r['wire']==wire else None

def compile_document_v2(packet,documents=(),people=(),*,leaf_options=None,**ctx):
    """Opt-in document integration. Preserve existing routes exactly.
    New review-only wire considered only if no competing whole-source
    interpretation, workflow, uncompiled context or contextual inputs exist.
    """
    from rc6.alankar44 import compile_document
    from rc6.clause import Entity
    docs,persons=tuple(documents),tuple(people)
    ctx=dict(ctx)
    ctx['entities']=tuple(ctx.get('entities',()))
    original=compile_document(packet,docs,persons,**ctx)
    result=dict(original,composed_review=None)
    if leaf_options is not None and not isinstance(leaf_options,dict):
        return dict(result,wire=None,route=None,status='needs_clarification',questions=[dict(kind='invalid_leaf_options')])
    if not leaf_options and original['wire'] is not None:return result
    # Explicit scoped premises cannot be silently ignored by an old route.
    if leaf_options and original['wire'] is not None:
        return dict(result,wire=None,route=None,status='needs_clarification',
                    questions=[dict(kind='cross_profile',question='Resolve competing scoped and existing interpretations.')])
    if packet['context'] or any(v is not None and v!=() and v!={} and v!=[] for k,v in ctx.items() if k not in ('session','snapshot','entities','encoding')):
        return result
    if ctx.get('encoding','IAST')!='IAST':return result
    if original['legacy'] is not None and original['legacy']['legacy_report']['mode'] in ('full_scl','hybrid_scl'):return result
    if original['extended']['review']['candidates'] or original['workflow'].get('report',{}).get('status') not in (None,'unsupported'):return result
    if original['compatibility']['clause'].get('report',{}).get('candidates'):return result
    es=ctx['entities']+tuple(Entity(x.key,'document',x.aliases,x.provenance) for x in docs)+tuple(Entity(x.key,'person',x.aliases,x.provenance) for x in persons)
    common=dict(session=ctx['session'],snapshot=ctx['snapshot'],entities=es)
    # New integration must not choose between E1/E2/E3 candidate meanings.
    if original['construction_review'] and original['construction_review']['candidates']:return result
    if packet['language']=='sanskrit':
        prior=original['construction_review_v2']
        if prior and prior['candidates']:
            if leaf_options:return result
            new=embedded.compile_constructions_v2(packet['source'],language='sanskrit',**common)
        else:
            new=compile_composed(packet['source'],leaf_options=leaf_options,**common)
    elif packet['language']=='english' and not leaf_options:
        new=embedded.compile_constructions_v2(packet['source'],language='english',**common)
    else:return result
    result['composed_review']=new
    if new['wire'] is None:return result
    return dict(result,wire=new['wire'],route='composed_review',status='compiled_bounded_review',questions=[])

def verify_document_v2(wire,packet,documents=(),people=(),**ctx):
    if not isinstance(wire,str) or len(wire)>MAX_WIRE:return None
    try:
        r=compile_document_v2(packet,documents,people,**ctx)
        return r if r['wire']==wire and r['status']=='compiled_bounded_review' else None
    except (ValueError,TypeError,KeyError,RecursionError,OverflowError):return None
