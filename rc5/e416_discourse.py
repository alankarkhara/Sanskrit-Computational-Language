"""P5.6 closed-discourse pronoun resolution. Review only, bounded syntax."""
from rc5.e414_quantified import *
from rc5.e415_connectives import lower
from grammar.clause_roles_rc4 import _FRAMES,_VERBS,_MORPHOLOGY
from rc5.canonical import SCHEMA
from itertools import product
from copy import deepcopy
import unicodedata
PROFILE='P5.6'
REVERSE={v:k for k,v in ROLE.items()}
M,F,N='puṃliṅga','strīliṅga','napuṃsakaliṅga'
S,D,P='ekavacana','dvivacana','bahuvacana'
A,B='prathamā','dvitīyā'
PRONOUNS={'saḥ':[(M,S,A)],'sā':[(F,S,A)],'tat':[(N,S,A),(N,S,B)],'tau':[(M,D,A),(M,D,B)],'te':[(M,P,A),(F,D,A),(F,D,B),(N,D,A),(N,D,B)],'tāḥ':[(F,P,A),(F,P,B)],'tān':[(M,P,B)],'tāni':[(N,P,A),(N,P,B)],'tam':[(M,S,B)],'tām':[(F,S,B)]}
def compile_discourse(source):
    words=unicodedata.normalize('NFC',source).split()
    if not any(w in PRONOUNS for w in words):return compile_multiple(source)
    fail={'status':'unsupported','candidates':[]}
    verbs=[(i,w) for i,w in enumerate(words) if w in _VERBS]
    if len(verbs)!=1 or len(words)>12:return fail
    vi,v=verbs[0]; pred,root,num=_VERBS[v]; frame=_FRAMES[pred]; required={r for r,c,m in frame if m}
    if not len(required)<=len(words)-1<=len(frame):return fail
    choices=[]
    for i,w in enumerate(words):
        if i==vi:continue
        readings=[('@pronoun',g,n,c) for g,n,c in PRONOUNS.get(w,[])] if w in PRONOUNS else [(a.lemma,a.liṅga,a.vacana,a.vibhakti) for a in _MORPHOLOGY.analyze(w)]
        choices.append([(r,dict(lemma=l,liṅga=g,vacana=n,vibhakti=c,sense='motion-goal' if pred=='gacchati' and r=='karma' else r,**({'pronoun':w,'position':i} if l=='@pronoun' else {}))) for l,g,n,c in readings for r,k,_ in frame if c==k and (r!='kartā' or n==num)])
    rows={}
    for combo in product(*choices):
        roles=dict(combo)
        if len(roles)!=len(combo) or not required<=roles.keys():continue
        verb=dict(surface=v,predicate=pred,dhātu=root,puruṣa='prathama',vacana=num,lakāra='laṭ',pada='parasmaipada',**({'upasarga':'ā'} if pred=='ānayati' else {}))
        row=dict(base=dict(schema=SCHEMA,verb=verb,roles=roles),address=None,participant=None,modifiers=[])
        rows[canonical(row)]=row
    return dict(status='single' if len(rows)==1 else 'ambiguous' if rows else 'unsupported',candidates=[rows[k] for k in sorted(rows)])

