"""Deterministic transport and cache benchmark; no model inference."""
from rc5.test_e412_events import fixture,KEY,PUB
from rc5.e412_events import *
from itertools import product

def run():
    modes=('full','scl_recipe','json_recipe'); totals={m:dict(review_bytes=0,context_bytes=0,verified=0) for m in modes}; rows=[]; cached=0; cold=0
    for n in (3,8,16,32):
        x=fixture()
        for i in range(3,n):x['source']+=f'\ne{i+1}: archive(actor=@e{i}.actor;object=@e{i}.object) if {{"completed":"e{i}"}}.'
        g=EventGraph(); ev=g.evaluate(x)['candidates'][0]['events']
        for p,c,f in product((True,False,None),repeat=3):
            x['receipts']={digest(e):{'permission':p,'completed':c} for e in ev};x['facts']={'revoked':f};r=g.evaluate(x);assert r==EventGraph().evaluate(x);cold+=1
            head=str(len(rows));rec=issue(x,'s'+str(n),head,KEY); row=dict(events=n,permission=p,completion=c,revoked=f,bytes={})
            for m in modes:
                w=encode(rec,m);assert receive(w,m,x,'s'+str(n),head,PUB)==rec
                t=totals[m];t['review_bytes']+=len(w);t['context_bytes']+=len(canonical(x).encode());t['verified']+=1;row['bytes'][m]=len(w)
            rows.append(row)
        cached+=g.counts['event_graph']
    return dict(totals=totals,cold=cold,cached=cached,rows=rows,actual_model_calls=0)
if __name__=='__main__':
    print(json.dumps(run(),indent=2))
