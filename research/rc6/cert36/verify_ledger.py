"""Reconcile CERT36 native probe output with CERT35 cumulative ledger.

Does not generate grammatical witnesses. The source Rust tests emit probe
records; this script only validates the evidence contract and counts union IDs.
"""
import argparse,csv,json
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('baseline',type=Path);p.add_argument('probes',type=Path);p.add_argument('output',type=Path)
a=p.parse_args(); a.output.mkdir(parents=True,exist_ok=True)
with a.baseline.open() as f:
    r=csv.DictReader(f); fields=r.fieldnames;rows=list(r)
assert len(rows)==3983 and len({r['rule_id'] for r in rows})==3983
assert sum(r['cert35_combined_native_evidence']=='True' for r in rows)==2698
records=json.loads(a.probes.read_text())
passed=[];unresolved=[]
for rec in records:
    if not rec.get('passed'):
        unresolved.append(rec)
        continue
    assert rec.get('negative') is not False and rec['witnesses']
    gold=rec.get('gold') or [];term=rec.get('required_term')
    assert gold or term
    assert all((not gold or w['surface'] in gold) and (not term or term in w['after']) for w in rec['witnesses'])
    if rec['rule']=='8.1.3' and rec.get('case')=='second copy anudatta':
        assert all(w['surface'].replace('/','').replace('^','')=='pacatipacati'
                   and any('\\' in t for t in w['after'][len(w['after'])//2:])
                   for w in rec['witnesses'])
    passed.append(rec)
ids={r['rule'] for r in passed}
assert ids <= {r['rule_id'] for r in rows}
new=[]
for r in rows:
    old=r['cert35_combined_native_evidence']=='True'
    gained=r['rule_id'] in ids and not old
    if gained:new.append(r['rule_id'])
    r['cert36_native_probe_pass']=str(r['rule_id'] in ids)
    r['cert36_new_native_evidence']=str(gained)
    r['cert36_combined_native_evidence']=str(old or gained)
    r['cert36_normative_status']='bounded native evidence only' if gained else 'unchanged'
fields += ['cert36_native_probe_pass','cert36_new_native_evidence','cert36_combined_native_evidence','cert36_normative_status']
with (a.output/'cert36-rule-ledger.csv').open('w') as f:
    w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
missing=[r['rule_id'] for r in rows if r['cert36_combined_native_evidence']=='False']
(a.output/'native-witnesses.json').write_text(json.dumps(passed,indent=2)+'\n')
(a.output/'unresolved-probes.json').write_text(json.dumps(unresolved,indent=2)+'\n')
(a.output/'native-remaining.json').write_text(json.dumps(missing,indent=2)+'\n')
n=3983-len(missing)
summary={'baseline_native':2698,'native_gain':len(new),'new_rule_ids':new,'native_combined':n,'native_remaining':len(missing),'edition':3983,'native_percent':100*n/3983,'probe_passed':sum('suite' not in r for r in passed),'probe_total':sum('suite' not in r for r in records),'historical_witness_records':sum('suite' in r for r in passed),'chapter7_remaining':[r for r in missing if r.startswith('7.')],'independent_normative_certification':False}
(a.output/'ledger-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary,indent=2))
