"""E5.2 additive complete-candidate source-replay optimization.
Native and compact JSON share the same exact reconstruction recipe. Never
compress a confirmed subset by replaying an ambiguous source as that subset.
The caller supplies independent expected context and the original source.
"""
from copy import deepcopy
from rc5.canonical import canonical
from rc5.e11 import strict_json
from rc5.extended_canonical import compile_extended
from rc5.e26_pipeline import SCHEMA, PUB, compute_body, public_case
from rc5.e211_wire import FORMATS, TAGS, MAX_WIRE, _transform
from core080.grounded089 import signature_ok

PROFILE='E5.2'
MAX_SOURCE=1024

def _source(entry):
    c=public_case(entry)
    return c.get('source') if entry.get('kind')=='decision' else None

def _recipe_candidates(source):
    if type(source) is not str or not source.strip() or len(source)>MAX_SOURCE:raise ValueError('source recipe outside bounds')
    p=compile_extended(source)
    if p['status'] not in ('single','ambiguous') or not p['candidates']:raise ValueError('nonempty admitted candidate collection required')
    return p['status'],p['candidates']

def _recipe_matches(record,source):
    try:
        a=record['body']['analysis'];s,c=_recipe_candidates(source)
        return a['kind']=='clause_candidates' and a['status']==s and canonical(a['candidates'])==canonical(c)
    except (KeyError,ValueError,TypeError,AttributeError,IndexError):return False

def _envelope(record,fmt):return canonical(dict(profile=PROFILE,format=TAGS[fmt],record=record))

def encode_record(record,fmt,source=None):
    if fmt not in FORMATS:raise ValueError('unknown format')
    wires=[_envelope(_transform(record,fmt),fmt)]
    if fmt!='named_json' and _recipe_matches(record,source):
        r=deepcopy(record);r['body']['analysis']['candidates']={'source_recipe':source}
        wires.append(_envelope(r,fmt))
    # The stronger JSON control can also select the same source-replay recipe.
    w=min(wires,key=lambda x:(len(x.encode()),x))
    if len(w.encode())>MAX_WIRE:raise ValueError('wire limit')
    return w

def decode_record(wire,fmt,expected_body,source=None):
    if fmt not in FORMATS or type(wire) is not str or len(wire.encode())>MAX_WIRE:raise ValueError('wire format or limit')
    e=strict_json(wire)
    if type(e) is not dict or set(e)!= {'profile','format','record'} or e['profile']!=PROFILE or e['format']!=TAGS[fmt] or canonical(e)!=wire:raise ValueError('noncanonical wire')
    r=deepcopy(e['record']);a=r['body']['analysis'];candidate_field=a.get('candidates')
    if a['kind']=='clause_candidates' and type(candidate_field) is dict:
        if fmt=='named_json' or set(candidate_field)!= {'source_recipe'} or candidate_field['source_recipe']!=source:raise ValueError('invalid source recipe or independent source mismatch')
        status,candidates=_recipe_candidates(source)
        if status!=a['status']:raise ValueError('source status mismatch')
        a['candidates']=candidates
    else:r=_transform(r,fmt,True)
    b=r['body']
    if set(r)!= {'body','signature'} or b.get('schema')!=SCHEMA or b.get('authorized') is not False or b.get('executed') is not False or not signature_ok(PUB,b,r['signature']):raise ValueError('signature or authority boundary')
    if canonical(b)!=canonical(expected_body):raise ValueError('independent body mismatch')
    if encode_record(r,fmt,source)!=wire:raise ValueError('noncanonical transport selection')
    return b

def verify_wire(wire,fmt,entry):return decode_record(wire,fmt,compute_body(entry),_source(entry))
