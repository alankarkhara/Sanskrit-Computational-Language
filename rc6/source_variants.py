"""Bounded source-aware native candidate review; raw derivations remain immutable.

This implements source-bound branching and clarification, not independent
classical certification or authority. Exact input scopes are intentionally small.
"""
from copy import deepcopy
from rc6.native_backend import NativeBackend, REV
from rc6.review import fingerprint

RULE = 'AL-71-SOURCE-VARIANT'
SCHEMA = 'scl.rc6.source-variant-review/1'
SOURCES = {
    'sam': ['6.4.62','6.4.92','6.4.93','DP.01.0934','DP.01.0938'],
    'shyai': ['6.1.24','6.1.25','8.2.47'],
    'vid': ['8.2.58','7.2.10','7.2.15','7.2.35'],
    'sha': ['8.4.40','8.4.63'],
}
SAM = {
    f'(tiN (:DAtu (Samo~ BvAdi) (sanAdi Ric)) ({la} karmaRi Prathama {num}))'
    for la,num in [('Lrt','Eka'),('Lrn','Eka'),('Lun','Dvi'),('AshirLin','Eka'),('Lut','Eka')]
}
SHYAI = {
    f'(kft (:DAtu (SyE\\N BvAdi){prefix}) {aff})': bool(prefix)
    for prefix in ('',' (upasarga prati)') for aff in ('kta','ktavatu')
}
VID = r'(kft (:DAtu (vi\dx~^ tudAdi)) kta)'
ATTESTED = {
    ('agnicit','Sete'): {'agnicicCete','agnicitSete'},
    ('somasut','Sete'): {'somasucCete','somasutSete'},
}

def _scope(q):
    """Match the complete request, never an embedded root substring."""
    if not isinstance(q,dict):
        return None
    if set(q)=={'mode','expression','dhatu_pada'} and q['mode']=='tinanta' and q['dhatu_pada']=='Atmanepada' and isinstance(q['expression'],str) and q['expression'] in SAM:
        return 'sam'
    if set(q)=={'mode','expression'} and q['mode']=='krdanta' and isinstance(q['expression'],str):
        if q['expression'] in SHYAI:return 'shyai'
        if q['expression']==VID:return 'vid'
    if set(q)=={'mode','words'} and q['mode']=='sandhi' and isinstance(q['words'],list) and all(isinstance(w,str) for w in q['words']) and tuple(q['words']) in ATTESTED:
        return 'sha'
    return None

def _codes(v, source='Ashtadhyayi'):
    return [h['code'] for h in v['history'] if h['source']==source]

def _native(n, q):
    """A failed or alien result blocks the entire composed review."""
    a=n.derive(deepcopy(q))
    if (a.get('request')!=q or a.get('source_revision')!=REV or
        a.get('schema')!='scl.rc6.native-derivation/1' or
        a.get('authorized') is not False or a.get('executed') is not False or
        a.get('status')!='derived' or not a.get('variants')):
        raise ValueError('native branch unavailable or unbound')
    for v in a['variants']:
        if (not isinstance(v.get('surface_slp1'),str) or not v['surface_slp1']
            or not isinstance(v.get('history'),list) or not v['history']
            or v.get('id')!=fingerprint({k:x for k,x in v.items() if k!='id'})):
            raise ValueError('unbound native candidate')
    return deepcopy(a)

def _branch(label, report, *, variants=None, status='conditional', source=None):
    vs = report['variants'] if variants is None else variants
    if not vs:raise ValueError('empty conditional branch')
    return dict(label=label,status=status,source=source,request=deepcopy(report['request']),
                variants=deepcopy(vs))

def _typed(n, q, ctx, label, required, forbidden=(), *, precedes=()):
    report=_native(n, dict(q,scl_context=ctx))
    for v in report['variants']:
        codes=[(h['source'],h['code']) for h in v['history']]
        canon=lambda r: r if isinstance(r,tuple) else ('Ashtadhyayi',r)
        if not {canon(r) for r in required}<=set(codes) or {canon(r) for r in forbidden}&set(codes):
            raise ValueError('typed path contradicts required source trace')
        if any(codes.index(canon(a))>=codes.index(canon(b)) for a,b in precedes):
            raise ValueError('typed path precedence violation')
    return _branch(label,report,source=[list(r) if isinstance(r,tuple) else r for r in required])

def _sam(raw):
    # Dhatupatha 01.0938 is the exception to the mittva assignment.
    # This partitions actual traces and never generates a surface from a string.
    darshana=[]; other=[]
    for v in raw['variants']:
        d=set(_codes(v,'Dhatupatha'))
        if ('01.0938' in d)==('01.0934' in d):
            raise ValueError('missing or contradictory mittva evidence')
        (darshana if '01.0938' in d else other).append(v)
    for vs in (darshana,other):
        choices={('6.4.62' in _codes(v)) for v in vs}
        if choices!={True,False}:raise ValueError('ciNvat option lost within semantic branch')
    return [_branch('darshana',raw,variants=darshana,source=['DP.01.0938','6.4.62']),
            _branch('non_darshana',raw,variants=other,source=['DP.01.0934','6.4.62'])]

