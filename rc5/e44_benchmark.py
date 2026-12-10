"""Frozen authored development trajectories, not independent user data."""
import json,time,statistics
from collections import Counter
from rc5.e44_delta import *
from rc5.e24_benchmark import KEY,PUB
from rc5.test_e46_certificate import fixture

def trajectory(i):
    a=fixture(scopes=['read','share','both'] if i%3==0 else ['read'],triggers=['after_success','after_request'] if i%4==0 else ['after_success'],objects=[dict(id=f'book-{j}',lemma='pustaka',version='1',approved=True) for j in range(1+(i//3)%3)])
    seq=[a]
    for patch in [dict(permission=None),dict(completed=None),dict(now='2026-12-09T01:00:00+00:00'),dict(permission=False),dict(permission=True,completed=True),dict(objects=[dict(o,version='2') for o in a['objects']]),dict(source='unrecognized prose'),dict(source=a['source'],now=a['now'])]:
        seq.append(dict(seq[-1],**patch))
    return seq

def run():
    rows=[]; initial=0; routes=Counter(); groups={f:0 for f in FORMATS}
    for i in range(12):
        seq=trajectory(i); session=f'delta-{i}'; old=issue(seq[0],session,'h0',KEY);initial+=len(canonical(old).encode());routes[old['body']['route']['action']]+=1
        for j,(a,b) in enumerate(zip(seq,seq[1:])):
            new=issue(b,session,f'h{j+1}',KEY);routes[new['body']['route']['action']]+=1
            for fmt in FORMATS:
                t=time.perf_counter();wire=emit(old,new,fmt,KEY);encode=time.perf_counter()-t;t=time.perf_counter();r=receive(wire,old,a,b,session,f'h{j}',f'h{j+1}',PUB,fmt);decode=time.perf_counter()-t
                assert r==new
                groups[fmt]+=len(wire)
                rows.append(dict(session=session,step=j+1,format=fmt,bytes=len(wire),mode=json.loads(wire)['transition']['mode'],encode_ms=encode*1000,receive_ms=decode*1000,route=new['body']['route']['action']))
            old=new
    summary={f:dict(transition_bytes=groups[f],including_initial_bytes=groups[f]+initial,delta_count=sum(r['mode']=='delta' for r in rows if r['format']==f),median_encode_ms=statistics.median(r['encode_ms'] for r in rows if r['format']==f),median_receive_ms=statistics.median(r['receive_ms'] for r in rows if r['format']==f)) for f in FORMATS}
    return dict(scope='12 authored trajectories, 8 transitions each; no actual model calls',initial_bytes=initial,verified=len(rows),routes=dict(routes),summary=summary,rows=rows)
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--output',required=True);a=p.parse_args();r=run()
    with open(a.output,'w') as f:json.dump(r,f,indent=2,ensure_ascii=False)
    print(json.dumps({k:v for k,v in r.items() if k!='rows'},indent=2))
