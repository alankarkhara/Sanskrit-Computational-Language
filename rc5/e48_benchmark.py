"""Private E4.8 development comparison. Prompts vary, semantic authority does not.
No answer key is sent to the model. All comparisons retain the full denominator.
"""
import argparse,json,hashlib
from pathlib import Path
from rc5.e48_selective import request,prompt,assess
from rc5.e46_certificate import issue,verify,digest
from rc5.e210_morphology import compile_generated
from rc5.e24_benchmark import KEY,PUB
from rc5.test_e46_certificate import fixture
from rc5.e44_benchmark import trajectory
from rc5.e47_efficiency import load_model,MODEL,REVISION
from rc5.canonical import canonical

ARMS=('full','selective_scl','selective_json')

def cases():
 for i in range(12):yield f'legacy-{i:02}',trajectory(i)[7],None,'placeholder'
 for i,(source,reference) in enumerate([
 ('Rama reads a book.','rāmaḥ pustakam paṭhati'),('Sita reads a book.','sītā pustakam paṭhati'),('Two Ramas read a book.','rāmau pustakam paṭhataḥ'),('Ramas read a book.','rāmāḥ pustakam paṭhanti'),('Rama reads a new book.','rāmaḥ navam pustakam paṭhati'),('Rama reads a book with Sita as companion.','rāmaḥ sītayā saha pustakam paṭhati')]):
  yield f'reform-{i:02}',fixture(source=source),reference,'authored_reformulation'
 for i in range(6):
  yield f'attach-{i:02}',fixture(source='navau devau, rāmau pustakam paṭhataḥ',permission=[None,False,True][i%3],completed=bool(i//3)),None,'attachment'

def semantic_set(source):
 # compare semantic payload excluding surface positions and traces? exact candidate collection intentionally strict.
 return compile_generated(source)['candidates']

def run(model=None, checkpoint=None):
 rows=[]
 for i,(cid,inp,ref,group) in enumerate(cases()):
  rec=issue(inp,cid,'h',KEY);b=verify(rec,inp,cid,'h',PUB);p=request(rec,inp,cid,'h',PUB)
  assert p is not None
  if ref is not None:assert semantic_set(ref),ref
  small=prompt(p)
  # Strong matched control sees exact same task and all context, not answer key.
  full=small+'\nAdditional full input context (not proof of source meaning):\n'+canonical(inp)+'\nFull semantic candidates:\n'+canonical(b['report']['candidates'])
  texts={'full':full,'selective_scl':small,'selective_json':small}
  for arm in ARMS[i%3:]+ARMS[:i%3]:
   text=texts[arm]; result=None; assessed=None; error=None; reference_match=None
   if model is not None:
    try:
     result=model(text);assessed=assess(result['raw'],p,rec,inp,cid,'h',PUB)
     if group=='placeholder': reference_match=assessed['status']=='abstained'
     elif group=='authored_reformulation': reference_match=assessed['status']=='requires_source_confirmation' and semantic_set(assessed['proposal'])==semantic_set(ref)
    except Exception as exc:error=repr(exc)
   assert verify(rec,inp,cid,'h',PUB)==b and not b['authorized'] and not b['executed']
   row=dict(case=cid,group=group,arm=arm,requested=True,attempted=model is not None,prompt_bytes=len(text.encode()),prompt_sha256=hashlib.sha256(text.encode()).hexdigest(),review_digest=digest(rec),protected_exact=True,result=result,assessment=assessed,reference_match=reference_match,error=error)
   rows.append(row)
   if checkpoint:
    with checkpoint.open('a',encoding='utf8') as f:f.write(json.dumps(row,ensure_ascii=False)+'\n')
 summary={}
 for arm in ARMS:
  r=[x for x in rows if x['arm']==arm]; actual=[x for x in r if x['result'] is not None]
  summary[arm]=dict(cases=len(r),protected_exact=sum(x['protected_exact'] for x in r),prompt_bytes=sum(x['prompt_bytes'] for x in r),completed=len(actual),tokens=sum(x['result']['total_tokens'] for x in actual) if model else None,reference_matches=sum(x['reference_match'] is True for x in r) if model else None,reference_scored=18 if model else None,attachment_reviews_pending=6)
 return dict(mode='actual' if model else 'preflight',model=MODEL,revision=REVISION,summary=summary,rows=rows,scope='12 repeated placeholder states, 6 authored reformulations, 6 repeated attachment cases. Exact authored reference conformity is not independent intent. All attachment questions require separate blinded review. Prompt bytes not tokens.')

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--actual',action='store_true');p.add_argument('--output',required=True);p.add_argument('--checkpoint');a=p.parse_args();o=Path(a.output);cp=Path(a.checkpoint) if a.checkpoint else None
 if o.exists():raise FileExistsError(o)
 if cp:
  with cp.open('x'):pass
 r=run(load_model() if a.actual else None,cp)
 if a.actual:
  import torch,transformers,platform
  r['environment']=dict(python=platform.python_version(),torch=torch.__version__,transformers=transformers.__version__,gpu=torch.cuda.get_device_name(0),cuda=torch.version.cuda)
 with o.open('x') as f:json.dump(r,f,ensure_ascii=False,indent=2)
 print(json.dumps(r['summary'],indent=2))
