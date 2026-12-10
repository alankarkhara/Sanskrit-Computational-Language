"""P5.13: bounded, pure result-dependent computation; trusted context and test keys.
Each step requires its own permit; replay verifies every prior result before use.
"""
import re
from copy import deepcopy
from rc5.e422_expression import parse_expression, literal, runtime, ProductiveGraph, canonical, digest, sign, signature_ok
PROFILE='P5.13'
LABEL=r'[A-Za-z][A-Za-z0-9_]{0,31}'
REF=re.compile(r'@('+LABEL+r')')

def plan(x):
    if type(x) is not dict or type(x.get('source')) is not str or len(x['source'].encode())>32768:raise ValueError('source budget')
    y=deepcopy(x); lines=[]; expressions={}
    for line in x['source'].splitlines():
        m=re.fullmatch(r'('+LABEL+r'): (.+) :: (.+)\.',line)
        if not m:raise ValueError('each event requires an expression')
        label,clause,expr=m.groups()
        if label in expressions:raise ValueError('duplicate label')
        tokens=re.findall(r'\(|\)|[^\s()]+',expr)
        refs=[]
        for t in tokens:
            if '@' in t:
                r=REF.fullmatch(t)
                if not r or r[1] not in expressions:raise ValueError('invalid or forward result reference')
                if r[1] not in refs:refs.append(r[1])
        # Validate syntax without evaluating; substitute a safe numeric placeholder.
        parse_expression(' '.join('0' if REF.fullmatch(t) else t for t in tokens))
        expressions[label]=(expr,refs);lines.append(label+': '+clause+'.')
    if not 1<=len(lines)<=32:raise ValueError('event budget')
    y['source']='\n'.join(lines);r=ProductiveGraph().evaluate(y)
    if r['status']!='single' or len(r['candidates'])!=1:raise ValueError('unique workflow required')
    row=r['candidates'][0]; events={e['label']:(e,v) for e,v in zip(row['events'],row['reviews'])}
    if list(events)!=list(expressions):raise ValueError('event mismatch')
    for e,v in events.values():
        if e['predicate']!='calculate' or set(e['roles'])!={'actor','object'} or any(len(g)!=1 for g in e['roles'].values()) or e.get('subordinate_actions'):raise ValueError('unsupported computation frame')
    return expressions,events

def _binding(x,p,label,session,head,prior):
    if any(type(v) is not str or not v for v in (label,session,head)):raise ValueError('binding identifiers')
    expressions,events=p
    if label not in expressions:raise ValueError('unknown event')
    e,v=events[label]
    if v['disposition']!='review_ready':raise ValueError('event not review ready')
    expr,refs=expressions[label]
    if any(k not in prior for k in refs):raise ValueError('missing verified predecessor')
    # Reference tokens are data, never executable text from the record.
    tokens=re.findall(r'\(|\)|[^\s()]+',expr)
    substituted=' '.join(literal(prior[REF.fullmatch(t)[1]]['body']['computation']['payload']['outputs'][0]['value']) if REF.fullmatch(t) else t for t in tokens)
    expression,packages=parse_expression(substituted)
    source='(gaṇanā task '+' '.join('(upayoga '+p+')' for p in packages)+' (darśaya result '+expression+'))'
    b=dict(profile=PROFILE,session=session,head=head,input_digest=digest(x),label=label,event_digest=digest(e),program_digest=digest(source),dependencies={k:digest(prior[k]) for k in refs},prefix_digest=digest(list(prior.values())),purpose='pure_compute')
    return b,source

def _check(envelope,b,pub):
    return type(envelope) is dict and set(envelope)=={'body','signature'} and canonical(envelope['body'])==canonical(b) and signature_ok(pub,b,envelope['signature'])

def _body(b,source,a):
    return dict(binding=b,permit_digest=digest(a),computation=runtime.run(source),executed=True,external_effects=False)

def _prefix(x,p,session,head,history,controller_pub,result_pub):
    if type(history) is not list or len(history)>len(p[0]):raise ValueError('history budget')
    prior={}
    for label,item in zip(p[0],history):
        if type(item) is not dict or set(item)!={'permit','result'}:raise ValueError('history contract')
        b,source=_binding(x,p,label,session,head,prior)
        if not _check(item['permit'],b,controller_pub):raise ValueError('invalid prior permit')
        expected=_body(b,source,item['permit'])
        if not _check(item['result'],expected,result_pub):raise ValueError('invalid prior result')
        prior[label]=item['result']
    return prior

def _next(x,label,session,head,history,controller_pub,result_pub):
    p=plan(x);prior=_prefix(x,p,session,head,history,controller_pub,result_pub)
    if len(prior)==len(p[0]) or list(p[0])[len(prior)]!=label:raise ValueError('out of order event')
    return _binding(x,p,label,session,head,prior)

def permit(x,label,session,head,history,controller_pub,result_pub,key):
    b,_=_next(x,label,session,head,history,controller_pub,result_pub)
    return dict(body=b,signature=sign(key,b))

def execute(x,label,session,head,history,authorization,controller_pub,result_pub,result_key):
    b,source=_next(x,label,session,head,history,controller_pub,result_pub)
    if not _check(authorization,b,controller_pub):raise ValueError('invalid computation permit')
    body=_body(b,source,authorization)
    return dict(body=body,signature=sign(result_key,body))

def certify(x,session,head,history,controller_pub,result_pub,key):
    p=plan(x);prior=_prefix(x,p,session,head,history,controller_pub,result_pub)
    if len(prior)!=len(p[0]):raise ValueError('incomplete workflow')
    body=dict(profile=PROFILE,session=session,head=head,input_digest=digest(x),history_digest=digest(history),results={k:v['body']['computation']['payload']['outputs'][0]['value'] for k,v in prior.items()},external_effects=False)
    return dict(body=body,signature=sign(key,body))

def verify(record,x,session,head,history,controller_pub,result_pub,workflow_pub):
    try:
        p=plan(x);prior=_prefix(x,p,session,head,history,controller_pub,result_pub)
        if len(prior)!=len(p[0]):return False
        b=dict(profile=PROFILE,session=session,head=head,input_digest=digest(x),history_digest=digest(history),results={k:v['body']['computation']['payload']['outputs'][0]['value'] for k,v in prior.items()},external_effects=False)
        return _check(record,b,workflow_pub)
    except (ValueError,TypeError,KeyError,AttributeError,OverflowError,RecursionError):return False
