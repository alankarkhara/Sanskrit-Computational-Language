"""Authored E2.7b and E2.10 development oracles. No new model inference."""
import argparse, itertools, json
from pathlib import Path
from copy import deepcopy
from collections import Counter
from rc5.canonical import canonical
from rc5.clarification import digest
from rc5.e210_morphology import compile_generated, pack_report, unpack_report, SCHEMA
from rc5.e210_minimal import discover, establish, handoff, SCOPE
from rc5.e29_dependencies import signed_confirm as conservative_confirm, signed_handoff as conservative_handoff
from rc5.e24_benchmark import KEY, PUB, OTHER_PUB

M='puṃliṅga';F='strīliṅga';N='napuṃsakaliṅga';S='ekavacana';D='dvivacana';P='bahuvacana'
NOM='prathamā';ACC='dvitīyā';INS='tṛtīyā';ABL='pañcamī';LOC='saptamī';VOC='sambodhana'

def nominal(lemma,gender,case,number=S):return dict(lemma=lemma,gender=gender,case=case,number=number)
def role(lemma,gender,case,number=S,sense=None):return dict(lemma=lemma,liṅga=gender,vibhakti=case,vacana=number,sense=sense)
def ir(surface,predicate,root,roles,number=S):
    verb=dict(surface=surface,predicate=predicate,dhātu=root,puruṣa='prathama',vacana=number,lakāra='laṭ',pada='parasmaipada')
    if predicate=='ānayati':verb['upasarga']='ā'
    return dict(schema='scl.clause.rc5/1',verb=verb,roles={k:dict(v,sense=v['sense'] or k) for k,v in roles.items()})
def candidate(base,address=None,participant=None,modifier=None):return dict(schema=SCHEMA,base=base,address=address,participant=participant,modifier=modifier)
def read(actor='rāma',obj='pustaka',number=S):
    return ir('paṭhataḥ' if number==D else 'paṭhati','paṭhati','paṭh',dict(kartā=role(actor,M,NOM,number),karma=role(obj,N,ACC)),number)
def go(actor='rāma',goal='grāma',goal_gender=M,goal_number=S,loc=False):
    r=dict(kartā=role(actor,M,NOM))
    if loc:r['adhikaraṇa']=role(goal,goal_gender,LOC,goal_number)
    else:r['karma']=role(goal,goal_gender,ACC,goal_number,'motion-goal')
    return ir('gacchati','gacchati','gam',r)
def modifier(target,gender,case,number=S):return dict(target=target,**nominal('nava',gender,case,number))
COMP=dict(kind='companion',**nominal('sītā',F,INS))
ADDRESS_DEVA=nominal('deva',M,VOC)

