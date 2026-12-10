"""Unrestricted text transport with bounded, non-authorizing semantic enrichment.
Partial derivations are local hypotheses, never whole-document guarantees.
"""
import re
from copy import deepcopy
from rc5 import e445_gateway as gateway
from rc5.e436_semantics import digest
from core080.grounded089 import sign, signature_ok

PROFILE='RC5-E4.46'
# Conservative sentence boundary proposals, not a general English parser.
BOUNDARY=re.compile(r'(?<=[.!?])\s+|\n[ \t]*\n+')
ACTION=re.compile(r'^(?:Have\s+[^.!?]+?\s+(?:read|share|transfer|send)\b|(?:Read|Share|Transfer|Send)\b)',re.I)
MAX_PROBES=64
MAX_SEGMENTS=32
MAX_LINKED_SENTENCES=8

def _packet(p):
    if type(p) is not dict or set(p)!={'language','source','context'} or p['language']!='english' or type(p['source']) is not str or type(p['context']) is not dict:
        raise ValueError('English text packet required')
    # Unicode scalar text; reject malformed surrogate codepoints at transport.
    p['source'].encode('utf-8')

def _probe(p):
    if not 0<len(p['source'])<=16384:return None
    r=gateway.prepare(deepcopy(p))
    review=r.get('review',{})
    if review.get('candidates'):
        return r
    # Broad source questions (e.g. any prose ending in 'soon') are NOT
    # evidence of a complete grammar derivation. Only expose a tentative
    # question for recognizable controlled actions. Never block ordinary prose.
    return None

def _question_probe(p):
    if not 0<len(p['source'])<=16384 or not ACTION.match(p['source']):return None
    r=gateway.prepare(deepcopy(p));review=r.get('review',{})
    return r if review.get('status')=='clarify_source' else None

def analyze(packet):
    """Accept arbitrary Unicode prose, including empty/long input. No side effects.
    Full route = admitted source construction, not proof of author intent.
    Hybrid local probes never imply document-level scope or completeness.
    """
    _packet(packet);p=deepcopy(packet);s=p['source'];full=_probe(p)
    base=dict(profile=PROFILE,source=s,context_digest=digest(p['context']),authorized=False,executed=False)
    if full is not None:
        preview=None
        if full['route']=='communication':
            q=gateway.g.resume(p,'preview',[],digest([]),None)
            preview={k:v for k,v in q.items() if k!='candidate'}
        return dict(base,mode='full_scl',whole_review=full,clarification_preview=preview,local_hypotheses=[],residual_spans=[],execution_eligible=full.get('ready') is True)
    local=[];residual=[];start=0;spans=[]
    for m in BOUNDARY.finditer(s):
        spans.append((start,m.start()));start=m.start() # retain separator
        if len(spans)>=MAX_SEGMENTS:break
    spans.append((start,len(s)))
    # Prefer a connected grammatical island over isolated sentences. This
    # lets the paragraph solver preserve links inside a partially covered
    # document. Never infer that scope stops at a proposed island boundary.
    i=0;probes=0
    allow_local=not p['context'].get('metadata') and not p['context'].get('deadlines')
    while i<len(spans):
        a,b=spans[i];text=s[a:b];trim=text.strip();q=None;end=i+1
        if allow_local and trim and i<MAX_SEGMENTS and probes<MAX_PROBES:
            local_packet=dict(p,source=trim)
            if len(spans)>1:
                q=_probe(local_packet);probes+=1
            if q is not None:
                for j in range(i+2,min(len(spans),i+MAX_LINKED_SENTENCES)+1):
                    if probes>=MAX_PROBES or j>MAX_SEGMENTS:break
                    e=spans[j-1][1];candidate=_probe(dict(p,source=s[a:e].strip()));probes+=1
                    if candidate is None:break
                    q=candidate;b=e;end=j
            elif probes<MAX_PROBES:
                q=_question_probe(local_packet);probes+=1
        if q is not None:
            local.append(dict(start=a,end=b,source=s[a:b],review=q,scope='isolated_hypothesis',execution_eligible=False))
        else:residual.append(dict(start=a,end=b,source=text))
        i=end
    # Entire original source ALWAYS remains available, including covered text.
    return dict(base,mode='hybrid_scl' if local else 'ordinary_prose',whole_review=None,local_hypotheses=local,residual_spans=residual,local_probe_count=probes,execution_eligible=False)

