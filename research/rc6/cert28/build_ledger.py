"""Rebuild evidence from CERT27 ledger and passing CERT28 paired diagnostics."""
import csv,json,math,sys
from pathlib import Path
p=Path(__file__).parent
rows=list(csv.DictReader(open(sys.argv[1],encoding='utf8')))
texts={r['code']:r['text'] for r in csv.DictReader(open(sys.argv[2],encoding='utf8'),delimiter='\t')}
ids={r['rule_id'] for r in rows};assert len(ids)==3983==len(rows)
old={r['rule_id'] for r in rows if r['cert27_union_evidence']=='True'}
native={r['rule_id'] for r in rows if r['cert25_combined_evidence']=='True'}
scope=[];indices={}
for i,w in enumerate(json.load(open(p/'witnesses.json'))):
 r=w['report'];rid=w['tested_rule'];assert rid in ids
 assert r['authorized'] is False and r['executed'] is False
 assert rid in {t['rule_id'] for t in r['trace']}
 assert rid not in {t['rule_id'] for t in w['negative']['trace']}
 indices.setdefault(rid,[]).append(i)
 if rid not in old:
    scope.append(dict(rule_id=rid,text_slp1=texts[rid],source=f'https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/{rid[0]}/{rid}.htm',chapter_commentary=f'https://nithinpalal.com/granthalaya/vyakarana/ashtadhyayi/{rid[0]}',implementation=w['implementation'].replace('.','/')+'.py',test='rc6/test_cert28.py::'+w['test'],operation=r['operation'],premises=json.dumps(r['premises'],ensure_ascii=False,sort_keys=True),output=json.dumps(r['value'],ensure_ascii=False),witness=f'witnesses.json:{i}',scope='bounded_typed_exclusion' if rid in ('2.3.69','2.3.70','2.4.61','2.4.67','2.4.76','3.4.23') else 'bounded_typed_operation',normatively_certified=False))
new=set(indices)-old;union=old|set(indices)
for r in rows:
 rid=r['rule_id'];r.update(cert28_typed_witness=rid in indices,cert28_new_typed_evidence=rid in new,cert28_witness_indices=';'.join(map(str,indices.get(rid,[]))),cert28_union_evidence=rid in union)
for name,data in [('cert28-rule-ledger',rows),('new-typed-scope',scope)]:
 with open(p/(name+'.csv'),'w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
chap={}
for ch in range(1,9):
 k={i for i in ids if i.startswith(str(ch)+'.')}
 chap[str(ch)]=dict(edition=len(k),native_combined=len(k&native),cert27_union=len(k&old),cert28_new_typed=len(k&new),union=len(k&union),remaining=len(k-union))
summary=dict(edition=len(ids),native_positive=2669,native_negative=1,native_combined=len(native),cert27_union=len(old),cert28_distinct_typed=len(indices),cert28_new_typed=len(new),union=len(union),percent=len(union)/len(ids)*100,remaining=len(ids-union),milestones={str(n):max(0,math.ceil(len(ids)*n/100)-len(union)) for n in (80,90,100)},native_remaining=len(ids-native),strict_independent_normative_certification='outstanding',release_gate='HOLD')
for name,v in [('chapter-coverage',chap),('coverage-summary',summary),('remaining-union-backlog',[dict(rule_id=r,text_slp1=texts[r]) for r in sorted(ids-union,key=lambda x:tuple(map(int,x.split('.'))))])]:
 (p/(name+'.json')).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(summary,indent=2));print(chap)
