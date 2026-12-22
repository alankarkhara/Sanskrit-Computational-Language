"""Reconcile CI-emitted CERT37 typed native operations with prior ledger.
No fabricated evidence, no grant of normative certification."""
import csv,json,argparse
from pathlib import Path
from collections import Counter
p=argparse.ArgumentParser()
p.add_argument('baseline',type=Path)
p.add_argument('fixtures',type=Path)
p.add_argument('probes',type=Path)
p.add_argument('output',type=Path)
a=p.parse_args();a.output.mkdir(exist_ok=True,parents=True)
with a.baseline.open() as f:
    reader=csv.DictReader(f);fields=reader.fieldnames;rows=list(reader)
assert len(rows)==len({r['rule_id'] for r in rows})==3983
assert sum(r['cert36_combined_native_evidence']=='True' for r in rows)==2723
fixtures={x['id']:x for x in json.loads(a.fixtures.read_text())}
probes=json.loads(a.probes.read_text())
assert len(probes)==len({p['rule'] for p in probes})
assert {x['rule'] for x in probes}<=fixtures.keys()
passed=[];unresolved=[]
for x in probes:
    fixture=fixtures[x['rule']]
    assert fixture['facts']==x['request'] and fixture['domain']==x['domain']
    assert set(fixture['expected'])==set(x['expected'])
    if not x['passed']:
        unresolved.append(x);continue
    assert set(x['actual'])==set(fixture['expected'])
    assert x['positive']['analysis']['domain']==fixture['domain']
    assert x['positive']['evidence_kind']=='native_typed_operation'
    assert 'surface_slp1' not in x['positive']
    assert x['positive']['analysis']['values']==x['actual']
    assert x['rule'] in x['positive_ids']
    assert set(x['positive_ids'])=={h['code'] for h in x['positive']['history'] if h['source']=='Ashtadhyayi' and h['operation']=='typed_designation'}
    assert not x['negative_ids'] and not x['negative']['history'] and not x['negative']['analysis']['values']
    passed.append(x)
ids={x['rule'] for x in passed}
new=[]
for r in rows:
    old=r['cert36_combined_native_evidence']=='True'
    gained=r['rule_id'] in ids and not old
    if gained:new.append(r['rule_id'])
    r['cert37_native_typed_operation']=str(r['rule_id'] in ids)
    r['cert37_new_native_evidence']=str(gained)
    r['cert37_combined_native_evidence']=str(old or gained)
    r['cert37_normative_status']='bounded native typed operation only' if gained else 'unchanged'
fields+=['cert37_native_typed_operation','cert37_new_native_evidence','cert37_combined_native_evidence','cert37_normative_status']
with (a.output/'cert37-rule-ledger.csv').open('w') as f:
    w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
remaining=[r['rule_id'] for r in rows if r['cert37_combined_native_evidence']=='False']
counts=Counter(r['rule_id'].split('.')[0] for r in rows if r['cert37_combined_native_evidence']=='True')
total=3983-len(remaining)
summary=dict(edition=3983,baseline_native=2723,native_gain=len(new),new_rule_ids=new,
             native_combined=total,native_percent=100*total/3983,native_remaining=len(remaining),
             chapter_counts=dict(sorted(counts.items())),probe_passed=len(passed),probe_total=len(fixtures),
             probe_records_received=len(probes),unresolved_count=len(fixtures)-len(passed),
             evidence_kind='bounded native typed operation, not surface derivation',
             independent_normative_certification=False)
for name,obj in [('ledger-summary',summary),('native-witnesses',passed),('unresolved-probes',unresolved),('native-remaining',remaining)]:
    (a.output/(name+'.json')).write_text(json.dumps(obj,indent=2)+'\n')
print(json.dumps({k:v for k,v in summary.items() if k!='new_rule_ids'},indent=2))