def derive(s,compiler=compile_discourse):
    def fail(status,reason):return dict(status=status,reason=reason,candidates=[])
    lines=s['source'].strip().splitlines(); parsed=[]; seen=set()
    if not 1<=len(lines)<=32:return fail('unsupported','event count')
    for line in lines:
        m=re.fullmatch(rf'({ID}): (.+)\.',line.strip())
        if not m:return fail('unsupported','syntax')
        label,clause=m.groups()
        if label in seen:return fail('unsupported','duplicate label')
        meta=s['metadata'].get(label,{})
        if type(meta) is not dict or not set(meta)<={'links','deadline','guard','mode'}:return fail('unsupported','metadata')
        links=meta.get('links',{}); dl=meta.get('deadline'); guard=meta.get('guard'); mode=meta.get('mode')
        if mode not in (None,'collective','distributive'):return fail('unsupported','mode')
        if type(links) is not dict or any(k not in ROLES or type(v) is not str or not re.fullmatch(rf'{ID}\.{ID}',v) or v.split('.')[0] not in seen or v.split('.')[1] not in ROLES for k,v in links.items()):return fail('unsupported','link')
        if dl is not None and (type(dl) is not str or dl not in s['deadlines']):return fail('unsupported','deadline')
        def leaf(v):
            if type(v) is not dict or len(v)!=1:raise ValueError('guard leaf')
            k,n=next(iter(v.items()))
            if k in ('forall','exists'):
                if type(n) is not dict or set(n)!={'role','fact'} or n['role'] not in ROLES or type(n['fact']) is not str or not re.fullmatch(ID,n['fact']):raise ValueError('quantifier')
                return v
            if type(n) is not str or not re.fullmatch(ID,n) or k not in ('fact','completed','requested') or (k!='fact' and n not in seen):raise ValueError('guard reference')
            return v
        try:guard=normalize_guard(guard,leaf) if guard is not None else None
        except (TypeError,ValueError,RecursionError):return fail('unsupported','guard')
        g=compiler(clause)
        if g['status'] not in ('single','ambiguous'):return fail(g['status'],'grammar: '+label)
        readings=[]
        for row in g['candidates']:
            base=row['base']; pred=PRED.get(base['verb']['dhātu']); roles=base['roles']
            # Preserve all admitted number readings; no implicit quantifier.
            if pred not in s['predicates'] or not set(roles)<=ROLE.keys() or any(h['vacana'] not in ('ekavacana','dvivacana','bahuvacana') for h in roles.values()) or row['address'] or row['participant']:return fail('hold','unmapped grammatical reading: '+label)
            mapped={ROLE[k]:h for k,h in roles.items()}
            if set(mapped)!=set(s['predicates'][pred]) or not set(links)<=mapped.keys():return fail('hold','unmapped role signature: '+label)
            readings.append((row,pred,mapped))
        parsed.append((label,clause,readings,links,dl,guard,mode));seen.add(label)
    if not set(s['metadata'])<=seen:return fail('unsupported','unknown metadata event')
    reg={tuple(ref(a)):a for a in s['entities']}
    rows=[[]]
    for label,clause,readings,links,dl,guard,mode in parsed:
        expanded={}
        for events in rows:
            prior={e['label']:e for e in events}
            for grammar,pred,mapped in readings:
                domains=[]
                for role,h in sorted(mapped.items()):
                    matches=[a for a in s['entities'] if a['kind']==ROLES[role] and a['lemma']==h['lemma']]
                    groups=[]
                    size={'ekavacana':1,'dvivacana':2,'bahuvacana':3}[h['vacana']]
                    for count in range(size, len(matches)+1 if size==3 else size+1):
                        for group in combinations(sorted(matches,key=lambda a:ref(a)),count):
                            if len({a['id'] for a in group})!=count:continue
                            groups.append([ref(a) for a in group])
                            if len(groups)>256:return fail('hold','participant budget')
                    if h['lemma']=='@pronoun':
                        groups=[]
                        for event in events:
                            for oldrole,oldgroup in event['roles'].items():
                                oldh=event['grammar']['base']['roles'][REVERSE[oldrole]]
                                if oldh['liṅga']==h['liṅga'] and oldh['vacana']==h['vacana'] and all(reg[tuple(m)]['kind']==ROLES[role] for m in oldgroup):
                                    if oldgroup not in groups:groups.append(oldgroup)
                    if role in links:
                        p,k=links[role].split('.');target=prior[p]['roles'].get(k);groups=[g for g in groups if g==target]
                    domains.append((role,groups))
                for values in product(*(v for _,v in domains)):
                    def bind(v):
                        k,n=next(iter(v.items()))
                        if k in ('forall','exists'):
                            if n['role'] not in bound:raise ValueError('quantifier role absent')
                            return {k:{'role':n['role'],'fact':n['fact'],'members':bound[n['role']]}}
                        return v if k=='fact' else {k:digest(prior[n])}
                    bound={k:v for (k,_),v in zip(domains,values)}
                    try: g=normalize_guard(guard,bind) if guard is not None else None
                    except ValueError:return fail('unsupported','quantifier role absent')
                    event=dict(label=label,predicate=pred,roles=bound,mode=mode,deadline_name=dl,deadline=s['deadlines'][dl] if dl else None,guard=g,grammar=grammar,source=clause,force='statement_in_text')
                    seq=events+[event];expanded[canonical(seq)]=seq
                    if len(expanded)>256:return fail('hold','candidate budget')
        rows=[expanded[k] for k in sorted(expanded)]
    return dict(status='single' if len(rows)==1 else 'ambiguous' if rows else 'conflict',candidates=rows)