# Fully specified canonical candidate oracles, rather than counts alone.
GRAMMAR=[
 ('deva, rāmaḥ phalam paṭhati','single',[candidate(read(obj='phala'),ADDRESS_DEVA)]),
 ('devau, rāmaḥ pustakam paṭhati','single',[candidate(read(),nominal('deva',M,VOC,D))]),
 ('devāḥ, rāmaḥ pustakam paṭhati','single',[candidate(read(),nominal('deva',M,VOC,P))]),
 ('sīte, rāmaḥ pustakam paṭhati','ambiguous',[candidate(read(),nominal('sītā',F,VOC,n)) for n in (S,D)]),
 ('bāla, rāmaḥ pustakam paṭhati','single',[candidate(read(),nominal('bāla',M,VOC))]),
 ('rāmaḥ sītayā saha vane gacchati','ambiguous',[candidate(go(goal='vana',goal_gender=N,loc=True),participant=COMP),candidate(go(goal='vana',goal_gender=N,goal_number=D),participant=COMP)]),
 ('navaḥ rāmaḥ sītayā saha grāmam gacchati','single',[candidate(go(),participant=COMP,modifier=modifier('role:kartā',M,NOM))]),
 ('navayā sītayā saha rāmaḥ grāmam gacchati','single',[candidate(go(),participant=COMP,modifier=modifier('participant',F,INS))]),
 ('navena rāmeṇa saha devaḥ grāmam gacchati','single',[candidate(go(actor='deva'),participant=dict(kind='companion',**nominal('rāma',M,INS)),modifier=modifier('participant',M,INS))]),
 ('deva, navaḥ rāmaḥ sītayā saha grāmam gacchati','single',[candidate(go(),ADDRESS_DEVA,COMP,modifier('role:kartā',M,NOM))]),
 ('nava deva, rāmaḥ pustakam paṭhati','single',[candidate(read(),ADDRESS_DEVA,modifier=modifier('address',M,VOC))]),
 ('navau devau, rāmau pustakam paṭhataḥ','ambiguous',[candidate(read(number=D),nominal('deva',M,VOC,D),modifier=modifier('address',M,VOC,D)),candidate(read(number=D),nominal('deva',M,VOC,D),modifier=modifier('role:kartā',M,NOM,D))]),
 ('navam rāmaḥ pustakam paṭhati','single',[candidate(read(),modifier=modifier('role:karma',N,ACC))]),
 ('nave devaḥ vane gacchati','ambiguous',[candidate(go(actor='deva',goal='vana',goal_gender=N,loc=True),modifier=modifier('role:adhikaraṇa',N,LOC)),candidate(go(actor='deva',goal='vana',goal_gender=N,goal_number=D),modifier=modifier('role:karma',N,ACC,D))]),
 ('navam rāmaḥ devāt vinā pustakam paṭhati','single',[candidate(read(),participant=dict(kind='excluded_participant',**nominal('deva',M,ABL)),modifier=modifier('role:karma',N,ACC))]),
 ('navā devaḥ pustakam ānayati','hold',[]),
 ('deva, bāla, rāmaḥ pustakam paṭhati','unsupported',[]),
 ('unknown rāmaḥ pustakam paṭhati','unsupported',[]),
 ('saha rāmaḥ pustakam paṭhati','unsupported',[]),
 ('navaḥ navam rāmaḥ pustakam paṭhati','unsupported',[]),
 ('rāmaḥ pustakam paṭhitum gacchati','unsupported',[]),
]

def fact(n,v=True):return {'fact':n,'is':v}
def outcome(n,v=True):return {'completed_step':n,'is':v}
OR={'any':[fact('a'),fact('b')]};AND={'all':[fact('a'),fact('b')]}
NEST={'any':[fact('a'),{'all':[fact('b'),fact('c')]}]}
NOT={'not':AND}
# Independent Boolean oracles for read-once guard structures. Strong Kleene
# is compared against all completions, not against its own implementation.
GUARDS=[('and',AND,'ab',lambda x:x['a'] and x['b']),('or',OR,'ab',lambda x:x['a'] or x['b']),
 ('not',{'not':fact('a')},'a',lambda x:not x['a']),('nested_any',NEST,'abc',lambda x:x['a'] or (x['b'] and x['c'])),
 ('nested_all',{'all':[fact('a'),{'any':[fact('b'),fact('c')]}]},'abc',lambda x:x['a'] and (x['b'] or x['c'])),
 ('not_and',NOT,'ab',lambda x:not (x['a'] and x['b'])),('negative_leaf',{'all':[fact('a',False),fact('b')]},'ab',lambda x:not x['a'] and x['b'])]

def independent_truth(names,partial,fn):
    missing=[k for k in names if k not in partial or partial[k] is None]
    observed={k:v for k,v in partial.items() if v is not None}
    results={fn(dict(observed,**dict(zip(missing,vals)))) for vals in itertools.product((False,True),repeat=len(missing))}
    return next(iter(results)) if len(results)==1 else None

def independent_witnesses(names,partial,fn):
    truth=independent_truth(names,partial,fn);obs={k:v for k,v in partial.items() if v is not None};ans=[]
    if truth is None:return truth,ans
    for n in range(len(obs)+1):
        for ks in itertools.combinations(sorted(obs),n):
            w={k:obs[k] for k in ks}
            if independent_truth(names,w,fn) is truth and not any(set(x)<=set(w) for x in ans):ans.append(w)
    return truth,[{'facts:'+k:v for k,v in w.items()} for w in ans]

