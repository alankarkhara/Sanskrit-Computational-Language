"""Matched full signed review envelope codec, opt-in E5.1.
Native M5.1 clauses and W5.1 workflows; strong compact JSON control can use
shared inflection recipes too. No authorization/execution. Original E2.6 and
E2.8 formats unchanged. Version and arm tag are included in byte accounting.
"""
from copy import deepcopy
import json
from rc5.canonical import canonical, compact_json, decode_compact_json
from rc5.morph_transport import encode as morph_encode, decode as morph_decode
from rc5.compact_workflow import encode as workflow_encode, decode as workflow_decode
from rc5.e26_pipeline import SCHEMA, PUB, compute_body
from rc5.e11 import strict_json
from core080.grounded089 import signature_ok

PROFILE='E5.1'
FORMATS=('native','compact_json','named_json')
TAGS=dict(zip(FORMATS,('N','C','J')))
MAX_WIRE=2_000_000


def _json_clause(ir):
    wire=morph_encode(ir) # same grammar/compiler available in both arms
    alternatives=[['j',ir]]
    if not wire.startswith(('S5|','X5|')):
        alternatives.append(['m',wire])
    if ir.get('schema')=='scl.clause.rc5/1':
        alternatives.append(['c',json.loads(compact_json(ir))])
    elif ir.get('schema')=='scl.extended-clause.rc5/1':
        alternatives.append(['x',json.loads(compact_json(ir['base'])),ir['extension']])
    # Choose shortest actual UTF-8 JSON representation, ties canonical lexical.
    return min(alternatives,key=lambda x:(len(canonical(x).encode()),canonical(x)))


def _decode_json_clause(x):
    if type(x) is not list or len(x)<2:raise ValueError('clause profile')
    if x[0]=='m' and len(x)==2:
        if type(x[1]) is not str or x[1].startswith(('S5|','X5|')):raise ValueError('expected inflected recipe')
        ir=morph_decode(x[1])
    elif x[0]=='c' and len(x)==2:
        ir=decode_compact_json(canonical(x[1]))
    elif x[0]=='x' and len(x)==3:
        ir=dict(schema='scl.extended-clause.rc5/1',base=decode_compact_json(canonical(x[1])),extension=x[2])
    elif x[0]=='j' and len(x)==2:ir=x[1]
    else:raise ValueError('unknown compact clause profile')
    # Validate against the same canonical grammatical encoder, not just JSON types.
    morph_encode(ir)
    if canonical(_json_clause(ir))!=canonical(x):raise ValueError('noncanonical compact clause')
    return ir


def _clause(x,fmt,decode):
    if fmt=='named_json':return x
    if fmt=='compact_json':return _decode_json_clause(x) if decode else _json_clause(x)
    if not decode:return ['m',morph_encode(x)]
    if type(x) is not list or len(x)!=2 or x[0]!='m':raise ValueError('native clause profile')
    return morph_decode(x[1])


def _workflow(x,fmt,decode):
    if fmt=='named_json':return x
    f='native' if fmt=='native' else 'json'
    if not decode:
        w=workflow_encode(x,f)
        return ['w',w if f=='native' else json.loads(w)]
    if type(x) is not list or len(x)!=2 or x[0]!='w':raise ValueError('workflow profile')
    return workflow_decode(x[1] if f=='native' else canonical(x[1]),f)


def _transform(record,fmt,decode=False):
    if fmt not in FORMATS:raise ValueError('unknown format')
    r=deepcopy(record);a=r['body']['analysis']
    if a['kind']=='clause_candidates':
        if type(a['candidates']) is not list:raise ValueError('clause collection')
        a['candidates']=[_clause(c,fmt,decode) for c in a['candidates']]
    elif a['kind']=='workflow_candidates':
        if type(a['candidates']) is not list:raise ValueError('workflow collection')
        a['candidates']=[_workflow(c,fmt,decode) for c in a['candidates']]
    elif a['kind']=='dialogue_revalidation':
        # The completed native paragraph is a separate known field. The
        # accompanying history, scope projection and unresolved alternatives
        # are carried without changes. No guessing at arbitrary dict schemas.
        d=a['report'].get('dialogue')
        if isinstance(d,dict) and d.get('paragraph') is not None:
            d['paragraph']=_workflow(d['paragraph'],fmt,decode)
    return r


def encode_record(record,fmt):
    if fmt not in FORMATS:raise ValueError('unknown format')
    wire=canonical(dict(profile=PROFILE,format=TAGS[fmt],record=_transform(record,fmt)))
    if len(wire.encode())>MAX_WIRE:raise ValueError('wire limit')
    return wire


def decode_record(wire,fmt,expected_body):
    if fmt not in FORMATS or type(wire) is not str or len(wire.encode())>MAX_WIRE:
        raise ValueError('wire format or limit')
    w=strict_json(wire)
    if type(w) is not dict or set(w)!= {'profile','format','record'} or w['profile']!=PROFILE or w['format']!=TAGS[fmt] or canonical(w)!=wire:
        raise ValueError('wire envelope/profile/canonicalization')
    r=_transform(w['record'],fmt,True); b=r['body']
    if set(r)!= {'body','signature'} or b.get('schema')!=SCHEMA or b.get('authorized') is not False or b.get('executed') is not False or not signature_ok(PUB,b,r['signature']):
        raise ValueError('signature or authority boundary')
    if canonical(b)!=canonical(expected_body):raise ValueError('independent context mismatch')
    if encode_record(r,fmt)!=wire:raise ValueError('noncanonical transport encoding')
    return b


def verify_wire(wire,fmt,entry):
    return decode_record(wire,fmt,compute_body(entry))
