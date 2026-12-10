"""Replay recipe accounting. Both recipe arms deliberately identical."""
import json
from itertools import product
from copy import deepcopy
from rc5.e410_graph import *
from rc5.test_e46_certificate import fixture
from rc5.e24_benchmark import KEY,PUB
from rc5.test_e410_graph import S

def run():
    results=[]; nodes={}; modes=('full','scl_recipe','json_recipe')
    for i,targets in enumerate(product(('address','role:kartā'),repeat=3)):
        x=fixture(source=S);h=[];g=Graph();session=f'run-{i}'
        states=[]
        for j in range(4):
            states.append((deepcopy(x),deepcopy(h)))
            if j<3:h.append(answer(x,session,str(j),h,digest(h),PUB,KEY,targets[j]))
        for p,c,a in [(None,True,True),(False,True,True),(True,False,True),(True,True,None),(True,True,True)]:
            y=deepcopy(x);y.update(permission=p,completed=c);y['objects'][0]['approved']=a;states.append((y,deepcopy(h)))
        for j,(y,hh) in enumerate(states):
            head=str(j);anchor=digest(hh);b=review(y,session,head,hh,anchor,PUB,graph=g)
            assert b==review(y,session,head,hh,anchor,PUB)
            rec=dict(body=b,signature=sign(KEY,b)); context=len(canonical(dict(inputs=y,session=session,head=head,history=hh,anchor=anchor,costs=None)).encode())
            for mode in modes:
                wire=encode(rec,mode);assert receive(wire,mode,y,session,head,hh,anchor,PUB)==rec
                results.append(dict(trajectory=i,state=j,mode=mode,wire_bytes=len(wire),context_bytes=context,combined_bytes=len(wire)+context,candidates=len(b['candidates']),exact=True))
        nodes[str(i)]=g.counts
    return dict(rows=results,node_counts=nodes,totals={m:{k:sum(r[k] for r in results if r['mode']==m) for k in ('wire_bytes','context_bytes','combined_bytes')} for m in modes})
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--output',required=True);a=p.parse_args();r=run()
    with open(a.output,'x') as f:json.dump(r,f,indent=2)
    print(json.dumps({k:v for k,v in r.items() if k!='rows'},indent=2))
