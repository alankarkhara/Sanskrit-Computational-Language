"""G5.2 dependency graph and signed multi-question review. Additive, bounded.
Caches are local trusted process state, not received proof objects.
"""
from copy import deepcopy
from itertools import product
from functools import lru_cache
from rc5.e49_grammar import compile_multiple, review_subordinate
from rc5.e4_joint import instant, FIELDS
from rc5.e46_certificate import digest
from rc5.canonical import canonical
from core080.grounded089 import sign, signature_ok

PROFILE='J5.2-G1'
DYNAMIC=('permission','completed','now')
REQUIRED=tuple(k+'_required' for k in FIELDS)

def split_inputs(inputs):
    x=deepcopy(inputs)
    allowed={'source','objects','scopes','triggers','deadlines',*DYNAMIC,*REQUIRED}
    if type(x) is not dict or not set(x)<=allowed or not {'source','objects','scopes','triggers','deadlines'}<=set(x):raise ValueError('input contract')
    if type(x['source']) is not str or len(x['source'])>512:raise ValueError('source')
    objects=x['objects']
    if type(objects) is not list or not 1<=len(objects)<=16:raise ValueError('object domain')
    approvals=[]
    for o in objects:
        if type(o) is not dict or set(o)!={'id','lemma','version','approved'} or any(type(o[k]) is not str or not o[k] for k in ('id','lemma','version')):raise ValueError('object contract')
        a=o.pop('approved'); approvals.append(a)
        if a is not None and type(a) is not bool:raise ValueError('approval')
    if len({(o['id'],o['version']) for o in objects})!=len(objects):raise ValueError('duplicate identity')
    for k,allowed in [('scopes',('share','read','both')),('triggers',('after_success','after_request'))]:
        if type(x[k]) is not list or not x[k] or any(v not in allowed for v in x[k]):raise ValueError('domain')
    if type(x['deadlines']) is not list or not x['deadlines']:raise ValueError('deadline domain')
    for d in x['deadlines']:
        if d is not None:instant(d)
    e={k:x.pop(k,None) for k in DYNAMIC}; e['approvals']=approvals
    if any(e[k] is not None and type(e[k]) is not bool for k in ('permission','completed')):raise ValueError('evidence')
    if e['now'] is not None:instant(e['now'])
    return x,e

def join(grammar, static):
    if grammar['status'] not in ('single','ambiguous'):return []
    domains=[grammar['candidates'],static['objects'],static['scopes'],static['triggers'],static['deadlines']]
    from math import prod
    if prod(map(len,domains))>256:raise ValueError('candidate budget')
    rows={}
    for g,o,s,t,d in product(*domains):
        roles=g['base']['roles']
        for role in ('karma','adhikaraṇa'):
            if roles.get(role,{}).get('lemma')!=o['lemma']:continue
            r=dict(actor=roles.get('kartā',{}).get('lemma'),object=[o['id'],o['version']],role=role,scope=s,trigger=t,deadline=d,grammar=g)
            if any(static.get(k+'_required') is not None and static[k+'_required']!=r[k] for k in FIELDS):continue
            rows[canonical(r)]=r
    if len(rows)>256:raise ValueError('row budget')
    return [rows[k] for k in sorted(rows)]

def dispositions(rows,static,e):
    approvals={(o['id'],o['version']):a for o,a in zip(static['objects'],e['approvals'])}
    out=[]
    for row in rows:
        a=approvals[tuple(row['object'])]; b=[]
        if a is not True:b.append('approval_unknown' if a is None else 'not_approved')
        if row['trigger']=='after_success' and e['completed'] is not True:b.append('completion_unknown' if e['completed'] is None else 'not_completed')
        if e['permission'] is not True:b.append('permission_unknown' if e['permission'] is None else 'permission_denied')
        if row['deadline'] is not None and row['scope'] in ('read','both'):
            if e['now'] is None:b.append('clock_unknown')
            elif instant(e['now'])>instant(row['deadline']):b.append('deadline_expired')
        out.append(dict(row,blockers=b,disposition='denied' if e['permission'] is False else 'hold' if b else 'review_ready'))
    return out

class Graph:
    def __init__(self):self._nodes={};self.counts={}
    def node(self,name,deps,fn):
        key=digest(deps); entry=self._nodes.get(name)
        if entry is None or entry[0]!=key:
            value=fn(); self._nodes[name]=(key,deepcopy(value));self.counts[name]=self.counts.get(name,0)+1
        return deepcopy(self._nodes[name][1])
    def evaluate(self,inputs):
        s,e=split_inputs(inputs)
        g=self.node('grammar',s['source'],lambda:compile_multiple(s['source']))
        # Subordinate reports remain diagnostic, not silently joined with simple clauses.
        sub=self.node('subordinate',s['source'],lambda:review_subordinate(s['source']))
        rows=self.node('join',[g,s],lambda:join(g,s))
        r=self.node('evidence',[rows,s['objects'],e],lambda:dispositions(rows,s,e))
        status=g['status'] if g['status'] not in ('single','ambiguous') else 'conflict' if not r else 'single' if len(r)==1 else 'ambiguous'
        return dict(profile=PROFILE,status=status,candidates=r,subordinate=sub,authorized=False,executed=False)