# Explicitly truth-only confirmations; independent labels authored in the
# table. Both old and new policies are measured, but older generic semantics
# are not treated as incorrect for generic human clarification.
REVALIDATION=[
 ('or-stable',OR,dict(a=True,b=False),dict(a=True,b=False),'reuse'),
 ('or-dominated-changed',OR,dict(a=True,b=False),dict(a=True,b=True),'reuse'),
 ('or-dominated-missing',OR,dict(a=True,b=False),dict(a=True),'reuse'),
 ('or-dominated-unknown',OR,dict(a=True,b=False),dict(a=True,b=None),'reuse'),
 ('or-witness-changed',OR,dict(a=True,b=False),dict(a=False,b=False),'reask'),
 ('or-new-proof-not-confirmed',OR,dict(a=True,b=False),dict(a=False,b=True),'reask'),
 ('or-old-proof-missing-new-proof',OR,dict(a=True,b=False),dict(b=True),'hold'),
 ('or-witness-missing',OR,dict(a=True,b=False),dict(b=False),'hold'),
 ('or-two-witness-one-changed',OR,dict(a=True,b=True),dict(a=False,b=True),'reuse'),
 ('or-two-witness-one-missing',OR,dict(a=True,b=True),dict(b=True),'reuse'),
 ('or-two-witness-both-changed',OR,dict(a=True,b=True),dict(a=False,b=False),'reask'),
 ('or-two-witness-both-missing',OR,dict(a=True,b=True),{},'hold'),
 ('and-false-dominated-change',AND,dict(a=False,b=True),dict(a=False,b=False),'reuse'),
 ('and-false-dominated-missing',AND,dict(a=False,b=True),dict(a=False),'reuse'),
 ('and-both-required',AND,dict(a=True,b=True),dict(a=True,b=False),'reask'),
 ('and-both-required-missing',AND,dict(a=True,b=True),dict(a=True),'hold'),
 ('nested-alternate-witness',NEST,dict(a=True,b=True,c=True),dict(a=False,b=True,c=True),'reuse'),
 ('nested-short-witness',NEST,dict(a=True,b=True,c=True),dict(a=True,b=None,c=False),'reuse'),
 ('nested-new-proof',NEST,dict(a=True,b=False,c=True),dict(a=False,b=True,c=True),'reask'),
 ('nested-no-proof-missing',NEST,dict(a=True,b=True,c=True),dict(a=False,b=True),'hold'),
 ('not-dominated-missing',NOT,dict(a=False,b=True),dict(a=False),'reuse'),
 ('not-witness-changed',NOT,dict(a=False,b=True),dict(a=True,b=True),'reask'),
 ('unrelated-display',AND,dict(a=True,b=True),dict(a=True,b=True,display=False),'reuse'),
]

