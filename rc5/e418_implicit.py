"""P5.8 bounded third-person omitted subject, with E4.17 replay/clarification adapted to the new profile."""
from rc5.e417_unified import *
from rc5.e417_unified import _VERBS
from functools import lru_cache
PROFILE='P5.8'

# Synthetic nominative probes, not words asserted to occur in source.
PROBES={'ekavacana':('saḥ','sā','tat'),'dvivacana':('tau','te'),'bahuvacana':('te','tāḥ','tāni')}
def compile_implicit(source):
    words=unicodedata.normalize('NFC',source).split()
    base=compile_joint(source)
    if base['status']=='hold':return base
    verbs=[w for w in words if w in _VERBS]
    if len(verbs)!=1 or len(words)>11:return base
    number=_VERBS[verbs[0]][2]
    rows={canonical(c):c for c in base['candidates']}
    for probe in PROBES[number]:
        trial=compile_joint(probe+' '+source)
        if trial['status']=='hold':return dict(status='hold',candidates=[])
        for raw in trial['candidates']:
            h=raw['base']['roles'].get('kartā',{})
            if h.get('lemma')!='@pronoun' or h.get('position')!=0 or h.get('vacana')!=number:continue
            c=deepcopy(raw)
            for role,head in c['base']['roles'].items():
                if role=='kartā':
                    head.pop('pronoun',None);head.pop('position',None);head['implicit']=True
                elif 'position' in head:head['position']-=1
            for m in c['modifiers']:m['position']-=1
            rows[canonical(c)]=c
            if len(rows)>256:return dict(status='hold',candidates=[])
    return dict(status='single' if len(rows)==1 else 'ambiguous' if rows else base['status'],candidates=[rows[k] for k in sorted(rows)])

class ImplicitGraph(Graph):
    def evaluate(self,x):
        s,f,r,n=unpack(x)
        def build():
            try:y,p=lower(s)
            except (ValueError,TypeError,RecursionError) as e:return dict(status='unsupported',reason=str(e),candidates=[]),[]
            return derive(y,compile_implicit),p
        d,p=self.node('implicit_discourse',s,build)
        out=self.node('evidence',[d,f,r,n],lambda:review_quantified(d['candidates'],f,r,n))
        return dict(profile=PROFILE,status=d['status'],reason=d.get('reason'),source_derivation=p,candidates=out,authorized=False,executed=False)

def features(events):
    out={}
    for e in events:
        for role,group in e['roles'].items():out[e['label']+'.role.'+role]=group
        for m in e['grammar']['modifiers']:out[e['label']+'.modifier.'+str(m['position'])]=m['target']
    return out

def plan(x,selected=()):
    """Exact minimax unit-question tree over role/attachment fields, up to 16 candidates."""
    s,_,_,_=unpack(x);r=ImplicitGraph().evaluate(x)
    rows={digest(c['events']):c['events'] for c in r['candidates']}
    if len(rows)>16:return dict(status='hold',reason='question budget')
    if not rows:return dict(status=r['status'])
    ids=tuple(sorted(rows)); fs={k:features(v) for k,v in rows.items()}
    keys=sorted(set.intersection(*(set(v) for v in fs.values())))
    def partition(state,k):
        groups={}
        for i in state:groups.setdefault(canonical(fs[i][k]),[]).append(i)
        return {a:tuple(v) for a,v in sorted(groups.items())}
    @lru_cache(None)
    def best(state):
        if len(state)==1:return 0,None
        choices=[]
        for k in keys:
            groups=partition(state,k)
            if len(groups)<2:continue
            costs=[best(v)[0] for v in groups.values()]
            if all(c is not None for c in costs):choices.append((1+max(costs),k))
        return min(choices) if choices else (None,None)
    for k,a in selected:
        _,expected=best(ids)
        if k!=expected or k is None:raise ValueError('question order')
        ids=partition(ids,k)[a]
    cost,k=best(ids)
    result=dict(profile=PROFILE,premise=digest(s),remaining=list(ids),worst_case=cost,authorized=False,executed=False)
    if len(ids)==1:return dict(result,status='confirmed_candidate')
    if k is None:return dict(result,status='hold',reason='indistinguishable fields')
    return dict(result,status='question',field=k,options=[dict(answer=a,candidates=list(v)) for a,v in partition(ids,k).items()])

def confirm_step(x,session,history,answer,key):
    q=plan(x,[(a['field'],a['answer']) for a in history]);
    if q['status']!='question' or answer not in [v['answer'] for v in q['options']]:raise ValueError('answer')
    b=dict(profile=PROFILE,session=session,premise=q['premise'],previous=digest(history),question=digest(q),field=q['field'],answer=answer)
    return dict(body=b,signature=sign(key,b))

def resume(x,session,records,anchor,pub):
    fail=dict(status='reask',authorized=False,executed=False)
    try:
        if digest(records)!=anchor:return fail
        history=[]
        for rec in records:
            b=rec['body'];q=plan(x,[(a['field'],a['answer']) for a in history])
            if q['status']!='question' or b!=dict(profile=PROFILE,session=session,premise=q['premise'],previous=digest(history),question=digest(q),field=q['field'],answer=b['answer']) or b['answer'] not in [v['answer'] for v in q['options']] or not signature_ok(pub,b,rec['signature']):return fail
            history.append(b)
        q=plan(x,[(a['field'],a['answer']) for a in history])
        if q['status']=='confirmed_candidate':q['candidate']=next(c for c in ImplicitGraph().evaluate(x)['candidates'] if digest(c['events'])==q['remaining'][0])
        return q
    except (ValueError,KeyError,TypeError,AttributeError,StopIteration):return fail

# Bind the new profile, not the inherited P5.6 replay implementation.
def issue(x,session,head,key):
    if not isinstance(session,str) or not session or not isinstance(head,str) or not head:raise ValueError('session/head')
    b=dict(session=session,head=head,input_digest=digest(x),review=ImplicitGraph().evaluate(x))
    return dict(body=b,signature=sign(key,b))
def encode(rec,mode):
    if mode=='full':return canonical(rec).encode()
    if mode in ('scl_recipe','json_recipe'):return canonical(dict(profile=PROFILE,body_digest=digest(rec['body']),signature=rec['signature'])).encode()
    raise ValueError('mode')
def receive(wire,mode,x,session,head,pub):
    if type(wire) is not bytes or len(wire)>4_000_000:raise ValueError('wire')
    b=dict(session=session,head=head,input_digest=digest(x),review=ImplicitGraph().evaluate(x));rec=dict(body=b,signature=strict_json(wire.decode())['signature'])
    if not signature_ok(pub,b,rec['signature']) or encode(rec,mode)!=wire:raise ValueError('replay')
    return rec
