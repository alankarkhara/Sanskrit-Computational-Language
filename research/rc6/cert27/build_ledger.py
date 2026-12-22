"""Rebuild CERT27 evidence from passing diagnostic witness outputs and CERT26 ledger."""
import csv,json,math,sys
from pathlib import Path
p=Path(__file__).resolve().parent
prior=Path(sys.argv[1]); edition=Path(sys.argv[2])
rows=list(csv.DictReader(open(prior,encoding='utf8')))
texts={r['code']:r['text'] for r in csv.DictReader(open(edition,encoding='utf8'),delimiter='\t')}
ids={r['rule_id'] for r in rows};assert len(ids)==3983
old={r['rule_id'] for r in rows if r['cert26_union_evidence']=='True'}
native={r['rule_id'] for r in rows if r['cert25_combined_evidence']=='True'}
scope=[]; indices={}
for file in ('witnesses.json','modal-witnesses.json','pada-witnesses.json'):
 for i,w in enumerate(json.load(open(p/file))):
  report=w['report']
  assert report['authorized'] is False and report['executed'] is False
  for t in report['trace']:
   rid=t['rule_id'];assert rid in ids
   indices.setdefault(rid,[]).append(f'{file}:{i}')
   if rid not in old:
    op=report['operation']
    module=('panini_modality27' if file.startswith('modal') else ('panini_primitives' if op=='homorganic' else 'panini_pada27') if file.startswith('pada') else 'panini_compounds27' if op in ('compound','compound_order','compound_gender','collective_number') else 'panini_structure27')
    scope.append(dict(rule_id=rid,text_slp1=texts[rid],source=f'https://brijs.github.io/ashtadhyayi-explorer/sutra/{rid}/',chapter_commentary=f'https://nithinpalal.com/granthalaya/vyakarana/ashtadhyayi/{rid[0]}',implementation=f'rc6/{module}.py',operation=op,premises=json.dumps(report['premises'],ensure_ascii=False,sort_keys=True),output=json.dumps(report['value'],ensure_ascii=False),witness=f'{file}:{i}',scope='bounded_typed_exclusion' if rid=='1.1.10' else 'bounded_typed_operation',normatively_certified=False))
new=set(indices)-old; union=old|set(indices)
for r in rows:
 rid=r['rule_id'];r.update(cert27_typed_witness=rid in indices,cert27_new_typed_evidence=rid in new,cert27_witness_indices=';'.join(indices.get(rid,[])),cert27_union_evidence=rid in union)
with open(p/'cert27-rule-ledger.csv','w',newline='') as f:
 writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
with open(p/'new-typed-scope.csv','w',newline='') as f:
 writer=csv.DictWriter(f,fieldnames=list(scope[0]));writer.writeheader();writer.writerows(scope)
chap={}
for ch in range(1,9):
 k={i for i in ids if i.startswith(str(ch)+'.')}
 chap[str(ch)]=dict(edition=len(k),native_combined=len(k&native),cert26_union=len(k&old),cert27_new_typed=len(k&new),union=len(k&union),remaining=len(k-union))
summary=dict(edition=len(ids),native_positive=2669,native_negative=1,native_combined=len(native),cert26_union=len(old),cert27_distinct_typed=len(indices),cert27_new_typed=len(new),union=len(union),percent=len(union)/len(ids)*100,remaining=len(ids-union),milestones={str(n):max(0,math.ceil(len(ids)*n/100)-len(union)) for n in (75,80,90,100)},native_remaining=len(ids-native),strict_independent_normative_certification='outstanding',release_gate='HOLD')
for name,v in [('chapter-coverage',chap),('coverage-summary',summary),('remaining-union-backlog',[dict(rule_id=r,text_slp1=texts[r]) for r in sorted(ids-union,key=lambda x:tuple(map(int,x.split('.'))))])]:
 (p/(name+'.json')).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(summary,indent=2));print(chap)
