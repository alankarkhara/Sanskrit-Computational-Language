"""Constructed paired benchmark; not inference or independent holdout."""
from rc5.test_e413_native import fixture
from rc5.e413_native import *
from rc5.e24_benchmark import KEY,PUB
from itertools import product
import pathlib

def run():
    rows=[];counts={};modes=('full','scl_recipe','json_recipe')
    for size in (2,4,8,16,32):
        x=fixture();x['source']+=''.join(f'\ne{i}: sītā pustakam paṭhati.' for i in range(3,size+1))
        for i in range(3,size+1):x['metadata'][f'e{i}']={'links':{'actor':'e2.actor','object':'e2.object'},'guard':{'completed':f'e{i-1}'}}
        g=NativeGraph();events=g.evaluate(x)['candidates'][0]['events'];assert len(events)==size
        for idx,(p,c,n) in enumerate(product((True,False,None),(True,False,None),(None,'2026-12-09T12:00:00-08:00','2026-12-11T12:00:00-08:00'))):
            x['now']=n;x['receipts']={digest(e):{'permission':p,'completed':c} for e in events}
            fresh=NativeGraph().evaluate(x);assert fresh==g.evaluate(x);head=f'{size}:{idx}'
            rec=issue(x,'benchmark',head,KEY)
            for mode in modes:
                w=encode(rec,mode);assert receive(w,mode,x,'benchmark',head,PUB)==rec
                rows.append(dict(size=size,state=idx,mode=mode,wire_bytes=len(w),context_bytes=len(canonical(x).encode()),exact=True))
        counts[size]=g.counts
    totals={m:{k:sum(r[k] for r in rows if r['mode']==m) for k in ('wire_bytes','context_bytes')} for m in modes}
    return dict(rows=rows,totals=totals,cache_counts=counts,actual_model_calls=0)
if __name__=='__main__':
    out=run();pathlib.Path('rc5/e413_results.json').write_text(json.dumps(out,indent=2));print(out['totals'],out['cache_counts'],len(out['rows']))
