"""P5.11: bounded pure computation bound to a P5.10 grammatical event.
No external effects. Separate controller permit; trusted current context required.
"""
from rc5.e420_productive import ProductiveGraph, digest, canonical, sign, signature_ok
from core080 import math_compute_rc4 as runtime
from copy import deepcopy
PROFILE='P5.11'
# Fixed operator and package names, never user-controlled source fragments.
OPS={k:p for p,(_,ops) in runtime.IMPORTS.items() for k in ops}

def literal(v,depth=0):
    if depth>16: raise ValueError('operand depth')
    if type(v) is bool:return 'satya' if v else 'asatya'
    if type(v) is int and v.bit_length()<=256:return str(v)
    if type(v) is list and len(v)<=256:return '(sūcī '+ ' '.join(literal(a,depth+1) for a in v)+')'
    if type(v) is dict and set(v)=={'numerator','denominator'} and all(type(a) is int for a in v.values()) and v['denominator']!=0:
        return '(bhinnam '+literal(v['numerator'],depth+1)+' '+literal(v['denominator'],depth+1)+')'
    raise ValueError('unsupported typed operand')

def program(task):
    if type(task) is not dict or set(task)!={'object','operator','args'}:raise ValueError('task contract')
    op=task['operator'];args=task['args']
    if type(op) is not str or op not in OPS or type(args) is not list or len(args)>16:raise ValueError('operator or arity budget')
    if len(canonical(task).encode())>32768:raise ValueError('task budget')
    return f'(gaṇanā task (upayoga {OPS[op]}) (darśaya result ({op} '+ ' '.join(literal(v) for v in args)+')))'

def binding(x,task,label,session,head):
    if any(type(v) is not str or not v for v in (label,session,head)):raise ValueError('binding identifiers')
    source=program(task)
    r=ProductiveGraph().evaluate(x)
    if r['status']!='single' or len(r['candidates'])!=1:raise ValueError('unique interpretation required')
    row=r['candidates'][0]; matches=[(e,v) for e,v in zip(row['events'],row['reviews']) if e['label']==label]
    if len(matches)!=1:raise ValueError('event missing')
    e,v=matches[0]
    if e['predicate']!='calculate' or set(e['roles'])!={'actor','object'} or any(len(g)!=1 for g in e['roles'].values()) or e.get('subordinate_actions'):raise ValueError('unsupported computation frame')
    if task['object']!=e['roles']['object'][0]:raise ValueError('task object mismatch')
    if v['disposition']!='review_ready':raise ValueError('event not review ready')
    return dict(profile=PROFILE,session=session,head=head,input_digest=digest(x),event_digest=digest(e),task_digest=digest(task),program_digest=digest(source),purpose='pure_compute'),source

def permit(x,task,label,session,head,key):
    b,_=binding(x,task,label,session,head)
    return dict(body=b,signature=sign(key,b))

def execute(x,task,label,session,head,authorization,controller_pub,result_key):
    b,source=binding(x,task,label,session,head)
    if type(authorization) is not dict or set(authorization)!={'body','signature'} or canonical(authorization['body'])!=canonical(b) or not signature_ok(controller_pub,b,authorization['signature']):raise ValueError('invalid computation permit')
    cert=runtime.run(source)
    body=dict(binding=b,permit_digest=digest(authorization),computation=cert,executed=True,external_effects=False)
    return dict(body=body,signature=sign(result_key,body))

def verify(record,x,task,label,session,head,authorization,controller_pub,result_pub):
    try:
        b,source=binding(x,task,label,session,head)
        if set(authorization)!={'body','signature'} or canonical(authorization['body'])!=canonical(b) or not signature_ok(controller_pub,b,authorization['signature']):return False
        if set(record)!={'body','signature'}:return False
        body=record['body']
        expected=dict(binding=b,permit_digest=digest(authorization),computation=runtime.run(source),executed=True,external_effects=False)
        return canonical(body)==canonical(expected) and signature_ok(result_pub,body,record['signature'])
    except (ValueError,TypeError,KeyError,AttributeError,OverflowError,RecursionError):return False
