"""Finite declarative English-to-native adapter for productive discourse.
Uses provisioned lexical identities; no independent natural-language oracle.
Only completely matched statements are lowered. Never silently guess an actor.
"""
import re
from copy import deepcopy
from grammar.nominal_productive_rc4 import generate_nominal
from rc5.e436_semantics import digest
from rc5.e46_certificate import digest as event_digest
from rc5.e440_review import review
from rc5.e412_events import ROLES

ID=r'[A-Za-z_][A-Za-z_0-9]{0,31}'
# English lexical templates to the already implemented native predicates.
# A native predicate is used only when it is registered in the trusted context.
V={'gives':('give','dadāti'),'reads':('read','paṭhati'),'writes':('write','likhati'),'goes':('go','gacchati'),'composes':('compose','racayati')}
PRONOUN={'he':('saḥ','tam'),'she':('sā','tām'),'it':('tat','tat')}
CASE={'actor':'prathamā','object':'dvitīyā','recipient':'caturthī'}

class Decline(ValueError):pass

def req(ok,why):
    if not ok:raise Decline(why)

def nominal(text,role,ctx):
    adj=None
    text=text.removeprefix('the ')
    if text.startswith('new '):adj='nava';text=text[4:]
    if text.casefold() in PRONOUN:
        req(role!='recipient','recipient pronoun is outside the template')
        pr=text.casefold();req(adj is None,'pronoun adjective outside template')
        return PRONOUN[pr][role=='object'],dict(pronoun=pr),None
    kind=ROLES[role];rows=[e for e in ctx['entities'] if e['kind']==kind and (e['name'].casefold()==text.casefold() or e['id']==text)]
    req(rows,'unregistered name '+text);lemmas={e['lemma'] for e in rows};req(len(lemmas)==1,'ambiguous lexical alias')
    lemma=next(iter(lemmas));g=generate_nominal(lemma,CASE[role],'ekavacana',ctx['lexicon']['nouns']);surface=g['surface']
    if adj:
        a='navā' if g['liṅga']=='strīliṅga' else 'nava';cls={'strīliṅga':'ā_f','puṃliṅga':'a_m','napuṃsakaliṅga':'a_n'}[g['liṅga']]
        modifier=generate_nominal(a,CASE[role],'ekavacana',{a:cls})['surface']
    else:modifier=None
    return surface,dict(allowed={tuple((e['id'],e['version'])) for e in rows}),modifier

def lower(source,ctx):
    """Return source-generated native input, English bindings and scope trace.
    Return None on syntax outside this explicitly bounded grammar.
    """
    if not source.strip().endswith('.') or len(source)>4096:return None
    clauses=re.split(r'\.\s+',source.strip()[:-1]);
    if not 1<=len(clauses)<=8:return None
    lines=[];expect=[];predicates=deepcopy(ctx.get('predicates',{}));metadata={}
    try:
        for i,clause in enumerate(clauses):
            lab=f'step{i+1}';after=[];original=clause
            if clause.lower().startswith('then '):
                req(i>0,'then has no antecedent');after=[f'step{i}'];clause=clause[5:]
            sub=None;actor=None;obj=None;rec=None;guard=None
            # A one-clause conditional, or explicit local-only scope in paragraphs.
            cm=re.fullmatch(rf'If ({ID}) is (true|false)( for this step only)?, (.+)',clause,re.I)
            if cm:
                req(len(clauses)==1 or cm[3] is not None,'condition scope requires clarification')
                guard={'fact':cm[1]};guard=guard if cm[2].lower()=='true' else {'not':guard};clause=cm[4]
            m=re.fullmatch(rf'After reading ((?:the )?{ID}), ({ID}) goes',clause,re.I)
            n=re.fullmatch(rf'({ID}) goes to read ((?:the )?{ID})',clause,re.I)
            if m or n:
                actor,obj=(m[2],m[1]) if m else (n[1],n[2]);v='goes';sub='prior_action_in_text' if m else 'purpose_in_text'
            else:
                m=re.fullmatch(rf'({ID}) (gives|reads|writes|composes|goes)(?: ((?:the )?(?:new )?{ID}))?(?: to ({ID}))?',clause,re.I)
                implicit=re.fullmatch(rf'(reads|writes|composes|goes)(?: ((?:the )?(?:new )?{ID}))?',clause,re.I) if after else None
                if m:actor,v,obj,rec=m.groups()
                elif implicit:v,obj=implicit.groups()
                else:return None
                v=v.lower()
            pred,verb=V[v];role_names=['actor']+(['object'] if obj and not sub else [])+(['recipient'] if rec else [])
            required={'give':{'actor','object','recipient'},'read':{'actor','object'},'write':{'actor','object'},'compose':{'actor','object'},'go':{'actor'}}[pred]
            req(set(role_names)==required,'predicate frame mismatch')
            if pred in predicates:req(set(predicates[pred])==required,'predicate signature conflict')
            predicates[pred]=role_names
            words=[];bindings={};mods={};sub_binding=None
            for role,text in [('actor',actor),('object',obj if not sub else None),('recipient',rec)]:
                if text is None:continue
                w,b,a=nominal(text,role,ctx);bindings[role]=b
                if a:mods[role]=a;words.append(a)
                words.append(w)
            if sub:
                if 'read' in predicates:req(set(predicates['read'])=={'actor','object'},'subordinate predicate signature')
                predicates['read']=['actor','object'];w,b,a=nominal(obj,'object',ctx);req(a is None,'subordinate adjective outside template');sub_binding=b;words.extend([w,'paṭhitvā' if m else 'paṭhitum'])
            words.append(verb);body=' '.join(words)
            if guard:
                fact=guard.get('fact');cond=fact if fact else 'na '+guard['not']['fact'];body='yadi '+cond+' tarhi '+body
            lines.append(f'{lab}: {body}.');expect.append(dict(label=lab,predicate=pred,bindings=bindings,modifiers=mods,subordinate=sub,sub_binding=sub_binding,guard=guard,after=after,original=original))
    except (Decline,ValueError,KeyError,TypeError):return None
    x=dict(source='\n'.join(lines),entities=deepcopy(ctx['entities']),predicates=predicates,lexicon=deepcopy(ctx['lexicon']),metadata=metadata,deadlines={},facts=deepcopy(ctx.get('facts',{})),member_facts=deepcopy(ctx.get('member_facts',{})),receipts={},now=ctx.get('now'))
    return x,expect

