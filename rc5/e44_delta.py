"""Signed stateful review transport. Both delta formats share the same algorithm.
The caller must supply independently trusted previous/current inputs and heads.
A state transition is review-only, never execution authority.
"""
import json
from copy import deepcopy
from rc5.canonical import canonical
from rc5.e46_certificate import issue, verify, body, digest
from core080.grounded089 import sign, signature_ok

KEYS=('head','input_digest','cost_digest','report','route','candidates','status','rejected','rules','actor','object','role','scope','trigger','deadline','grammar','blockers','disposition','action','model_call_requested','question','worst_cost','reason','base','roles','lemma','version','authorized','executed')
CODES={k:-i-1 for i,k in enumerate(KEYS)}
FORMATS=('full','json_delta','native_delta')

def changes(a,b,path=()):
    if canonical(a)==canonical(b): return []
    if type(a) is dict and type(b) is dict and a.keys()==b.keys():
        return [r for k in sorted(a) for r in changes(a[k],b[k],path+(k,))]
    if type(a) is list and type(b) is list and len(a)==len(b):
        return [r for i,(x,y) in enumerate(zip(a,b)) for r in changes(x,y,path+(i,))]
    return [[list(path),deepcopy(b)]]

def encode_paths(ops,fmt):
    if fmt=='json_delta': return deepcopy(ops)
    if fmt!='native_delta': raise ValueError('format')
    return [[[CODES.get(k,k) if type(k) is str else k for k in p],v] for p,v in deepcopy(ops)]

def apply(old,ops,fmt):
    result=deepcopy(old)
    if type(ops) is not list or len(ops)>8192: raise ValueError('patch budget')
    for op in ops:
        if type(op) is not list or len(op)!=2 or type(op[0]) is not list: raise ValueError('patch shape')
        p,v=op
        if len(p)>64: raise ValueError('path depth')
        path=[]
        for k in p:
            if type(k) is int and k<0 and fmt=='native_delta':
                if -k>len(KEYS): raise ValueError('unknown path code')
                k=KEYS[-k-1]
            if type(k) not in (str,int) or (type(k) is int and k<0): raise ValueError('path token')
            path.append(k)
        if not path: result=deepcopy(v);continue
        node=result
        for i,k in enumerate(path):
            if type(node) is dict and type(k) is str and k in node: pass
            elif type(node) is list and type(k) is int and 0<=k<len(node): pass
            else: raise ValueError('path mismatch')
            if i==len(path)-1: node[k]=deepcopy(v)
            else: node=node[k]
    return result

def payload(old,new,fmt):
    if fmt not in FORMATS: raise ValueError('format')
    common=dict(profile='J5.1-D1',base=digest(old),format=fmt,signature=new['signature'])
    full=dict(common,mode='full',data=new['body'])
    if fmt=='full': return full
    delta=dict(common,mode='delta',data=encode_paths(changes(old['body'],new['body']),fmt))
    return delta if len(canonical(delta).encode())<len(canonical(full).encode()) else full

def emit(old,new,fmt,key):
    p=payload(old,new,fmt)
    return canonical(dict(transition=p,signature=sign(key,p))).encode()

def receive(wire,old,previous_inputs,current_inputs,session,previous_head,current_head,pub,fmt,previous_costs=None,current_costs=None):
    if previous_head==current_head: raise ValueError('head must advance')
    verify(old,previous_inputs,session,previous_head,pub,previous_costs)
    if type(wire) is not bytes or len(wire)>2_000_000: raise ValueError('wire budget')
    envelope=json.loads(wire)
    if type(envelope) is not dict or set(envelope)!={'transition','signature'} or canonical(envelope).encode()!=wire: raise ValueError('envelope shape/canonical')
    p=envelope['transition']
    if not signature_ok(pub,p,envelope['signature']): raise ValueError('transition signature')
    if type(p) is not dict or set(p)!={'profile','base','format','signature','mode','data'} or p['base']!=digest(old) or p['format']!=fmt or p['profile']!='J5.1-D1': raise ValueError('transition context')
    if p['mode']=='full': b=p['data']
    elif p['mode']=='delta' and fmt!='full': b=apply(old['body'],p['data'],fmt)
    else: raise ValueError('mode')
    new=dict(body=b,signature=p['signature'])
    verify(new,current_inputs,session,current_head,pub,current_costs)
    if canonical(p)!=canonical(payload(old,new,fmt)): raise ValueError('noncanonical transition')
    return new
