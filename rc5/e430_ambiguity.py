"""Bounded matched ambiguity experiment; authored development fixtures, NOT independent holdout.
Independent typed solver has no SCL imports in its inference function. It receives
explicit token/role facts (not gold IDs), an information-matched input adapter for
this restricted construction. Schema-only control omits gender filtering and
version co-reference; neither control is a general JSON implementation.
"""
import itertools,json,hashlib
from pathlib import Path
from rc5.e420_productive import ProductiveGraph
from rc5.test_e420_productive import sample
from rc5.e420_productive import digest

def key(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'))

def freeze():
    rows=[]
    variants=[('sā tat paṭhati','f',False),('saḥ tat paṭhati','m',False),('tat paṭhati',None,False),('navā tat paṭhati','f',False),('navā sā navam tat paṭhati','f',False),('yadā e1 sampanna tadā sā tat paṭhati yāvat d','f',True)]
    for order,nr,ns,nb,(second,gender,temporal) in itertools.product(itertools.permutations(['rāmaḥ','sītāyai','pustakam']),[1,2],[1,2],[1,2],variants):
        x=sample();x['entities']=x['entities'][:3];x['source']='e1: '+' '.join(order)+' dadāti.\ne2: '+second+'.';x['metadata']={}
        for i,n in enumerate((nr,ns,nb)):
            e=x['entities'][i]
            if n==2:x['entities'].append(dict(e,**({'version':'2'} if i==2 else {'id':e['id']+'2'})))
        # Independently specified expected projection, based on designed fixture.
        rr=[['r','1']]+([['r2','1']] if nr==2 else []);ss=[['s','1']]+([['s2','1']] if ns==2 else []);bb=[['b','1']]+([['b','2']] if nb==2 else [])
        gold=[]
        for a,b,o in itertools.product(rr,ss,bb):
            for reader in ([a] if gender=='m' else [b] if gender=='f' else [a,b]):
                gold.append([a,b,o,reader,o,temporal, 'd' if temporal else None])
        rows.append(dict(id=f'D{len(rows)+1:03}',input=x,oracle=sorted(set(map(key,gold))),adapter=dict(actor_lemma='rāma',recipient_lemma='sītā',object_lemma='pustaka',reader_gender=gender,coreference=True,temporal=temporal,deadline='d' if temporal else None)))
    return rows

def typed_solver(entities,query,grammar_constraints=True):
    """Independent finite relational join; JSON serialized input/output, no SCL engine.
    The source adapter supplies explicit role lemmas, reader gender, coreference
    and temporal scope. A schema-only ablation lacks gender and co-reference.
    """
    inp=json.loads(json.dumps(dict(entities=entities,query=query),ensure_ascii=False));q=inp['query'];es=inp['entities']
    def members(l):return [(e['id'],e['version']) for e in es if e['lemma']==l]
    out=[]
    for actor,recipient,obj in itertools.product(members(q['actor_lemma']),members(q['recipient_lemma']),members(q['object_lemma'])):
        people=[actor,recipient]
        if grammar_constraints:
            people=[a for a in people if q['reader_gender'] is None or (a==actor and q['reader_gender']=='m') or (a==recipient and q['reader_gender']=='f')]
        objects=[obj] if grammar_constraints and q['coreference'] else members(q['object_lemma'])
        for reader,read_obj in itertools.product(people,objects):out.append([actor,recipient,obj,reader,read_obj,q['temporal'],q['deadline']])
    return sorted(set(map(key,out)))

def native(x):
    r=ProductiveGraph().evaluate(x);out=[]
    for c in r['candidates']:
        a,b=c['events'];ar=a['roles'];br=b['roles'];g=b['guard']
        valid=g=={'completed':digest(a)} if g is not None else False
        if g is not None and not valid:raise ValueError('wrong predecessor binding')
        out.append([ar['actor'][0],ar['recipient'][0],ar['object'][0],br['actor'][0],br['object'][0],valid,b['deadline_name']])
    return sorted(set(map(key,out)))

def score(manifest):
    rows=[]
    for case in manifest:
        gold=set(case['oracle']);x=case['input'];q=case['adapter'];arms={'json_schema_ablation':typed_solver(x['entities'],q,False),'json_independent_relational':typed_solver(x['entities'],q,True),'scl_productive':native(x)}
        for arm,values in arms.items():
            pred=set(values);rows.append(dict(id=case['id'],arm=arm,expected=len(gold),candidates=len(pred),extra=len(pred-gold),missing=len(gold-pred),exact=pred==gold,false_unique=len(pred)==1 and pred!=gold,ambiguous=len(pred)>1,expected_ambiguous=len(gold)>1,actual=values))
    summary={}
    for arm in sorted({r['arm'] for r in rows}):
        rs=[r for r in rows if r['arm']==arm];summary[arm]={k:sum(r[k] for r in rs) for k in ('expected','candidates','extra','missing','exact','false_unique','ambiguous','expected_ambiguous')};summary[arm]['cases']=len(rs)
    return dict(summary=summary,rows=rows)

if __name__=='__main__':
    import sys
    manifest=freeze();path=Path(sys.argv[1]);path.mkdir(exist_ok=True)
    raw=key(manifest).encode();(path/'e430_manifest.json').write_bytes(raw);result=score(json.loads(raw));result['manifest_sha256']=hashlib.sha256(raw).hexdigest();(path/'e430_results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2));print(json.dumps(result['summary'],indent=2))
