"""P5.7 bounded joint discourse/attachment review; never executes."""
from rc5.e416_discourse import *
from rc5.e416_discourse import _VERBS, _FRAMES
from rc5.e210_morphology import ADJECTIVE_FORMS, ADDRESS
from functools import lru_cache
PROFILE='P5.7'

def compile_joint(source):
    words=unicodedata.normalize('NFC',source).split()
    fail=dict(status='unsupported',candidates=[])
    if not 1<=len(words)<=12:return fail
    mods=[i for i,w in enumerate(words) if w in ADJECTIVE_FORMS]
    if not any(w in PRONOUNS for w in words):
        return compile_multiple(source)
    if len(mods)>3:return dict(fail,status='hold')
    if any(ADDRESS.analyze(words[i]) for i in mods):return dict(fail,status='hold')
    kept=[i for i in range(len(words)) if i not in mods]
    base=compile_discourse(' '.join(words[i] for i in kept))
    rows={}
    for g in base['candidates']:
        g=deepcopy(g)
        for h in g['base']['roles'].values():
            if 'position' in h:h['position']=kept[h['position']]
        heads=g['base']['roles']
        options=[[dict(position=i,surface=words[i],lemma='nava',target='role:'+r,gender=h['liṅga'],case=h['vibhakti'],number=h['vacana']) for r,h in heads.items() if (h['liṅga'],h['vibhakti'],h['vacana']) in ADJECTIVE_FORMS[words[i]]] for i in mods]
        for combo in product(*options):
            row=dict(g,modifiers=list(combo));rows[canonical(row)]=row
            if len(rows)>256:return dict(fail,status='hold')
    return dict(status='single' if len(rows)==1 else 'ambiguous' if rows else base['status'] if not base['candidates'] else 'conflict',candidates=[rows[k] for k in sorted(rows)])

class UnifiedGraph(Graph):
    def evaluate(self,x):
        s,f,r,n=unpack(x)
        def build():
            try:y,p=lower(s)
            except (ValueError,TypeError,RecursionError) as e:return dict(status='unsupported',reason=str(e),candidates=[]),[]
            return derive(y,compile_joint),p
        d,p=self.node('unified_discourse',s,build)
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
    s,_,_,_=unpack(x);r=UnifiedGraph().evaluate(x)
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
        if q['status']=='confirmed_candidate':q['candidate']=next(c for c in UnifiedGraph().evaluate(x)['candidates'] if digest(c['events'])==q['remaining'][0])
        return q
    except (ValueError,KeyError,TypeError,AttributeError,StopIteration):return fail

# Bind the new profile, not the inherited P5.6 replay implementation.
def issue(x,session,head,key):
    if not isinstance(session,str) or not session or not isinstance(head,str) or not head:raise ValueError('session/head')
    b=dict(session=session,head=head,input_digest=digest(x),review=UnifiedGraph().evaluate(x))
    return dict(body=b,signature=sign(key,b))
def encode(rec,mode):
    if mode=='full':return canonical(rec).encode()
    if mode in ('scl_recipe','json_recipe'):return canonical(dict(profile=PROFILE,body_digest=digest(rec['body']),signature=rec['signature'])).encode()
    raise ValueError('mode')
def receive(wire,mode,x,session,head,pub):
    if type(wire) is not bytes or len(wire)>4_000_000:raise ValueError('wire')
    b=dict(session=session,head=head,input_digest=digest(x),review=UnifiedGraph().evaluate(x));rec=dict(body=b,signature=strict_json(wire.decode())['signature'])
    if not signature_ok(pub,b,rec['signature']) or encode(rec,mode)!=wire:raise ValueError('replay')
    return rec
