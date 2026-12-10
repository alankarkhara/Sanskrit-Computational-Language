"""Independent finite relational source parser; no imports of SCL grammar or gold.
Closed declared dialect: nominal a_m/a_n/ā_f, nom/acc/dat, third-person
present give/read/go and prepared a-final active stems, pronouns, implicit
actors, adjective agreement, explicit event links/mode and simple receipt guards.
Nonfinite constructions, other cases, lexical collisions and nested guard syntax
are not admitted by this comparator. Unsupported is not an empty candidate set.
"""
import re,itertools,json,unicodedata

def canonical(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)
ROLE={'kartā':'actor','karma':'object','sampradāna':'recipient'}
CASE={'prathamā':'nom','dvitīyā':'acc','caturthī':'dat'}
KIND={'actor':'person','recipient':'person','object':'object'}
GENDERS={'a_m':'m','a_n':'n','ā_f':'f'}
ENDINGS={'a_m':{'nom':('aḥ','au','āḥ'),'acc':('am','au','ān'),'dat':('āya','ābhyām','ebhyaḥ')},'a_n':{'nom':('am','e','āni'),'acc':('am','e','āni'),'dat':('āya','ābhyām','ebhyaḥ')},'ā_f':{'nom':('ā','e','āḥ'),'acc':('ām','e','āḥ'),'dat':('āyai','ābhyām','ābhyaḥ')}}
PRONOUNS={'saḥ':[('m',1,'nom')],'sā':[('f',1,'nom')],'tat':[('n',1,'nom'),('n',1,'acc')],'tau':[('m',2,'nom'),('m',2,'acc')],'te':[('m',3,'nom'),('f',2,'nom'),('f',2,'acc'),('n',2,'nom'),('n',2,'acc')],'tāḥ':[('f',3,'nom'),('f',3,'acc')],'tān':[('m',3,'acc')],'tāni':[('n',3,'nom'),('n',3,'acc')],'tam':[('m',1,'acc')],'tām':[('f',1,'acc')]}

def paradigm(lemma,cls):
    if cls not in ENDINGS or not lemma.endswith('ā' if cls=='ā_f' else 'a'):raise ValueError('unsupported nominal class')
    for case,ends in ENDINGS[cls].items():
        for number,suffix in enumerate(ends,1):yield lemma[:-1]+suffix,(lemma,GENDERS[cls],number,case)

def inventory(x):
    nouns={'rāma':'a_m','sītā':'ā_f','pustaka':'a_n'}; spec=x.get('lexicon',{})
    for lemma,cls in spec.get('nouns',{}).items():
        if lemma in nouns and nouns[lemma]!=cls:raise ValueError('lexical override')
        nouns[lemma]=cls
    nom={}; adj={}; verbs={}
    for lemma,cls in nouns.items():
        for w,h in paradigm(lemma,cls):nom.setdefault(w,[]).append(h)
    for w,features in PRONOUNS.items():nom.setdefault(w,[]).extend((None,*f) for f in features)
    for a in ['nava',*spec.get('adjectives',[])]:
        if not a.endswith('a'):raise ValueError('adjective declaration')
        for lemma,cls in ((a,'a_m'),(a,'a_n'),(a[:-1]+'ā','ā_f')):
            for w,(_,g,n,c) in paradigm(lemma,cls):adj.setdefault(w,[]).append((a,g,n,c))
    frames={'give':{'actor':'nom','object':'acc','recipient':'dat'},'read':{'actor':'nom','object':'acc'},'go':{'actor':'nom'}}
    for pred,surfaces in [('give',['dadāti']),('read',['paṭhati','paṭhataḥ','paṭhanti']),('go',['gacchati','gacchataḥ','gacchanti'])]:
        for n,w in enumerate(surfaces,1):verbs.setdefault(w,[]).append((pred,n,frames[pred]))
    for v in spec.get('verbs',[]):
        if not set(v['roles'])<=ROLE.keys() or not set(v['roles'].values())<=CASE.keys():raise ValueError('independent predicate signature')
        stem=v['stems'].get('active',{}).get('present')
        if not isinstance(stem,str) or not stem.endswith('a'):raise ValueError('independent prepared stem')
        frame={ROLE[k]:CASE[c] for k,c in v['roles'].items()}
        for n,suffix in enumerate(('ti','taḥ','nti'),1):verbs.setdefault(stem+suffix,[]).append((v['predicate'],n,frame))
    return nom,adj,verbs

