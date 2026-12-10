"""Matched runtime-call accounting; independent cold verification excluded from both totals."""
import json,time
from unittest.mock import patch
from rc5 import e423_workflow as w
from rc5.e424_cache import CachedWorkflow
from rc5.test_e424_cache import BASE,case,KEY,PUB

def workflow(engine,x,head):
    h=[]
    for label in w.plan(x)[0]:
        a=engine.permit(x,label,'s',head,h,PUB,PUB,KEY)
        r=engine.execute(x,label,'s',head,h,a,PUB,PUB,KEY)
        h.append(dict(permit=a,result=r))
    return h,engine.certify(x,'s',head,h,PUB,PUB,KEY)

def benchmark():
    rows=[]
    for i,new in [(0,'(multiply 8 5)'),(1,'(add 8 3)'),(2,'(add @e1 11)'),(3,'(subtract @e3 @e2)')]:
        c=CachedWorkflow(); modified=BASE.copy();modified[i]=new
        for phase,expr in [('initial',BASE),('changed',modified),('unchanged',modified)]:
            x=case(expr); head=f'{i}-{phase}'
            with patch.object(w.runtime,'run',wraps=w.runtime.run) as f:
                t=time.perf_counter();h,r=workflow(w,x,head); cold=time.perf_counter()-t; n=f.call_count
            with patch.object(w.runtime,'run',wraps=w.runtime.run) as f:
                t=time.perf_counter();hh,rr=workflow(c,x,head); warm=time.perf_counter()-t; k=f.call_count
            assert (h,r)==(hh,rr) and w.verify(rr,x,'s',head,hh,PUB,PUB,PUB)
            rows.append(dict(changed_event=i+1,phase=phase,original_calls=n,cached_calls=k,original_seconds=cold,cached_seconds=warm,exact=True,results=r['body']['results']))
    return dict(rows=rows,original_calls=sum(r['original_calls'] for r in rows),cached_calls=sum(r['cached_calls'] for r in rows),original_seconds=sum(r['original_seconds'] for r in rows),cached_seconds=sum(r['cached_seconds'] for r in rows))
if __name__=='__main__':print(json.dumps(benchmark(),indent=2,ensure_ascii=False))