def derive(source,ctx):
    pair=lower(source,ctx)
    if pair is None:return None
    x,expected=pair
    # English pronouns denote a declared discourse relation, not Sanskrit
    # grammatical gender in general. A mismatching registry could cause
    # silent candidate loss, so decline this bounded aligned-lexicon route.
    used={b['pronoun'] for w in expected for b in list(w['bindings'].values())+([w['sub_binding']] if w['sub_binding'] else []) if 'pronoun' in b}
    genders={'he':'puṃliṅga','she':'strīliṅga','it':'napuṃsakaliṅga'}
    for entity in ctx['entities']:
        if entity['pronoun'] in used:
            actual=generate_nominal(entity['lemma'],'prathamā','ekavacana',ctx['lexicon']['nouns'])['liṅga']
            if actual!=genders[entity['pronoun']]:return dict(status='hold',reason='English pronoun and declared native lexical class do not align',candidates=[],native_source=x['source'])
    r=review(x);rows=[];reg={tuple((e['id'],e['version'])):e for e in ctx['entities']}
    if not r['candidates']:return dict(status=r['status'],reason=r.get('reason'),candidates=[],native_source=x['source'])
    def matches(b,group):
        if 'allowed' in b:return all(tuple(z) in b['allowed'] for z in group)
        return all(reg[tuple(z)]['pronoun']==b['pronoun'] for z in group)
    for c in r['candidates']:
        events=c['events'];ok=True
        for e,w in zip(events,expected):
            if e['predicate']!=w['predicate'] or any(not matches(b,e['roles'][k]) for k,b in w['bindings'].items()):ok=False;break
            roles={m['target'] for m in e['grammar']['modifiers']};wanted={'role:'+{'actor':'kartā','object':'karma','recipient':'sampradāna'}[k] for k in w['modifiers']}
            if roles!=wanted:ok=False;break
            if w['subordinate']:
                sub=e.get('subordinate_actions',[])
                if len(sub)!=1 or sub[0]['relation']!=w['subordinate'] or not matches(w['sub_binding'],sub[0]['roles']['object']):ok=False;break
        if not ok:continue
        # Bind receipts to exact English source and complete native graph.
        keys={e['label']:digest(dict(profile='RC5-E4.44-template',source=source,events=events,label=e['label'])) for e in events}
        evidence=ctx.get('receipts',{});mapped={event_digest(e):evidence[keys[e['label']]] for e in events if keys[e['label']] in evidence}
        if mapped:
            replay=review(dict(x,receipts=mapped));selected=[z for z in replay['candidates'] if z['events']==events];req(len(selected)==1,'receipt replay mismatch');reviews=deepcopy(selected[0]['reviews'])
        else:reviews=deepcopy(c['reviews'])
        semantic=[]
        for e,w,rr in zip(events,expected,reviews):
            rr.update(receipt_key=keys[e['label']],precision='unspecified',schedule=dict(at=None,after=w['after'],needs=[]))
            # These are statements of meaning, not requests for execution.
            rr['native_disposition']=rr['disposition'];rr['disposition']='statement_review';rr['blockers']=list(rr['blockers']);rr['authorized']=False;rr['executed']=False
            semantic.append(dict(label=e['label'],predicate=e['predicate'],roles=e['roles'],intent='statement_in_text',directive_force=None,schedule=rr['schedule'],guard=w['guard'],deadline_name=None,deadline=None,deadline_exclusive=False,scope_bindings=[],mode=e['mode'],modifiers=e['grammar']['modifiers'],subordinate_actions=e.get('subordinate_actions',[])))
        rows.append(dict(semantic=semantic,native_source=x['source'],native_events=events,native_input_digest=digest(x),reviews=reviews,source_derivation=r.get('source_derivation'),paragraph={'template':'declarative_english','source':source},authorized=False,executed=False))
    return dict(status='single' if len(rows)==1 else 'ambiguous' if rows else 'hold',reason=None if rows else 'no native graph satisfies explicit English constraints',candidates=rows,native_source=x['source'])
