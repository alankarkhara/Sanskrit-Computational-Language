"""Replay E2.11 output and audit wire sizes / signature and context rejection."""
import argparse,csv,json
from collections import defaultdict,Counter
from copy import deepcopy
from pathlib import Path
from rc5.canonical import canonical
from rc5.e26_pipeline import manifest
from rc5.e211_pipeline import verify_results
from rc5.e211_wire import FORMATS,decode_record


def audit(result):
    replay=verify_results(result,manifest());groups=defaultdict(dict);rows=[]
    def rejected(wire,fmt,body):
        try:decode_record(wire,fmt,body)
        except (ValueError,TypeError,KeyError,IndexError,AttributeError):return True
        return False
    for r in result['rows']:
        row=dict(id=r['id'],group=r['group'],arm=r['arm'],protected_correct=r['protected_correct'],
                 model_attempted=r['model_attempted'],model_correct=r['model_correct'],wire_bytes=r.get('wire_bytes'))
        if r['protected_outcome']=='failed_representation':row.update(context_mismatch_rejected=None,signature_tamper_rejected=None)
        else:
            b=r['protected_body'];bad=deepcopy(b);bad['context_digest']='0'*64 if b['context_digest']!='0'*64 else '1'*64
            row['context_mismatch_rejected']=rejected(r['wire'],r['arm'],bad)
            tampered=json.loads(r['wire']);s=tampered['record']['signature'];
            if not isinstance(s,str) or not s:raise ValueError('unexpected signature representation')
            tampered['record']['signature']=('A' if s[0]!='A' else 'B')+s[1:]
            row['signature_tamper_rejected']=rejected(canonical(tampered),r['arm'],b)
        groups[r['id']][r['arm']]=row;rows.append(row)
    by_group={}
    for group in sorted({r['group'] for r in rows}):
        by_group[group]=dict(cases=sum(r['group']==group and r['arm']=='native' for r in rows),
            bytes={f:sum((r['wire_bytes'] or 0) for r in rows if r['group']==group and r['arm']==f) for f in FORMATS})
    comparisons={}
    for fmt in FORMATS[1:]:
        valid=[g for g in groups.values() if g['native']['wire_bytes'] is not None and g[fmt]['wire_bytes'] is not None]
        delta=[(g['native']['id'],g[fmt]['wire_bytes']-g['native']['wire_bytes']) for g in valid]
        total=sum(g[fmt]['wire_bytes'] for g in valid);native=sum(g['native']['wire_bytes'] for g in valid)
        comparisons[fmt]=dict(matched_pairs=len(valid),native_smaller=sum(d>0 for _,d in delta),equal=sum(d==0 for _,d in delta),native_larger=sum(d<0 for _,d in delta),native_extra_bytes=[dict(id=i,bytes=-d) for i,d in delta if d<0],bytes_saved=total-native,reduction=1-native/total if total else None)
    eligible=[r for r in rows if r['wire_bytes'] is not None]
    return dict(replay=replay,context_mismatch_rejected=sum(r['context_mismatch_rejected'] is True for r in eligible),signature_tamper_rejected=sum(r['signature_tamper_rejected'] is True for r in eligible),eligible_wire_records=len(eligible),by_group=by_group,comparisons=comparisons,rows=rows)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('result',type=Path);p.add_argument('--output',type=Path,required=True);p.add_argument('--csv',type=Path,required=True);a=p.parse_args()
    r=audit(json.loads(a.result.read_text()))
    with a.output.open('x',encoding='utf-8') as f:json.dump(r,f,ensure_ascii=False,indent=2)
    with a.csv.open('x',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(r['rows'][0]));w.writeheader();w.writerows(r['rows'])
    print(json.dumps({k:v for k,v in r.items() if k!='rows'},indent=2))
    if r['context_mismatch_rejected']!=r['eligible_wire_records'] or r['signature_tamper_rejected']!=r['eligible_wire_records']:raise SystemExit(1)
