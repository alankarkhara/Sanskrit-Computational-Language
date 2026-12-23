"""Verify CERT40 native runner evidence against frozen fixture pairs and exact CERT39 ledger."""
import csv,json,argparse
from pathlib import Path
from collections import Counter
p=argparse.ArgumentParser()
p.add_argument('baseline',type=Path);p.add_argument('fixtures',type=Path);p.add_argument('records',type=Path);p.add_argument('output',type=Path)
a=p.parse_args();a.output.mkdir(parents=True,exist_ok=True)
with a.baseline.open() as f:
 r=csv.DictReader(f);rows=list(r);fields=r.fieldnames
assert len(rows)==len({r['rule_id'] for r in rows})==3983
assert sum(r['cert39_combined_native_evidence']=='True' for r in rows)==3609
fixtures={}
for path in a.fixtures.glob('*.json'):
 d=path.stem.split('-')[0]
 for x in json.loads(path.read_text()):
  k=(d,x['index']);assert k not in fixtures;fixtures[k]=x
records=json.loads(a.records.read_text());assert len(records)==len({(r['domain'],r['index']) for r in records})
good=[];bad=[];seen=set()
for r in records:
 k=(r['domain'],r['index']);x=fixtures[k];seen.add(k)
 assert r['rule']==x['id'] and r['expected']==x['expected']
 if not r['passed']:bad.append(r);continue
 assert r['positive_parity'] and r['negative_parity'] and not r['negative']
 assert r['actual']==[x['expected']]==[t['result'] for t in r['positive']]
 assert all(t['code']==r['rule'] and t['source']=='Ashtadhyayi' and t['operation']=='typed_context' for t in r['positive'])
 good.append(r)
ids={r['rule'] for r in good};assert ids<={r['rule_id'] for r in rows}
new=[];counts=Counter()
for r in rows:
 old=r['cert39_combined_native_evidence']=='True';gain=r['rule_id'] in ids and not old
 if gain:new.append(r['rule_id'])
 r['cert40_native_context_witness']=str(r['rule_id'] in ids)
 r['cert40_new_native_evidence']=str(gain)
 r['cert40_combined_native_evidence']=str(old or gain)
 r['cert40_normative_status']='bounded native contextual witness; independent review outstanding' if gain else 'unchanged'
 if old or gain:counts[r['rule_id'].split('.')[0]]+=1
fields+=['cert40_native_context_witness','cert40_new_native_evidence','cert40_combined_native_evidence','cert40_normative_status']
with (a.output/'cert40-rule-ledger.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
remain=[r['rule_id'] for r in rows if r['cert40_combined_native_evidence']=='False']
summary=dict(edition=3983,baseline_native=3609,native_gain=len(new),new_rule_ids=new,native_combined=3983-len(remain),native_percent=100*(3983-len(remain))/3983,native_remaining=len(remain),chapter_counts=dict(sorted(counts.items())),probe_total=len(fixtures),probe_passed=len(good),records_received=len(records),failed=len(bad),missing=len(fixtures)-len(seen),unique_ids=len(ids),independent_normative_certification=False)
for name,obj in [('ledger-summary',summary),('native-witnesses',good),('unresolved-probes',bad),('native-remaining',remain),('unexecuted-probes',[dict(domain=d,index=i,id=x['id']) for (d,i),x in fixtures.items() if (d,i) not in seen])]:
 (a.output/(name+'.json')).write_text(json.dumps(obj,indent=2)+'\n')
print(json.dumps({k:v for k,v in summary.items() if k!='new_rule_ids'},indent=2))
