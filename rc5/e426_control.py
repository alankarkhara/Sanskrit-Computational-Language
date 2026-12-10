"""P5.15: native guard suffix, conditional result selection and local concurrent memoization.
Pure calculations only. All permits and signatures remain context-bound; cold replay is mandatory.
"""
import re
from collections import OrderedDict
from concurrent.futures import Future, ThreadPoolExecutor
from threading import Lock
from copy import deepcopy
from rc5 import e425_parallel as p
from rc5 import e423_workflow as w
PROFILE='P5.15'
MERGE=re.compile(r'\(saṅgama @('+w.LABEL+r') @('+w.LABEL+r') @('+w.LABEL+r')\)')
GUARD=re.compile(r' yadi @('+w.LABEL+r') (satya|asatya)$')

def plan(x):
    if type(x) is not dict or type(x.get('source')) is not str or len(x['source'].encode())>32768:raise ValueError('source budget')
    y=deepcopy(x); lines=[]; guards={}; merges={}; originals={}
    for line in x['source'].splitlines():
        m=re.fullmatch(r'('+w.LABEL+r'): (.+) :: (.+)\.',line)
        if not m:raise ValueError('event syntax')
        k,clause,expr=m.groups()
        if k in originals:raise ValueError('duplicate event')
        g=GUARD.search(expr)
        if g:guards[k]={'event':g[1],'equals':g[2]=='satya'};expr=expr[:g.start()]
        triples=[m.groups() for m in MERGE.finditer(expr)]
        for c,t,f in triples:
            if len({c,t,f})!=3 or any(a not in originals for a in (c,t,f)):raise ValueError('invalid merge reference')
            if guards.get(t)!={'event':c,'equals':True} or guards.get(f)!={'event':c,'equals':False}:raise ValueError('merge requires complementary guards')
        # Replace exact merge forms with a safe placeholder for inherited syntax checking.
        clean=MERGE.sub('0',expr)
        if 'saṅgama' in clean:raise ValueError('malformed merge')
        originals[k]=expr;merges[k]=triples;lines.append(k+': '+clause+' :: '+clean+'.')
    y['source']='\n'.join(lines); base,deps=p.plan(y,guards)
    for k,triples in merges.items():
        for triple in triples:deps[k].update(triple)
    return base,deps,guards,merges,originals

def value(r):return r['result']['body']['computation']['payload']['outputs'][0]['value']

def decision(x,compiled,k,prior,session,head):
    base,deps,guards,merges,originals=compiled
    g=guards.get(k)
    if g:
        r=prior[g['event']]
        if r['status']!='computed' or type(value(r)) is not bool:return 'blocked',None,None
        if value(r)!=g['equals']:return 'skipped',None,None
    selected={}
    for c,t,f in merges[k]:
        r=prior[c]
        if r['status']!='computed' or type(value(r)) is not bool:return 'blocked',None,None
        a,b=(t,f) if value(r) else (f,t)
        if prior[a]['status']!='computed' or prior[b]['status']!='skipped':return 'blocked',None,None
        selected[(c,t,f)]=a
    expr=MERGE.sub(lambda m:'@'+selected[m.groups()],originals[k])
    refs=list(dict.fromkeys(w.REF.fullmatch(t)[1] for t in re.findall(r'\(|\)|[^\s()]+',expr) if w.REF.fullmatch(t)))
    if any(prior[d]['status']!='computed' for d in refs) or base[1][k][1]['disposition']!='review_ready':return 'blocked',None,None
    # Only selected operands reach the inherited typed expression resolver.
    altered=({**base[0],k:(expr,refs)},base[1]); b,source=w._binding(x,altered,k,session,head,{d:prior[d]['result'] for d in refs})
    b.update(profile=PROFILE,predecessors={d:w.digest(prior[d]) for d in sorted(deps[k])},selection=[list(triple)+[a] for triple,a in selected.items()])
    return 'computed',b,source

class ConcurrentCache:
    """Bounded local cache; single flight per exact pure program; no authorization cached."""
    def __init__(self,capacity=128):
        if type(capacity) is not int or not 1<=capacity<=1024:raise ValueError('capacity')
        self.capacity=capacity;self._lock=Lock();self._values=OrderedDict();self._pending={};self.evaluations=0;self.hits=0
    def run(self,source):
        with self._lock:
            if source in self._values:
                self.hits+=1;self._values.move_to_end(source);return deepcopy(self._values[source])
            f=self._pending.get(source);owner=f is None
            if owner:f=Future();self._pending[source]=f;self.evaluations+=1
            else:self.hits+=1
        if not owner:return deepcopy(f.result())
        try:r=deepcopy(w.runtime.run(source))
        except BaseException as exc:
            with self._lock:self._pending.pop(source);f.set_exception(exc)
            raise
        with self._lock:
            self._values[source]=r
            if len(self._values)>self.capacity:self._values.popitem(last=False)
            self._pending.pop(source);f.set_result(r)
        return deepcopy(r)

def body(b,source,a,cache=None):
    return dict(binding=b,permit_digest=w.digest(a),computation=cache.run(source) if cache is not None else w.runtime.run(source),executed=True,external_effects=False)

def execute(x,session,head,authorize,controller_pub,result_key,workflow_key,workers=4,cache=None):
    if type(workers) is not int or not 1<=workers<=8:raise ValueError('worker budget')
    if any(type(v) is not str or not v for v in (session,head)):raise ValueError('binding identifiers')
    x=deepcopy(x);compiled=plan(x);prior={};waves=[]
    def compute(b,source,a):
        r=body(b,source,a,cache);return dict(status='computed',permit=a,result=dict(body=r,signature=w.sign(result_key,r)))
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for wave in p._waves(list(compiled[0][0]),compiled[1]):
            waves.append(wave);jobs={};pending={}
            for k in wave:
                status,b,source=decision(x,compiled,k,prior,session,head)
                if status!='computed':pending[k]={'status':status};continue
                a=deepcopy(authorize(deepcopy(b)))
                if not w._check(a,b,controller_pub):raise ValueError('invalid permit')
                jobs[k]=(b,source,a)
            futures={k:pool.submit(compute,*job) for k,job in jobs.items()}
            for k in wave:prior[k]=futures[k].result() if k in futures else pending[k]
    b=dict(profile=PROFILE,session=session,head=head,input_digest=w.digest(x),waves=waves,records=prior,external_effects=False)
    return dict(body=b,signature=w.sign(workflow_key,b))

def verify(record,x,session,head,controller_pub,result_pub,workflow_pub):
    try:
        if any(type(v) is not str or not v for v in (session,head)):return False
        compiled=plan(x);prior={};waves=[];supplied=record['body']['records']
        if set(supplied)!=set(compiled[0][0]):return False
        for wave in p._waves(list(compiled[0][0]),compiled[1]):
            waves.append(wave);pending={}
            for k in wave:
                status,b,source=decision(x,compiled,k,prior,session,head);r=supplied[k]
                if status!='computed':
                    if r!={'status':status}:return False
                elif set(r)!={'status','permit','result'} or r['status']!='computed' or not w._check(r['permit'],b,controller_pub) or not w._check(r['result'],body(b,source,r['permit']),result_pub):return False
                pending[k]=r
            prior.update(pending)
        b=dict(profile=PROFILE,session=session,head=head,input_digest=w.digest(x),waves=waves,records=prior,external_effects=False)
        return w._check(record,b,workflow_pub)
    except (ValueError,TypeError,KeyError,AttributeError,OverflowError,RecursionError):return False
