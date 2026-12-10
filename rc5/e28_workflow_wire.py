"""Signed workflow candidate transport, additive profile. Same body/signature
and key codebook for the native and compact JSON controls. No execution."""
from copy import deepcopy
import json
from rc5.canonical import canonical
from rc5.compact_workflow import encode,decode
from rc5.e26_pipeline import seal, compute_body, decode_wire as old_decode, encode_wire as old_encode, ARMS
from rc5.e11 import strict_json
from core080.grounded089 import signature_ok
from rc5.e24_benchmark import PUB

FORMATS=('native','compact_json','named_json')

def encode_record(record,fmt):
    if fmt not in FORMATS:raise ValueError('unknown format')
    r=deepcopy(record); a=r['body']['analysis']; codec='json-ir'
    if a['kind']=='workflow_candidates' and a['candidates'] and fmt!='named_json':
        if fmt=='native':
            a['candidates']=[encode(x,'native') for x in a['candidates']];codec='W5.1-collection'
        else:
            a['candidates']=[json.loads(encode(x,'json')) for x in a['candidates']];codec='W5.1-json-collection'
    return canonical(dict(codec=codec,record=r))

def decode_record(wire,fmt,expected_body):
    if fmt not in FORMATS:raise ValueError('unknown format')
    if type(wire) is not str or len(wire.encode())>2_000_000:raise ValueError('wire limit')
    w=strict_json(wire)
    if type(w) is not dict or set(w)!= {'codec','record'} or canonical(w)!=wire:raise ValueError('wire schema')
    r=w['record'];b=r['body'];a=b['analysis']
    if w['codec'] in ('W5.1-collection','W5.1-json-collection'):
        if a['kind']!='workflow_candidates' or not a['candidates']:raise ValueError('unexpected candidate collection')
        f='native' if w['codec']=='W5.1-collection' else 'json'
        a['candidates']=[decode(x if f=='native' else canonical(x),f) for x in a['candidates']]
    elif w['codec']!='json-ir':raise ValueError('unknown codec')
    if set(r)!= {'body','signature'} or b.get('authorized') is not False or b.get('executed') is not False or not signature_ok(PUB,b,r['signature']):raise ValueError('invalid signed review')
    if canonical(b)!=canonical(expected_body):raise ValueError('context mismatch')
    if encode_record(r,fmt)!=wire:raise ValueError('noncanonical encoding')
    return b
