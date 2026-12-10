"""P5.9: bounded subordinate-action bindings within the discourse graph.
Review only. Textual priority is not a verified completion receipt.
"""
from rc5.e418_implicit import *
from rc5.e416_discourse import _MORPHOLOGY
PROFILE='P5.9'
# Explicit controlled suffix frames; no unrestricted nonfinite parser.
FRAMES={
    'paṭhitum': ('read','purpose_in_text','pustaka','pustakam'),
    'paṭhituṃ': ('read','purpose_in_text','pustaka','pustakam'),
    'paṭhitvā': ('read','prior_action_in_text','pustaka','pustakam'),
    'paśyan': ('see','relation_needs_clarification','hari','harim'),
}

def compile_subordinate(source):
    words=unicodedata.normalize('NFC',source).split()
    indices=[i for i,w in enumerate(words) if w in FRAMES]
    if not indices:return compile_implicit(source)
    fail=dict(status='unsupported',candidates=[])
    # Only object + nonfinite + singular third-person motion predicate.
    # Restrict the matrix to optional explicit/implicit actor and its modifiers.
    if len(indices)!=1 or len(words)>12:return fail
    i=indices[0]
    if i<1 or i!=len(words)-2 or words[-1]!='gacchati':return fail
    pred,relation,lemma,surface=FRAMES[words[i]]
    obj=words[i-1]
    if obj not in (surface,'tat' if lemma=='pustaka' else 'tam'):return fail
    matrix=' '.join(words[:i-1]+words[i+1:])
    r=compile_implicit(matrix)
    if r['status'] not in ('single','ambiguous'):return r
    rows=[]
    for c in r['candidates']:
        if set(c['base']['roles'])!={'kartā'} or c.get('address') or c.get('participant'):return fail
        if words[i]=='paśyan' and c['base']['roles']['kartā']['liṅga']!='puṃliṅga':continue
        c=deepcopy(c)
        c['subordinate']=dict(predicate=pred,relation=relation,lemma=lemma,object_surface=obj,nonfinite=words[i],matrix_source=matrix,object_position=i-1,nonfinite_position=i,actor_control='shared_matrix_actor')
        rows.append(c)
    return dict(status='single' if len(rows)==1 else 'ambiguous' if rows else 'conflict',candidates=rows)

def embedded_options(desc,events,reg):
    """Closed discourse only for pronouns; explicit nouns use declared registry."""
    lemma=desc['lemma']; obj=desc['object_surface']; groups=[]
    if obj in ('tat','tam'):
        for event in events:
            for role,group in event['roles'].items():
                head=event['grammar']['base']['roles'][REVERSE[role]]
                if head['liṅga']!= (N if obj=='tat' else M):continue
                if head['vacana']!=S or len(group)!=1:continue
                if all(reg[tuple(m)]['kind']=='object' and reg[tuple(m)]['lemma']==lemma for m in group):
                    groups.append(group)
            # Nonfinite object is also available to later subordinate pronouns.
            for sub in event.get('subordinate_actions',[]):
                group=sub['roles']['object']
                if sub['lemma']==lemma:groups.append(group)
    else:
        groups=[[ref(a)] for a in reg.values() if a['kind']=='object' and a['lemma']==lemma]
    return [v for k,v in sorted({canonical(g):g for g in groups}.items())]

def derive(s,compiler=compile_subordinate):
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
                    desc=grammar.get('subordinate')
                    if desc and desc['predicate'] not in s['predicates']:return fail('hold','unregistered subordinate predicate')
                    if desc and set(s['predicates'][desc['predicate']])!={'actor','object'}:return fail('hold','subordinate role signature')
                    for group in embedded_options(desc,events,reg) if desc else [None]:
                        e=deepcopy(event)
                        if desc:
                            e['subordinate_actions']=[dict(label=label+'.sub1',predicate=desc['predicate'],relation=desc['relation'],lemma=desc['lemma'],roles={'actor':bound['actor'],'object':group},force='nonfinite_in_text',source=desc['object_surface']+' '+desc['nonfinite'])]
                        seq=events+[e];expanded[canonical(seq)]=seq
                        if len(expanded)>256:return fail('hold','candidate budget')
        rows=[expanded[k] for k in sorted(expanded)]
    return dict(status='single' if len(rows)==1 else 'ambiguous' if rows else 'conflict',candidates=rows)