def interpret(packet, ordinary_backend, *, public_context=None):
    """Backend contract: backend(source, context, annotations) -> advisory result.
    Same exact source/context and empty annotations for pure ordinary fallback.
    Backend has no authority and cannot replace formal data.
    """
    r=analyze(packet)
    if r['mode']=='full_scl':return dict(report=r,advisory=None,backend_called=False)
    annotations=deepcopy(r['local_hypotheses'])
    # The ordinary model receives only the same declared public facts that
    # the baseline sees, not Sanskrit lexicons, native receipts or rules.
    if public_context is None:
        from rc5.prose_model import factual_context
        public_context=factual_context(packet['context'])
    try:
        a=ordinary_backend(packet['source'],deepcopy(public_context),annotations)
        return dict(report=r,advisory=deepcopy(a),backend_called=True,advisory_status='unverified')
    except Exception as exc:
        return dict(report=r,advisory=None,backend_called=True,advisory_status='unavailable',error=type(exc).__name__+': '+str(exc))

def ordinary(packet, backend, *, public_context=None):
    """No SCL processing: exact input and empty annotations, same callback contract."""
    _packet(packet)
    from rc5.prose_model import factual_context
    return backend(packet['source'],deepcopy(factual_context(packet['context']) if public_context is None else public_context),[])

def handoff(packet,session,head,sender_key):
    if not session or not head:raise ValueError('trusted session and head required')
    r=analyze(packet)
    body=dict(profile=PROFILE,session=session,head=head,source=r['source'],context_digest=r['context_digest'],report_digest=digest(r),authorized=False,executed=False)
    return dict(body=body,signature=sign(sender_key,body))

def receive(wire,context,session,head,sender_pub,expected_source_digest):
    b=wire['body']
    if set(wire)!={'body','signature'} or set(b)!={'profile','session','head','source','context_digest','report_digest','authorized','executed'} or b['profile']!=PROFILE or b['authorized'] is not False or b['executed'] is not False or not signature_ok(sender_pub,b,wire['signature']) or b['session']!=session or b['head']!=head or digest(b['source'])!=expected_source_digest or b['context_digest']!=digest(context):
        raise ValueError('handoff trust mismatch')
    p=dict(language='english',source=b['source'],context=context);r=analyze(p)
    if digest(r)!=b['report_digest']:raise ValueError('independent semantic replay mismatch')
    return r

def execute(packet,*args,**kwargs):
    """Only whole-source eligible routes may reach inherited permit checks."""
    if not analyze(packet)['execution_eligible']:raise ValueError('full reviewed execution route required')
    return gateway.execute(packet,*args,**kwargs)


def resume(packet,session,records,anchor,controller_pub):
    """Full communication route only; use authenticated controller history.
    Mixed prose must be clarified in full context, never by a local parse alone.
    """
    r=analyze(packet)
    if r['mode']!='full_scl' or r['whole_review']['route']!='communication':raise ValueError('whole communication route required')
    return gateway.g.resume(packet,session,records,anchor,controller_pub)

def confirm(packet,session,records,anchor,controller_pub,answer,controller_key):
    resume(packet,session,records,anchor,controller_pub)
    return gateway.g.confirm(packet,session,records,anchor,controller_pub,answer,controller_key)


def review_for_display(packet):
    """Return operator-facing wording separately from the protected review.

    Do not substitute the display text into a signed record: confirmation
    and semantic replay are deliberately bound to the original review.
    """
    from rc5.clarification_display import render_question

    protected_report = analyze(packet)
    preview = protected_report.get('clarification_preview')
    whole = protected_report.get('whole_review') or {}
    candidates = whole.get('review', {}).get('candidates', [])
    display_question = render_question(preview, candidates)
    return dict(protected_report=protected_report, display_question=display_question)