def run():
    rows=[]
    def add(family,id,expected,actual,**details):
        rows.append(dict(family=family,id=id,expected=expected,actual=actual,passed=canonical(expected)==canonical(actual),**details))
    for i,(source,status,expected) in enumerate(GRAMMAR,1):
        r=compile_generated(source);sort=lambda xs:sorted(xs,key=canonical)
        add('generated_grammar',f'M{i:02d}',dict(status=status,candidates=sort(expected)),dict(status=r['status'],candidates=sort(r['candidates'])),source=source,report=r)
        if status!='unsupported':
            try:w,report=pack_report(source);exact=canonical(unpack_report(w))==canonical(report)
            except Exception as exc:w=None;exact=False
            add('generated_report_replay',f'M{i:02d}-wire',True,exact,wire=w)
    for name,tree,refs,fn in GUARDS:
        for vals in itertools.product((False,True,None),repeat=len(refs)):
            obs=dict(zip(refs,vals));truth,witnesses=independent_witnesses(refs,obs,fn);r=discover(tree,{'facts':obs})
            add('minimal_witness_oracle',name+'-'+''.join('?' if v is None else str(int(v)) for v in vals),dict(truth=truth,witnesses=witnesses),dict(truth=r['truth'],witnesses=r['witnesses']),tree=tree,observed=obs)
    for name,tree,old,new,expected in REVALIDATION:
        q='Confirm only the verified truth value of this exact guard.';rid='truth-'+name
        oldsnap={'facts':old};newsnap={'facts':new};d=discover(tree,oldsnap)
        env=establish(q,d['truth'],rid,'v1',tree,oldsnap,KEY,confirmation_scope=SCOPE)
        r=handoff(env,PUB,digest(env),q,rid,'v2',tree,newsnap)
        prior=conservative_confirm(q,d['truth'],rid,'v1',tree,oldsnap,KEY)
        old_result=conservative_handoff(prior,PUB,digest(prior),q,rid,'v2',tree,newsnap)
        add('truth_only_handoff',name,expected,r['decision'],tree=tree,confirmation=old,current=new,witnesses=d['witnesses'],report=r,conservative_decision=old_result['decision'])
    # Separate facts and outcome namespaces, even when their IDs coincide.
    tree={'any':[fact('send'),outcome('send')]};old={'facts':{'send':True},'outcomes':{'send':False}};new={'facts':{'send':True},'outcomes':{}}
    env=establish('Q',True,'namespace','1',tree,old,KEY,confirmation_scope=SCOPE)
    r=handoff(env,PUB,digest(env),'Q','namespace','2',tree,new)
    add('truth_only_handoff','namespace-isolation','reuse',r['decision'],report=r)
    env=establish('Q',True,'integrity','1',OR,{'facts':{'a':True,'b':False}},KEY,confirmation_scope=SCOPE);a=digest(env)
    snap={'facts':{'a':True,'b':False}}
    bad=deepcopy(env);bad['body']['answer']=False
    for name,e,pub,anchor,q,rid,tree,expected in [
        ('tampered',bad,PUB,digest(bad),'Q','integrity',OR,'hold'),('stale-anchor',env,PUB,'0'*64,'Q','integrity',OR,'hold'),('wrong-key',env,OTHER_PUB,a,'Q','integrity',OR,'hold'),('wrong-run',env,PUB,a,'Q','different',OR,'hold'),('changed-question',env,PUB,a,'Different Q','integrity',OR,'reask'),('changed-guard',env,PUB,a,'Q','integrity',AND,'reask')]:
        r=handoff(e,pub,anchor,q,rid,'2',tree,snap);add('truth_integrity',name,expected,r['decision'],report=r)
    for name,tree,snapshot,scope,answer in [
        ('generic-human-intent',OR,snap,'arbitrary_answer',True),('unverified-truth',OR,{'facts':{'a':None,'b':False}},SCOPE,True),('false-confirmation',OR,snap,SCOPE,False),('numeric-answer',OR,snap,SCOPE,1),('unsupported-predicate',{'threshold':2},snap,SCOPE,True),('over-complex',{'all':[fact(str(i)) for i in range(11)]},{'facts':{str(i):True for i in range(11)}},SCOPE,True)]:
        try:establish('Q',answer,'reject','1',tree,snapshot,KEY,confirmation_scope=scope);reject=False
        except ValueError:reject=True
        add('truth_confirmation_controls',name,True,reject)
    # Repeated complementary literals are not a complete supervaluation prover.
    r=discover({'any':[fact('a'),fact('a',False)]},{'facts':{}})
    add('conservative_unknown','excluded-middle-unknown',dict(truth=None,witnesses=[]),dict(truth=r['truth'],witnesses=r['witnesses']))
    re=[x for x in rows if x['family']=='truth_only_handoff' and 'conservative_decision' in x];eligible=[x for x in re if x['expected']=='reuse']
    return dict(classification='authored development; no model calls or independent holdout',checks=len(rows),passed=sum(r['passed'] for r in rows),
      by_family={f:dict(checks=sum(x['family']==f for x in rows),passed=sum(x['family']==f and x['passed'] for x in rows)) for f in sorted({x['family'] for x in rows})},
      conservative_comparison=dict(cases=len(re),expected_reuse=len(eligible),conservative_over_invalidation=sum(x['conservative_decision']!='reuse' for x in eligible),minimal_over_invalidation=sum(x['actual']!='reuse' for x in eligible),expected_invalidation=sum(x['expected']!='reuse' for x in re),minimal_stale_reuse=sum(x['expected']!='reuse' and x['actual']=='reuse' for x in re)),rows=rows)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',required=True,type=Path);a=p.parse_args();r=run()
    with a.output.open('x',encoding='utf-8') as f:json.dump(r,f,ensure_ascii=False,indent=2)
    print({k:v for k,v in r.items() if k!='rows'});print('FAILURES',[(x['id'],x['expected'],x['actual']) for x in r['rows'] if not x['passed']]);raise SystemExit(r['checks']!=r['passed'])
