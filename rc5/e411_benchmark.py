"""Matched signed paragraph reconstruction; reference is executable, not human intent."""
from rc5.e411_paragraph import *
from rc5.test_e411_paragraph import fixture
from rc5.e24_benchmark import KEY,PUB

def run():
 rows=[];counts={};modes=('full','scl_recipe','json_recipe')
 for lang,scope in product(('english','iast'),('both actions','giving only','reading only')):
  x=fixture(first='Rāma gives a book to Sītā' if lang=='english' else 'rāmaḥ sītāyai pustakam dadāti',scope=scope,amb=True);s=lang+scope;g=ParagraphGraph();h=[];states=[(deepcopy(x),[])]
  h.append(answer(x,s,'0',h,digest(h),PUB,KEY,['s','1']));states.append((deepcopy(x),deepcopy(h)))
  ev=review(x,s,'1',h,digest(h),PUB)['candidates'][0]['semantic']['events']
  for p,c,late in [(None,None,False),(False,True,False),(True,False,False),(True,True,False),(True,True,True)]:
   y=deepcopy(x);y['evidence']={digest(ev[0]):dict(permission=True,approval=True,completed=c),digest(ev[1]):dict(permission=p,approval=True,completed=None)}
   if late:y['now']='2026-12-11T12:00:00-08:00'
   states.append((y,deepcopy(h)))
  for i,(y,hh) in enumerate(states):
   head=str(i);anchor=digest(hh);b=review(y,s,head,hh,anchor,PUB,graph=g);assert b==review(y,s,head,hh,anchor,PUB);rec=dict(body=b,signature=sign(KEY,b));context=len(canonical(dict(inputs=y,session=s,head=head,history=hh,anchor=anchor)).encode())
   for mode in modes:
    w=encode(rec,mode);assert receive(w,mode,y,s,head,hh,anchor,PUB)==rec
    rows.append(dict(trajectory=s,state=i,mode=mode,wire_bytes=len(w),context_bytes=context,combined_bytes=len(w)+context,exact=True))
  counts[s]=g.counts
 return dict(rows=rows,node_counts=counts,totals={m:{k:sum(r[k] for r in rows if r['mode']==m) for k in ('wire_bytes','context_bytes','combined_bytes')} for m in modes})
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('--output',required=True);a=p.parse_args();r=run()
 with open(a.output,'x') as f:json.dump(r,f,indent=2)
 print(json.dumps({k:v for k,v in r.items() if k!='rows'},indent=2))
