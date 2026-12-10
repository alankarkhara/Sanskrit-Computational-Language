"""P5.14 bounded wave scheduling of pure computations; no external effects.
Guards explicitly reference a preceding Boolean result. Missing/skipped inputs block.
Controller callback supplies independent per-event permits; no permits for skipped nodes.
"""
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from rc5 import e423_workflow as w
PROFILE='P5.14'

def plan(x, guards):
    p=w.plan(x); labels=list(p[0]); deps={k:set(v[1]) for k,v in p[0].items()}
    if type(guards) is not dict or not set(guards)<=set(labels):raise ValueError('guard contract')
    for k,g in guards.items():
        if type(g) is not dict or set(g)!={'event','equals'} or type(g['equals']) is not bool or type(g['event']) is not str or g['event'] not in labels[:labels.index(k)]:raise ValueError('invalid guard')
        deps[k].add(g['event'])
    return p,deps

def _waves(labels,deps):
    done=set()
    while len(done)<len(labels):
        wave=[k for k in labels if k not in done and deps[k]<=done]
        if not wave:raise ValueError('cyclic graph')
        yield wave;done.update(wave)

def _decision(x,p,deps,guards,k,prior,session,head):
    g=guards.get(k)
    if g:
        r=prior[g['event']]
        if r['status']!='computed':return 'blocked',None,None
        value=r['result']['body']['computation']['payload']['outputs'][0]['value']
        if type(value) is not bool:return 'blocked',None,None
        if value!=g['equals']:return 'skipped',None,None
    if any(prior[d]['status']!='computed' for d in deps[k]):return 'blocked',None,None
    if p[1][k][1]['disposition']!='review_ready':return 'blocked',None,None
    refs={d:prior[d]['result'] for d in p[0][k][1]}
    b,source=w._binding(x,p,k,session,head,refs)
    b.update(profile=PROFILE,guard_digest=w.digest(guards),predecessors={d:w.digest(prior[d]) for d in sorted(deps[k])})
    return 'computed',b,source

def _result(b,source,a,pub,key):
    if not w._check(a,b,pub):raise ValueError('invalid computation permit')
    body=w._body(b,source,a)
    return dict(status='computed',permit=a,result=dict(body=body,signature=w.sign(key,body)))

def execute(x,guards,session,head,authorize,controller_pub,result_key,workflow_key,workers=4):
    if type(workers) is not int or not 1<=workers<=8:raise ValueError('worker budget')
    if any(type(v) is not str or not v for v in (session,head)):raise ValueError('binding identifiers')
    x=deepcopy(x);guards=deepcopy(guards);p,deps=plan(x,guards);prior={};waves=[]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for wave in _waves(list(p[0]),deps):
            waves.append(wave); jobs={}; pending={}
            # Authorization on coordinator thread before submitting any work in wave.
            for k in wave:
                status,b,source=_decision(x,p,deps,guards,k,prior,session,head)
                if status!='computed':pending[k]={'status':status};continue
                a=deepcopy(authorize(deepcopy(b)))
                if not w._check(a,b,controller_pub):raise ValueError('invalid computation permit')
                jobs[k]=(b,source,a)
            futures={k:pool.submit(_result,*job,controller_pub,result_key) for k,job in jobs.items()}
            for k in wave:prior[k]=futures[k].result() if k in futures else pending[k]
    body=dict(profile=PROFILE,session=session,head=head,input_digest=w.digest(x),guard_digest=w.digest(guards),waves=waves,records=prior,external_effects=False)
    return dict(body=body,signature=w.sign(workflow_key,body))

def verify(record,x,guards,session,head,controller_pub,result_pub,workflow_pub):
    try:
        if any(type(v) is not str or not v for v in (session,head)):return False
        p,deps=plan(x,guards);prior={};waves=[]; supplied=record['body']['records']
        if set(supplied)!=set(p[0]):return False
        for wave in _waves(list(p[0]),deps):
            waves.append(wave);pending={}
            for k in wave:
                status,b,source=_decision(x,p,deps,guards,k,prior,session,head);r=supplied[k]
                if status!='computed':
                    if r!={'status':status}:return False
                else:
                    if set(r)!={'status','permit','result'} or r['status']!='computed' or not w._check(r['permit'],b,controller_pub):return False
                    if not w._check(r['result'],w._body(b,source,r['permit']),result_pub):return False
                pending[k]=r
            prior.update(pending)
        body=dict(profile=PROFILE,session=session,head=head,input_digest=w.digest(x),guard_digest=w.digest(guards),waves=waves,records=prior,external_effects=False)
        return w._check(record,body,workflow_pub)
    except (ValueError,TypeError,KeyError,AttributeError,OverflowError,RecursionError):return False
