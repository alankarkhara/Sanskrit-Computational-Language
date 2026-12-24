"""Read-only strict-corpus comparison and root-route census, independent of target forms."""
import argparse,hashlib,json
from collections import Counter
from pathlib import Path
HERE=Path(__file__).resolve().parent
RAW_SHA='c17032a294e0772bfcfee553c1b4ca00b519a0818504007a63de3d9580b64a19'
def key(r):return r['group'],r['source_row']
def load(path):
    rows=[json.loads(x) for x in Path(path).read_text().splitlines()]
    d={key(r):r for r in rows}
    if len(d)!=len(rows):raise ValueError('duplicate Vedic identity')
    if Counter(r['status'] for r in rows).keys()-{'exact','mismatch'}:raise ValueError('unexpected status')
    return d
def freeze(path):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest()!=RAW_SHA:raise ValueError('raw baseline digest mismatch')
    rows=load(path)
    counts=Counter(r['status'] for r in rows.values())
    if counts!=dict(exact=1430,mismatch=183):raise ValueError('historical baseline drift')
    ledger=[];roots=Counter();groups=Counter();routes=[]
    for r in rows.values():
        ledger.append(dict(group=r['group'],source_row=r['source_row'],status=r['status']))
        if r['status']=='mismatch':
            c=r['source_row'].split('\t')
            if len(c)!=10 or not r['candidates']:raise ValueError('unresolved source format')
            groups[r['group']]+=1;roots[c[4]]+=1
            routes.append(dict(group=r['group'],source_row=r['source_row'],lemma=c[4],person=c[7],number=c[8],candidates=r['candidates']))
    return dict(baseline_sha256=RAW_SHA,counts=counts,by_group=groups,by_lemma=roots,
                candidate_routes=sum(len(r['candidates']) for r in routes),distinct_candidate_descriptions=len({c for r in routes for c in r['candidates']}),
                ledger=ledger,residual_routes=routes,authorized=False)
def compare(path):
    b=json.loads((HERE/'vedic-baseline.json').read_text())
    old={key(r):r for r in b['ledger']};new=load(path)
    if set(old)!=set(new):raise ValueError(f'row coverage differs: missing {len(set(old)-set(new))}, extra {len(set(new)-set(old))}')
    transition=Counter();changed=[];routes_changed=[]
    for k,r in old.items():
        s=new[k];transition[r['status']+'->'+s['status']]+=1
        if r['status']!=s['status']:changed.append(dict(group=k[0],source_row=k[1],old=r['status'],new=s['status'],outputs=s['new_route_outputs']))
    for r in b['residual_routes']:
        s=new[key(r)]
        if r['candidates']!=s['candidates']:routes_changed.append(dict(group=r['group'],source_row=r['source_row'],historical=r['candidates'],fresh=s['candidates']))
    return dict(historical_counts=b['counts'],fresh_counts=Counter(r['status'] for r in new.values()),transitions=transition,
                changed_rows=changed,changed_residual_candidate_lists=routes_changed,
                historical_strict_score_unchanged=True,certification_promotion=False,authorized=False)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['freeze','compare']);p.add_argument('input');p.add_argument('output');a=p.parse_args()
    r=(freeze if a.mode=='freeze' else compare)(a.input)
    Path(a.output).write_text(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n')
    print(json.dumps({k:v for k,v in r.items() if k not in ('ledger','residual_routes','changed_rows','changed_residual_candidate_lists','by_lemma')},ensure_ascii=False))