def parse_clause(body,x,inv):
    nom,adj,verbs=inv; words=unicodedata.normalize('NFC',body).split(); found=[(i,v) for i,w in enumerate(words) for v in verbs.get(w,[])]
    if len(found)!=1 or len(words)>12:raise ValueError('predicate unavailable or ambiguous lexical declaration')
    vi,(pred,num,frame)=found[0]
    if set(x['predicates'].get(pred,[]))!=set(frame):raise ValueError('predicate registry')
    options=[]
    for i,w in enumerate(words):
        if i==vi:continue
        vals=[('role',r,h) for h in nom.get(w,[]) for r,c in frame.items() if h[3]==c and (r!='actor' or h[2]==num)]
        vals += [('modifier',i,h) for h in adj.get(w,[])]
        if not vals:raise ValueError('independent unsupported surface: '+w)
        options.append(vals)
    budget=1
    for a in options:budget*=len(a)
    if budget>65536:raise ValueError('independent search budget')
    results=[]
    for combo in itertools.product(*options):
        roles={r:h for t,r,h in combo if t=='role'}; mods=[(i,h) for t,i,h in combo if t=='modifier']
        if len(roles)!=sum(t=='role' for t,_,_ in combo) or not set(frame)-{'actor'}<=roles.keys():continue
        if len(mods)>3:raise ValueError('modifier budget')
        heads=[roles] if 'actor' in roles else [dict(roles,actor=(None,g,num,'nom')) for g in 'mfn']
        for heads0 in heads:
            choices=[]
            for i,h in mods:
                a,g,n,c=h
                choices.append([dict(position=i,lemma=a,target=r) for r,nh in heads0.items() if nh[1:]==(g,n,c)])
            for attachments in itertools.product(*choices):results.append((pred,heads0,list(attachments)))
    return results

def solve(x):
    entities=x['entities']; inv=inventory(x); rows=[([],[])]; seen=set()
    if type(x.get('metadata',{})) is not dict:raise ValueError('metadata')
    for line in x['source'].strip().splitlines():
        m=re.fullmatch(r'([a-z][a-z0-9_]*): (.+)\.',line.strip())
        if not m:raise ValueError('independent syntax')
        label,body=m.groups(); guard=None; deadline=None
        if label in seen or len(seen)>=32:raise ValueError('label budget')
        m=re.fullmatch(r'(.+) yāvat ([a-z][a-z0-9_]*)',body)
        if m:body,deadline=m.groups()
        m=re.fullmatch(r'yadā ([a-z][a-z0-9_]*) (sampanna|prārthita) tadā (.+)',body)
        if m:
            prior,kind,body=m.groups();guard={'completed' if kind=='sampanna' else 'requested':prior}
        m=re.fullmatch(r'yadi ([a-z][a-z0-9_]*) tarhi (.+)',body)
        if m:fact,body=m.groups();guard={'fact':fact}
        meta=x.get('metadata',{}).get(label,{})
        if type(meta) is not dict or not set(meta)<={'links','mode','deadline','guard'}:raise ValueError('metadata unsupported')
        for k,src in [('guard',guard),('deadline',deadline)]:
            if k in meta and src is not None and src!=meta[k]:raise ValueError('source/metadata conflict')
        guard=guard if guard is not None else meta.get('guard');deadline=deadline if deadline is not None else meta.get('deadline'); mode=meta.get('mode');links=meta.get('links',{})
        if guard is not None:
            if type(guard) is not dict or len(guard)!=1:raise ValueError('guard unsupported')
            k,v=next(iter(guard.items()))
            if k not in ('fact','completed','requested') or type(v) is not str or (k!='fact' and v not in seen):raise ValueError('guard unsupported')
        if deadline is not None and deadline not in x['deadlines']:raise ValueError('deadline')
        if mode not in (None,'collective','distributive') or type(links) is not dict:raise ValueError('mode/links')
        readings=parse_clause(body,x,inv);expanded={}
        for seq,prior_features in rows:
            for pred,heads,mods in readings:
                if not set(links)<=heads.keys():raise ValueError('link role')
                domains=[]
                for role,(lemma,gender,number,case) in sorted(heads.items()):
                    kind=KIND[role];groups=[]
                    if lemma is not None:
                        members=sorted({(e['id'],e['version']) for e in entities if e['lemma']==lemma and e['kind']==kind})
                        for size in range(number,len(members)+1 if number==3 else number+1):
                            for group in itertools.combinations(members,size):
                                if len({v[0] for v in group})==size:groups.append([list(v) for v in group])
                    else:
                        for old,features in zip(seq,prior_features):
                            for oldrole,g in old['roles'].items():
                                if features[oldrole][1:3]==(gender,number) and KIND[oldrole]==kind and g not in groups:groups.append(g)
                    if role in links:
                        if type(links[role]) is not str or links[role].count('.')!=1:raise ValueError('link syntax')
                        l,k=links[role].split('.')
                        target=next((e['roles'].get(k) for e in seq if e['label']==l),None)
                        if l not in seen:raise ValueError('forward link')
                        groups=[g for g in groups if g==target]
                    domains.append((role,groups))
                for vals in itertools.product(*(v for _,v in domains)):
                    e=dict(label=label,predicate=pred,roles={k:v for (k,_),v in zip(domains,vals)},guard=guard,deadline_name=deadline,mode=mode,modifiers=sorted(mods,key=lambda m:m['position']))
                    result=seq+[e]; fs=prior_features+[heads];expanded[canonical([result,fs])]=(result,fs)
                    if len(expanded)>256:raise ValueError('candidate budget')
        rows=list(expanded.values());seen.add(label)
    if not seen or not set(x.get('metadata',{}))<=seen:raise ValueError('event scope')
    return [json.loads(k) for k in sorted({canonical(seq) for seq,_ in rows})]
