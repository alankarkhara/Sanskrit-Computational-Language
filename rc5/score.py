"""Score externally reviewed outcomes; never impute missing observations."""
import argparse, json
from collections import Counter
from pathlib import Path
OUTCOMES={'correct_usable','wrong_plan','missed_action','appropriate_hold','inappropriate_hold','unnecessary_question','unsupported','failed_representation','not_evaluated'}
ARMS=('rc4','rc5','plain_text','typed_json')

def score(cases, observations):
    ids=[c['id'] for c in cases]
    eligibility={c['id']:c.get('reuse_expected') for c in cases}
    if len(set(ids))!=len(ids): raise ValueError('duplicate case')
    index={}
    for row in observations:
        key=row['id'],row['arm']
        if key in index or key[0] not in ids or key[1] not in ARMS or row['outcome'] not in OUTCOMES:
            raise ValueError('invalid or duplicate observation')
        index[key]=row
    rows=[index.get((i,a),dict(id=i,arm=a,outcome='not_evaluated')) for i in ids for a in ARMS]
    def rate(n,d): return n/d if d else None
    result={}
    for a in ARMS:
        group=[r for r in rows if r['arm']==a]; counts=Counter(r['outcome'] for r in group)
        metrics={}
        for name,expected in [('stale_reuse','invalidate'),('needless_reasking','reuse')]:
            eligible=[r for r in group if eligibility[r['id']]==expected]
            observed=[r for r in eligible if r.get('reuse_decision') in ('reuse','reask','hold')]
            bad=sum(r['reuse_decision']==('reuse' if expected=='invalidate' else 'reask') for r in observed)
            metrics[name]=dict(errors=bad,eligible=len(eligible),observed=len(observed),rate=rate(bad,len(eligible)) if len(observed)==len(eligible) else None)
        result[a]=dict(total=len(group),counts=dict(counts),complete=bool(group) and not counts['not_evaluated'],correct_usable_rate=rate(counts['correct_usable'],len(group)) if not counts['not_evaluated'] else None,wrong_plan_rate=rate(counts['wrong_plan']+counts['missed_action'],len(group)) if not counts['not_evaluated'] else None,**metrics)
    return dict(arms=result,rows=rows)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('cases');p.add_argument('observations');a=p.parse_args()
    print(json.dumps(score(json.loads(Path(a.cases).read_text()),json.loads(Path(a.observations).read_text())),indent=2))
