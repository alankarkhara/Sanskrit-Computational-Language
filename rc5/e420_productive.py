"""P5.10: explicit productive lexical declarations, review only.
No root/stem discovery or lexical attestation. Old profiles untouched.
"""
from rc5.e419_subordinate import (Graph, unpack, lower, review_subordinates, compile_subordinate,
    digest, canonical, sign, signature_ok, strict_json, ID, ROLES, ROLE, REVERSE, PRED,
    normalize_guard, ref, PRONOUNS, SCHEMA, embedded_options)
from grammar.clause_roles_rc4 import _VERBS, _FRAMES, NOUNS
from grammar.nominal_productive_rc4 import generate_nominal, nominal_analyses, _lexicon
from grammar.verb_inflection_matrix_rc4 import compile_registry
from grammar.nonfinite_stems_rc4 import attach_affix
from morphology.engine import CASES, NUMBERS
from itertools import product, combinations
from copy import deepcopy
import re, unicodedata
PROFILE='P5.10'

class Lexicon:
    def __init__(self, spec):
        if type(spec) is not dict or set(spec)!={'nouns','adjectives','verbs'}:raise ValueError('lexicon contract')
        if type(spec['nouns']) is not dict:raise ValueError('noun declarations')
        _lexicon(spec['nouns']); self.nouns={unicodedata.normalize('NFC',k):v for k,v in spec['nouns'].items()}
        self.new_nouns=set(self.nouns)-set(NOUNS)
        self.adj={};self.verbs={};self.nonfinite={};self.inventory=[]
        if type(spec['adjectives']) is not list or len(spec['adjectives'])>16:raise ValueError('adjective budget')
        for a in spec['adjectives']:
            if type(a) is not str or not a.endswith('a') or a in ('nava',) or not a[:-1]:raise ValueError('adjective stem')
            for lemma,par in ((a,'a_m'),(a,'a_n'),(a[:-1]+'ā','ā_f')):
                for c,n in product(CASES,NUMBERS):
                    if c=='sambodhana':continue
                    g=generate_nominal(lemma,c,n,{lemma:par})
                    self.adj.setdefault(g['surface'],[]).append((a,g['liṅga'],c,n))
        if type(spec['verbs']) is not list or len(spec['verbs'])>16:raise ValueError('verb budget')
        roots=set();preds=set()
        for v in spec['verbs']:
            if type(v) is not dict or set(v)!={'root','predicate','stems','roles','nonfinite'}:raise ValueError('verb contract')
            root,pred=v['root'],v['predicate']; roles=v['roles']
            if root in roots or root in PRED or root in {v[1] for v in _VERBS.values()} or pred in preds or pred in PRED.values() or not re.fullmatch(ID,pred):raise ValueError('duplicate or inherited predicate')
            roots.add(root);preds.add(pred)
            if type(roles) is not dict or 'kartā' not in roles or not set(roles)<=ROLE.keys() or any(c not in CASES or c=='sambodhana' for c in roles.values()) or roles['kartā']!='prathamā':raise ValueError('role signature')
            rows=compile_registry({'schema':'scl.inflection-input.rc4/1','verbs':[{'root':root,'stems':v['stems']}]})
            self.inventory.extend(rows)
            for r in rows:
                if r['system']=='laṭ' and r['voice']=='active' and r['puruṣa']=='prathama':self.verbs.setdefault(r['surface'],[]).append((r,pred,roles))
            if type(v['nonfinite']) is not dict or not set(v['nonfinite'])<={'tumun','ktvā'}:raise ValueError('nonfinite declaration')
            if v['nonfinite'] and roles!={'kartā':'prathamā','karma':'dvitīyā'}:raise ValueError('nonfinite role frame')
            for affix,base in v['nonfinite'].items():
                g=attach_affix(affix,base); self.nonfinite.setdefault(g['surface'],[]).append((g,pred))

    def compile(self, source):
        fail=dict(status='unsupported',candidates=[])
        if type(source) is not str or len(source)>512:return fail
        words=unicodedata.normalize('NFC',source).split()
        if not 1<=len(words)<=12:return fail
        # Legacy compiler retained for its own vocabulary; productive path also
        # considers declared lexical collisions instead of preferring a new entry.
        old=compile_subordinate(source)
        rows={canonical(c):c for c in old['candidates']}
        def readings(w,i):
            if w in PRONOUNS:return [dict(lemma='@pronoun',liṅga=g,vacana=n,vibhakti=c,pronoun=w,position=i) for g,n,c in PRONOUNS[w]]
            try:return [{k:a[k] for k in ('lemma','liṅga','vacana','vibhakti')} for a in nominal_analyses(w,self.nouns)]
            except ValueError:return []
        def finite(w):
            out=[(v,p,frame,set(frame)) for v,p,frame in self.verbs.get(w,[])]
            if w in _VERBS:
                p,r,n=_VERBS[w];out.append((dict(surface=w,dhātu=r,vacana=n,puruṣa='prathama',lakāra='laṭ',pada='parasmaipada',predicate=p,**({'upasarga':'ā'} if p=='ānayati' else {})),PRED.get(r),{role:c for role,c,req in _FRAMES[p]},{role for role,c,req in _FRAMES[p] if req}))
            return out
        # Only activate new grammar on a declared form or a newly declared noun.
        touched=any(w in self.adj or w in self.verbs or w in self.nonfinite or any(a['lemma'] in self.new_nouns for a in readings(w,i)) for i,w in enumerate(words))
        if not touched:return old
        # If an inherited adjective or nonfinite construction occurs in a new
        # lexical context, hold rather than silently erase a possible reading.
        from rc5.e49_grammar import ADJECTIVE_FORMS
        from rc5.e419_subordinate import FRAMES
        if old['status']=='hold' or any(w in FRAMES or w in ('saha','vinā') or ',' in w for w in words):return dict(fail,status='hold',reason='mixed legacy lexical construction')
        for vi,w in enumerate(words):
            for v,pred,frame,required in finite(w):
                if pred is None:continue
                options=[]
                for i,t in enumerate(words):
                    if i==vi:continue
                    opts=[('role',r,dict(h,sense='motion-goal' if pred=='go' and r=='karma' else r)) for h in readings(t,i) for r,c in frame.items() if h['vibhakti']==c and (r!='kartā' or h['vacana']==v['vacana'])]
                    opts += [('mod',i,(a,g,c,n)) for a,g,c,n in self.adj.get(t,[])]
                    opts += [('mod',i,('nava',g,c,n)) for g,c,n in ADJECTIVE_FORMS.get(t,[])]
                    options.append(opts)
                budget=1
                for opts in options:budget*=len(opts)
                if budget>65536:return dict(fail,status='hold',reason='search budget')
                for combo in product(*options):
                    heads={r:h for typ,r,h in combo if typ=='role'}
                    if len(heads)!=sum(typ=='role' for typ,r,h in combo) or not (required-{'kartā'})<=heads.keys():continue
                    mods=[(i,h) for typ,i,h in combo if typ=='mod']
                    if len(mods)>3:return dict(fail,status='hold',reason='modifier budget')
                    headsets=[heads] if 'kartā' in heads else [dict(heads,kartā=dict(lemma='@pronoun',liṅga=g,vacana=v['vacana'],vibhakti='prathamā',sense='kartā',implicit=True)) for g in ('puṃliṅga','strīliṅga','napuṃsakaliṅga')]
                    for hs in headsets:
                        targets=[[dict(position=i,surface=words[i],lemma=a,target='role:'+r,gender=g,case=c,number=n) for r,h in hs.items() if (h['liṅga'],h['vibhakti'],h['vacana'])==(g,c,n)] for i,(a,g,c,n) in mods]
                        for ms in product(*targets):
                            verb={k:v[k] for k in ('surface','dhātu','vacana','puruṣa','lakāra','pada')};verb['predicate']=v.get('predicate',w)
                            if 'upasarga' in v:verb['upasarga']=v['upasarga']
                            row=dict(base=dict(schema=SCHEMA,verb=verb,roles=hs),address=None,participant=None,modifiers=list(ms))
                            if pred!=PRED.get(v['dhātu']):row['registered_predicate']=pred
                            rows[canonical(row)]=row
                            if len(rows)>256:return dict(fail,status='hold',reason='candidate budget')
        # Bounded productive nonfinite: explicit object immediately before
        # nonfinite, followed by inherited singular motion verb. All object
        # readings retained; the existing embedded binder handles identity.
        for i,w in enumerate(words):
            if w not in self.nonfinite or i<1 or i!=len(words)-2 or words[-1]!='gacchati':continue
            matrix=' '.join(words[:i-1]+words[i+1:]); base=self.compile(matrix)
            if base['status']=='hold':return base
            for g,pred in self.nonfinite[w]:
                for obj in readings(words[i-1],i-1):
                    if obj['vibhakti']!='dvitīyā' or obj['vacana']!='ekavacana' or obj['lemma']=='@pronoun':continue
                    for c in base['candidates']:
                        if set(c['base']['roles'])!={'kartā'} or c.get('address') or c.get('participant'):continue
                        c=deepcopy(c);c['subordinate']=dict(predicate=pred,relation='purpose_in_text' if g['affix']=='tumun' else 'prior_action_in_text',lemma=obj['lemma'],object_surface=words[i-1],nonfinite=w,matrix_source=matrix,object_position=i-1,nonfinite_position=i,actor_control='shared_matrix_actor',derivation=g)
                        rows[canonical(c)]=c
                        if len(rows)>256:return dict(fail,status='hold',reason='candidate budget')
        return dict(status='single' if len(rows)==1 else 'ambiguous' if rows else 'unsupported',candidates=[rows[k] for k in sorted(rows)])

