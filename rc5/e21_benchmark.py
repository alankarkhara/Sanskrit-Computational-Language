"""E2.1 deterministic replay of protected tool decisions; no model inference."""
import argparse,csv,json,hashlib
from pathlib import Path
from collections import Counter
from rc5.e2 import manifest
from rc5.protected_decision import issue,handoff
from rc5.clarification import digest

def run(csv_path):
    cases=manifest(); prior={}
    if csv_path:
        with open(csv_path,newline='') as f:
            for r in csv.DictReader(f):
                key=(r['case'],r['arm'])
                if key in prior:raise ValueError('duplicate historical row')
                prior[key]=r
        if set(prior)!={(c['id'],a) for c in cases for a in ('plain_text','typed_json','rc4','rc5','json_equivalent_tools')}:raise ValueError('historical denominator mismatch')
    rows=[]
    for c in cases:
        for arm in ('rc5_protected','json_equivalent_protected'):
            base='rc5' if arm=='rc5_protected' else 'json_equivalent_tools'
            r=issue(c); wire=json.dumps(r,ensure_ascii=False,sort_keys=True,allow_nan=False); result=handoff(json.loads(wire),c)
            old=prior.get((c['id'],base)); correct=digest(result['decision'])==digest(c['expected'])
            if old and old['expected_status']!=c['expected']['status']:raise ValueError('historical expected status mismatch')
            rows.append(dict(id=c['id'],group=c['group'],arm=arm,expected=c['expected'],actual=result['decision'],correct=correct,old_outcome=old['outcome'] if old else None,model_calls=0,authorized=False,executed=False))
    totals={}
    for a in ('rc5_protected','json_equivalent_protected'):
        g=[r for r in rows if r['arm']==a];totals[a]=dict(cases=len(g),correct=sum(r['correct'] for r in g),wrong=sum(not r['correct'] for r in g),prior_outcomes=dict(Counter(r['old_outcome'] for r in g)),correct_holds=sum(r['correct'] and r['actual']['status']=='hold' for r in g),model_calls=0)
    return dict(classification='synthetic development; deterministic pass-through; no new inference; historical CSV outcomes only, not raw model-output replay',manifest_sha256=digest(cases),historical_csv_sha256=hashlib.sha256(Path(csv_path).read_bytes()).hexdigest() if csv_path else None,rows=rows,totals=totals)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--csv');p.add_argument('--output',required=True);a=p.parse_args();r=run(a.csv);Path(a.output).open('x').write(json.dumps(r,ensure_ascii=False,indent=2));print(json.dumps(r['totals'],indent=2))
