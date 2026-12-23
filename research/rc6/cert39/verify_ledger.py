"""Audit exact CI witness pairs against fixed inherited specification fixtures."""
import csv,json,argparse
from pathlib import Path
from collections import Counter
p=argparse.ArgumentParser()
p.add_argument('baseline',type=Path);p.add_argument('fixtures',type=Path)
p.add_argument('probes',type=Path);p.add_argument('output',type=Path)
a=p.parse_args();a.output.mkdir(parents=True,exist_ok=True)
with a.baseline.open() as f:
    r=csv.DictReader(f);fields=r.fieldnames;rows=list(r)
assert len(rows)==len({r['rule_id'] for r in rows})==3983
assert sum(r['cert38_combined_native_evidence']=='True' for r in rows)==3230
fixtures={}
for f in sorted(a.fixtures.glob('*.json')):
    domain=f.stem.rsplit('-',1)[0]
    for x in json.loads(f.read_text()):
        key=(domain,x['index'])
        assert key not in fixtures
        fixtures[key]=x
records=json.loads(a.probes.read_text())
assert len(records)==len({(r['domain'],r['index']) for r in records})
passed=[];unresolved=[]
for r in records:
    x=fixtures[r['domain'],r['index']]
    assert r['rule']==x['id']
    expected=[b['license'] for b in x['expected']['value'] if b['rule_id']==x['id']]
    assert expected==r['expected']
    if not r['passed']:
        unresolved.append(r);continue
    assert expected and expected==r['actual']
    assert r['positive_parity'] and r['negative_parity']
    assert not r['negative']
    assert expected==[t['result'] for t in r['positive']]
    assert all(t['code']==r['rule'] and t['source']=='Ashtadhyayi' and t['operation'] in ('typed_license','typed_phonology') for t in r['positive'])
    passed.append(r)
ids={r['rule'] for r in passed}
assert ids<={r['rule_id'] for r in rows}
new=[]; counts=Counter()
for r in rows:
    old=r['cert38_combined_native_evidence']=='True'
    gain=r['rule_id'] in ids and not old
    if gain:new.append(r['rule_id'])
    r['cert39_native_typed_operation']=str(r['rule_id'] in ids)
    r['cert39_new_native_evidence']=str(gain)
    r['cert39_combined_native_evidence']=str(old or gain)
    r['cert39_normative_status']='bounded native typed operation only' if gain else 'unchanged'
    if old or gain:counts[r['rule_id'].split('.')[0]]+=1
fields+=['cert39_native_typed_operation','cert39_new_native_evidence','cert39_combined_native_evidence','cert39_normative_status']
with (a.output/'cert39-rule-ledger.csv').open('w') as f:
    w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
remaining=[r['rule_id'] for r in rows if r['cert39_combined_native_evidence']=='False']
domains={}
covered=set()
for d in tuple(sorted({x['domain'] for x in records})):
    rs=[x for x in passed if x['domain']==d]
    ns=({x['rule'] for x in rs}&set(new))-covered
    covered|=ns
    domains[d]=dict(pairs=len(rs),unique_new=len(ns))
assert covered==set(new)
n=3983-len(remaining)
summary=dict(edition=3983,baseline_native=3230,native_gain=len(new),new_rule_ids=new,
             native_combined=n,native_percent=100*n/3983,native_remaining=len(remaining),
             chapter_counts=dict(sorted(counts.items())),domains=domains,probe_passed=len(passed),
             probe_total=len(fixtures),records_received=len(records),unique_ids=len(ids),
             unresolved_count=len(fixtures)-len(passed),evidence_kind='bounded native typed phonology or designation; no complete prakriya claim',
             independent_normative_certification=False)
for name,obj in [('ledger-summary',summary),('native-witnesses',passed),('unresolved-probes',unresolved),('native-remaining',remaining)]:
    (a.output/(name+'.json')).write_text(json.dumps(obj,indent=2)+'\n')
print(json.dumps({k:v for k,v in summary.items() if k!='new_rule_ids'},indent=2))