# Adapted E4.19 event join; kept separate to preserve prior archive bytes.
def derive_productive(s,compiler):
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
            base=row['base']; pred=row.get('registered_predicate',PRED.get(base['verb']['dhātu'])); roles=base['roles']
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


class ProductiveGraph(Graph):
    def evaluate(self,x):
        y=deepcopy(x); spec=y.pop('lexicon'); s,f,r,n=unpack(y);s['lexicon']=spec
        def build():
            try:
                lex=Lexicon(spec); z,p=lower(s);return derive_productive(z,lex.compile),p
            except (ValueError,TypeError,KeyError,RecursionError) as e:return dict(status='unsupported',reason=str(e),candidates=[]),[]
        d,p=self.node('productive_discourse',s,build)
        out=self.node('evidence',[d,f,r,n],lambda:review_subordinates(d['candidates'],f,r,n))
        return dict(profile=PROFILE,status=d['status'],reason=d.get('reason'),source_derivation=p,candidates=out,authorized=False,executed=False)

def issue(x,session,head,key):
    if not isinstance(session,str) or not session or not isinstance(head,str) or not head:raise ValueError('session/head')
    b=dict(session=session,head=head,input_digest=digest(x),review=ProductiveGraph().evaluate(x))
    return dict(body=b,signature=sign(key,b))
def encode(rec,mode):
    if mode=='full':return canonical(rec).encode()
    if mode in ('scl_recipe','json_recipe'):return canonical(dict(profile=PROFILE,body_digest=digest(rec['body']),signature=rec['signature'])).encode()
    raise ValueError('mode')
def receive(wire,mode,x,session,head,pub):
    if type(wire) is not bytes or len(wire)>4_000_000:raise ValueError('wire')
    b=dict(session=session,head=head,input_digest=digest(x),review=ProductiveGraph().evaluate(x));rec=dict(body=b,signature=strict_json(wire.decode())['signature'])
    if not signature_ok(pub,b,rec['signature']) or encode(rec,mode)!=wire:raise ValueError('replay')
    return rec