def semantic(row):return {k:v for k,v in row.items() if k not in ('blockers','disposition')}
def options(rows):
    if not rows:return {}
    fields={k:[r[k] for r in rows] for k in FIELDS}
    positions=[m['position'] for m in rows[0]['grammar']['modifiers']]
    if all([m['position'] for m in r['grammar']['modifiers']]==positions for r in rows):
        for i in positions:fields['modifier:'+str(i)]=[next(m['target'] for m in r['grammar']['modifiers'] if m['position']==i) for r in rows]
    return fields

def question(rows,source,costs=None):
    if len(rows)<=1:return None
    if len(rows)>16:return None
    fields=options(rows); costs={k:1 for k in fields} if costs is None else costs
    if type(costs) is not dict or not costs or any(k not in fields or type(v) is not int or v<=0 for k,v in costs.items()):raise ValueError('cost contract')
    vals={k:[canonical(v) for v in fields[k]] for k in costs}
    def partition(k,ids):
        groups={}
        for i in ids:groups.setdefault(vals[k][i],[]).append(i)
        return groups
    @lru_cache(None)
    def opt(ids):
        if len(ids)==1:return 0,None
        best=float('inf'),None
        for k in sorted(costs):
            groups=partition(k,ids)
            if len(groups)<2:continue
            score=costs[k]+max(opt(tuple(v))[0] for v in groups.values())
            if score<best[0]:best=score,k
        return best
    ids=tuple(range(len(rows))); cost,k=opt(ids)
    if k is None:return None
    groups=partition(k,ids)
    import json
    return dict(field=k,source=source,worst_cost=cost,choices=[dict(value=json.loads(v),candidates=sorted(digest(semantic(rows[i])) for i in idx)) for v,idx in sorted(groups.items())])

def review(inputs,session,head,history,anchor,pub,costs=None,graph=None):
    """Trusted registry supplies current history digest (including empty history).
    Each answer signs the preceding prefix, static premises, exact question and choice.
    """
    if not isinstance(session,str) or not session or not isinstance(head,str) or not head:raise ValueError('session/head')
    if type(history) is not list or len(history)>16 or digest(history)!=anchor:raise ValueError('history anchor')
    s,_=split_inputs(inputs); premise=digest([s,costs]); report=(graph or Graph()).evaluate(inputs); rows=report['candidates']
    for i,a in enumerate(history):
        q=question(rows,s['source'],costs)
        if q is None or type(a) is not dict or set(a)!={'body','signature'}:raise ValueError('answer shape')
        b=a['body']; expected=dict(profile=PROFILE,session=session,premise=premise,prefix=digest(history[:i]),question=digest(q),choice=b['choice'],authorized=False,executed=False)
        if canonical(b)!=canonical(expected) or not signature_ok(pub,b,a['signature']):raise ValueError('answer replay')
        choices=[c for c in q['choices'] if canonical(c['value'])==canonical(b['choice'])]
        if len(choices)!=1:raise ValueError('choice')
        rows=[r for r in rows if digest(semantic(r)) in choices[0]['candidates']]
    q=question(rows,s['source'],costs)
    return dict(profile=PROFILE,session=session,head=head,input_digest=digest(inputs),history_digest=anchor,cost_digest=digest(costs),status='single' if len(rows)==1 else 'ambiguous' if rows else report['status'],candidates=rows,question=q,subordinate=report['subordinate'],authorized=False,executed=False)

def answer(inputs,session,head,history,anchor,pub,key,choice,costs=None):
    r=review(inputs,session,head,history,anchor,pub,costs); q=r['question']
    if q is None or not any(canonical(c['value'])==canonical(choice) for c in q['choices']):raise ValueError('unadmitted choice')
    s,_=split_inputs(inputs)
    b=dict(profile=PROFILE,session=session,premise=digest([s,costs]),prefix=anchor,question=digest(q),choice=choice,authorized=False,executed=False)
    return dict(body=b,signature=sign(key,b))

def issue(inputs,session,head,history,anchor,pub,key,costs=None):
    b=review(inputs,session,head,history,anchor,pub,costs);return dict(body=b,signature=sign(key,b))

def encode(record,mode):
    if mode=='full':return canonical(record).encode()
    if mode in ('scl_recipe','json_recipe'):
        # Same recipe and exact same wire in both arms by design.
        return canonical(dict(profile=PROFILE,body_digest=digest(record['body']),signature=record['signature'])).encode()
    raise ValueError('mode')

def receive(wire,mode,inputs,session,head,history,anchor,pub,costs=None):
    import json
    if type(wire) is not bytes or len(wire)>2_000_000:raise ValueError('wire budget')
    data=json.loads(wire);b=review(inputs,session,head,history,anchor,pub,costs)
    rec=dict(body=b,signature=data['signature'])
    if not signature_ok(pub,b,rec['signature']) or encode(rec,mode)!=wire:raise ValueError('wire replay')
    return rec