class NativeGraph(Graph):
    def evaluate(self,x):
        s,f,r,n=unpack(x)
        def compile_source():
            try:y,p=lower(s)
            except (ValueError,TypeError,RecursionError) as e:return {'status':'unsupported','reason':str(e),'candidates':[]},[]
            return derive(y),p
        d,p=self.node('discourse_graph',s,compile_source)
        out=self.node('evidence',[d,f,r,n],lambda:review_quantified(d['candidates'],f,r,n))
        return dict(profile=PROFILE,status=d['status'],reason=d.get('reason'),source_derivation=p,candidates=out,authorized=False,executed=False)

def issue(x,session,head,key):
    if type(session) is not str or not session or type(head) is not str or not head:raise ValueError('session/head')
    b=dict(session=session,head=head,input_digest=digest(x),review=NativeGraph().evaluate(x));return dict(body=b,signature=sign(key,b))

def encode(rec,mode):
    if mode=='full':return canonical(rec).encode()
    if mode in ('scl_recipe','json_recipe'):return canonical(dict(profile=PROFILE,body_digest=digest(rec['body']),signature=rec['signature'])).encode()
    raise ValueError('mode')

def receive(wire,mode,x,session,head,pub):
    if type(wire) is not bytes or len(wire)>4_000_000:raise ValueError('wire')
    b=dict(session=session,head=head,input_digest=digest(x),review=NativeGraph().evaluate(x));rec=dict(body=b,signature=strict_json(wire.decode())['signature'])
    if not signature_ok(pub,b,rec['signature']) or encode(rec,mode)!=wire:raise ValueError('replay')
    return rec

def question(x):
    """Complete event-graph choices, not a claim of optimal question wording."""
    s,f,r,n=unpack(x); review=NativeGraph().evaluate(x)
    if review['status']!='ambiguous':return None
    return dict(profile=PROFILE,source=s['source'],premise=digest(s),choices=[dict(choice=digest(c['events']),bindings=[dict(label=e['label'],roles=e['roles'],grammar=e['grammar']) for e in c['events']]) for c in review['candidates']])

def confirm(x,session,choice,key):
    q=question(x)
    if not q or not any(c['choice']==choice for c in q['choices']):raise ValueError('choice')
    b=dict(profile=PROFILE,session=session,question=digest(q),premise=q['premise'],choice=choice)
    return dict(body=b,signature=sign(key,b))

def resume(x,session,answer,anchor,pub):
    out=dict(status='reask',candidate=None,authorized=False,executed=False)
    try:
        q=question(x); b=answer['body']
        if not q or digest(answer)!=anchor or set(answer)!={'body','signature'} or set(b)!={'profile','session','question','premise','choice'} or b['profile']!=PROFILE or b['session']!=session or b['question']!=digest(q) or b['premise']!=q['premise'] or not signature_ok(pub,b,answer['signature']):return out
        rows=[c for c in NativeGraph().evaluate(x)['candidates'] if digest(c['events'])==b['choice']]
        if len(rows)==1:return dict(out,status='confirmed_review',candidate=rows[0])
    except (ValueError,TypeError,KeyError,AttributeError):pass
    return out
