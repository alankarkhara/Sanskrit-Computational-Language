"""P5.12 controlled source expression, bounded exact runtime, no external effects."""
import re
from copy import deepcopy
from rc5.e421_compute import OPS, literal, runtime, ProductiveGraph, canonical, digest, sign, signature_ok
PROFILE='P5.12'
ALIASES={'yojana':'add','vyavakalana':'subtract','guṇana':'multiply','bhājana':'divide','ghāta':'power'}
NUMBERS={'eka':1,'dvi':2,'tri':3,'catur':4,'pañca':5,'ṣaṭ':6,'sapta':7,'aṣṭa':8,'nava':9,'daśa':10,'śūnya':0}

def parse_expression(text):
    if type(text) is not str or len(text.encode())>8192:raise ValueError('expression budget')
    tokens=re.findall(r'\(|\)|[^\s()]+',text); i=0; packages=set()
    if len(tokens)>1024:raise ValueError('token budget')
    def parse(depth):
        nonlocal i
        if depth>16 or i>=len(tokens):raise ValueError('expression depth or missing operand')
        t=tokens[i];i+=1
        if t in NUMBERS:return str(NUMBERS[t])
        if re.fullmatch(r'-?(?:0|[1-9][0-9]{0,77})',t):return literal(int(t))
        if t in ('satya','asatya'):return t
        if t!='(' or i>=len(tokens):raise ValueError('invalid expression atom')
        op=tokens[i];i+=1; op=ALIASES.get(op,op)
        if op in OPS:packages.add(OPS[op])
        elif op not in ('sūcī','bhinnam','yadi'):raise ValueError('unregistered operator')
        args=[]
        while i<len(tokens) and tokens[i]!=')':
            args.append(parse(depth+1))
            if len(args)>64:raise ValueError('arity budget')
        if i>=len(tokens):raise ValueError('missing closing parenthesis')
        i+=1
        if op in ('bhinnam','yadi') and len(args)!=(2 if op=='bhinnam' else 3):raise ValueError('invalid special form arity')
        return '('+' '.join([op,*args])+')'
    expr=parse(0)
    if i!=len(tokens) or not packages:raise ValueError('one computational expression required')
    return expr,sorted(packages)

def derive(x,label,session,head):
    if any(type(v) is not str or not v for v in (label,session,head)):raise ValueError('binding identifiers')
    if type(x) is not dict or type(x.get('source')) is not str or len(x['source'].encode())>32768:raise ValueError('source budget')
    lines=x['source'].splitlines(); hits=[i for i,l in enumerate(lines) if ' :: ' in l]
    if len(hits)!=1:raise ValueError('exactly one expression declaration required')
    i=hits[0]; clause,expr=lines[i].split(' :: ',1)
    if not clause.startswith(label+': ') or not expr.endswith('.'):raise ValueError('expression event binding')
    expression,packages=parse_expression(expr[:-1]); lines[i]=clause+'.'
    y=deepcopy(x);y['source']='\n'.join(lines)
    r=ProductiveGraph().evaluate(y)
    if r['status']!='single' or len(r['candidates'])!=1:raise ValueError('unique interpretation required')
    row=r['candidates'][0]; matches=[(e,v) for e,v in zip(row['events'],row['reviews']) if e['label']==label]
    if len(matches)!=1:raise ValueError('event missing')
    e,v=matches[0]
    if e['predicate']!='calculate' or set(e['roles'])!={'actor','object'} or any(len(g)!=1 for g in e['roles'].values()) or e.get('subordinate_actions'):raise ValueError('unsupported computation frame')
    if v['disposition']!='review_ready':raise ValueError('event not review ready')
    source='(gaṇanā task '+' '.join('(upayoga '+p+')' for p in packages)+' (darśaya result '+expression+'))'
    b=dict(profile=PROFILE,session=session,head=head,input_digest=digest(x),event_digest=digest(e),object=e['roles']['object'][0],program_digest=digest(source),purpose='pure_compute')
    return b,source

def permit(x,label,session,head,key):
    b,_=derive(x,label,session,head);return dict(body=b,signature=sign(key,b))

def execute(x,label,session,head,authorization,controller_pub,result_key):
    b,source=derive(x,label,session,head)
    if type(authorization) is not dict or set(authorization)!={'body','signature'} or canonical(authorization['body'])!=canonical(b) or not signature_ok(controller_pub,b,authorization['signature']):raise ValueError('invalid computation permit')
    body=dict(binding=b,permit_digest=digest(authorization),computation=runtime.run(source),executed=True,external_effects=False)
    return dict(body=body,signature=sign(result_key,body))

def verify(record,x,label,session,head,authorization,controller_pub,result_pub):
    try:
        b,source=derive(x,label,session,head)
        if type(authorization) is not dict or set(authorization)!={'body','signature'} or canonical(authorization['body'])!=canonical(b) or not signature_ok(controller_pub,b,authorization['signature']):return False
        expected=dict(binding=b,permit_digest=digest(authorization),computation=runtime.run(source),executed=True,external_effects=False)
        return type(record) is dict and set(record)=={'body','signature'} and canonical(record['body'])==canonical(expected) and signature_ok(result_pub,expected,record['signature'])
    except (ValueError,TypeError,KeyError,AttributeError,OverflowError,RecursionError):return False