def review_subordinates(rows,facts,receipts,now):
    out=review_quantified(rows,facts,receipts,now)
    for row in out:
        for e,r in zip(row['events'],row['reviews']):
            for sub in e.get('subordinate_actions',[]):
                sid=digest({'event':digest(e),'subordinate':sub}); evidence=receipts.get(sid,{})
                # Purpose is not completion or authorization. Prior action requires
                # separate evidence in this controlled review policy.
                sr=dict(subordinate_digest=sid,relation=sub['relation'],completed=evidence.get('completed'),authorized=False,executed=False)
                r.setdefault('subordinate_reviews',[]).append(sr)
                if sub['relation']=='prior_action_in_text' and evidence.get('completed') is not True:
                    r['blockers'].append('subordinate_completion_unverified' if evidence.get('completed') is None else 'subordinate_not_completed')
                if sub['relation']=='relation_needs_clarification':r['blockers'].append('subordinate_relation_unresolved')
            if r['blockers'] and r['disposition']!='denied':r['disposition']='hold'
    return out

class SubordinateGraph(Graph):
    def evaluate(self,x):
        s,f,r,n=unpack(x)
        def build():
            try:y,p=lower(s)
            except (ValueError,TypeError,RecursionError) as e:return dict(status='unsupported',reason=str(e),candidates=[]),[]
            return derive(y),p
        d,p=self.node('subordinate_discourse',s,build)
        out=self.node('evidence',[d,f,r,n],lambda:review_subordinates(d['candidates'],f,r,n))
        return dict(profile=PROFILE,status=d['status'],reason=d.get('reason'),source_derivation=p,candidates=out,authorized=False,executed=False)

def features(events):
    out={}
    for e in events:
        for role,group in e['roles'].items():out[e['label']+'.role.'+role]=group
        for m in e['grammar']['modifiers']:out[e['label']+'.modifier.'+str(m['position'])]=m['target']
        for sub in e.get('subordinate_actions',[]):
            for role,group in sub['roles'].items():out[sub['label']+'.role.'+role]=group
    return out

def plan(x,selected=()):
    """Exact minimax unit-question tree over role/attachment fields, up to 16 candidates."""
    s,_,_,_=unpack(x);r=SubordinateGraph().evaluate(x)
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
        if q['status']=='confirmed_candidate':q['candidate']=next(c for c in SubordinateGraph().evaluate(x)['candidates'] if digest(c['events'])==q['remaining'][0])
        return q
    except (ValueError,KeyError,TypeError,AttributeError,StopIteration):return fail

# Bind the new profile, not the inherited P5.6 replay implementation.
def issue(x,session,head,key):
    if not isinstance(session,str) or not session or not isinstance(head,str) or not head:raise ValueError('session/head')
    b=dict(session=session,head=head,input_digest=digest(x),review=SubordinateGraph().evaluate(x))
    return dict(body=b,signature=sign(key,b))
def encode(rec,mode):
    if mode=='full':return canonical(rec).encode()
    if mode in ('scl_recipe','json_recipe'):return canonical(dict(profile=PROFILE,body_digest=digest(rec['body']),signature=rec['signature'])).encode()
    raise ValueError('mode')
def receive(wire,mode,x,session,head,pub):
    if type(wire) is not bytes or len(wire)>4_000_000:raise ValueError('wire')
    b=dict(session=session,head=head,input_digest=digest(x),review=SubordinateGraph().evaluate(x));rec=dict(body=b,signature=strict_json(wire.decode())['signature'])
    if not signature_ok(pub,b,rec['signature']) or encode(rec,mode)!=wire:raise ValueError('replay')
    return rec