def _shyai(n,q):
    if SHYAI[q['expression']]:
        # Nyasa restricts prati-prefixed śyai to the disease sense in this
        # commentary. Keep older contact experiment but do not license it here.
        return [_typed(n,q,'shyai_non_contact','disease',['6.1.25','8.2.47'],precedes=[('6.1.25','8.2.47')]),
                dict(_typed(n,q,'shyai_contact','prefixed_contact_experiment',['6.1.25'],['8.2.47']),status='held')]
    return [_typed(n,q,'shyai_solidification','solidification',['6.1.24','8.2.47'],precedes=[('6.1.24','8.2.47')]),
            _typed(n,q,'shyai_contact','contact',['6.1.24'],['8.2.47'])]

def _vid(n,q):
    return [_typed(n,q,'vitta_ordinary_gain','ordinary_gain',['7.2.15',('Kashika','8.2.58'),'8.2.42'],precedes=[(('Kashika','8.2.58'),'8.2.42')]),
            _typed(n,q,'vitta_wealth_or_recognition','wealth_or_recognition',['8.2.58'])]

def _sha(n,q):
    report=_native(n,dict(q,scl_context='kasika_dental_sha_variants'))
    attested=ATTESTED[tuple(q['words'])]
    listed=[]; extra=[]
    for v in report['variants']:
        c=_codes(v)
        if v['surface_slp1'] in attested:
            if v['surface_slp1'].endswith('Cete'):
                if not {'8.4.40','8.4.63'}<=set(c) or c.index('8.4.40')>=c.index('8.4.63'):
                    raise ValueError('aspirated branch precedence missing')
            elif {'8.4.40','8.4.63'}&set(c):
                raise ValueError('retained dental branch has conflicting trace')
            listed.append(v)
        else:
            extra.append(v)
    if {v['surface_slp1'] for v in listed}!=attested or not extra:
        raise ValueError('source example inventory or diagnostic branch incomplete')
    # The extra form is a generated path, neither declared invalid nor attested.
    for v in extra:
        c=_codes(v)
        if '8.4.40' not in c or '8.4.63' in c:
            raise ValueError('unexplained additional variant')
    return [_branch('kasika_attested_examples',report,variants=listed,status='attested_subset',source=['8.4.63']),
            _branch('additional_generated',report,variants=extra,status='held',source=['8.4.40','8.4.63'])]

def _review(n,q,context=None,profile=None):
    scope=_scope(q)
    out=dict(schema=SCHEMA,rule_id=RULE,request=deepcopy(q),context=context,profile=profile,
             scope=scope,sources=list(SOURCES.get(scope,[])),status='unsupported_scope',
             branches=[],legacy=None,selected_candidates=[],questions=[],reason=None,
             exhaustive=False,independently_approved=False,normative_authorized=False,
             authorized=False,executed=False)
    if not scope:return out
    allowed = {'sam':{'darshana','non_darshana'},
               'shyai':{'disease'} if scope=='shyai' and SHYAI[q['expression']] else {'solidification','contact'},
               'vid':{'ordinary_gain','wealth_or_recognition'},'sha':set()}[scope]
    if (context is not None and (not isinstance(context,str) or context not in allowed)
        or profile is not None and (scope!='sha' or profile not in ('kasika_attested_examples','research_generated'))):
        out.update(status='unsupported_context',reason='context/profile outside source scope')
        return out
    try:
        raw=_native(n,q);out['legacy']=raw
        branches={'sam':lambda:_sam(raw),'shyai':lambda:_shyai(n,q),
                  'vid':lambda:_vid(n,q),'sha':lambda:_sha(n,q)}[scope]()
        out['branches']=branches
        if scope=='sha':
            out['status']='profile_review' if profile else 'clarification_required'
            if profile is None:out['questions']=['Choose cited Kāśikā examples or generated research alternatives.']
            # Profile selection is an evidence view, not grammatical exclusion.
            out['profile_candidates']=[v for b in branches if profile=='research_generated' or profile==b['label'] for v in b['variants']] if profile else []
            out['reason']='Open normative scope: additional derivation retained; cited subset is not exhaustive.'
        elif context is None:
            out.update(status='clarification_required',questions=['Which source-supported meaning is established? '+', '.join(sorted(allowed))+'; otherwise abstain.'])
        else:
            selected=next(b for b in branches if b['label']==context and b['status']=='conditional')
            out.update(status='bounded_context_review',selected_candidates=deepcopy(selected['variants']),
                       reason='Conditional on caller assertion; unselected and legacy paths retained.')
    except (ValueError,KeyError,TypeError,StopIteration) as e:
        out.update(status='blocked',reason=str(e),selected_candidates=[],branches=[])
    return out

def analyze_source_variants(request, *, binary, context=None, profile=None):
    """Review source-conditioned paths without mutating native or RC5 interfaces."""
    return _review(NativeBackend(binary),request,context,profile)

def verify_source_variants(report, *, binary, expected_request, context=None, profile=None):
    """Replay against independently supplied request/context, not report assertions."""
    expected=analyze_source_variants(expected_request,binary=binary,context=context,profile=profile)
    return type(report) is dict and report==expected
