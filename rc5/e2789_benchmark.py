"""Versioned authored development benchmark. Keep outcomes including unsupported.
No model calls, no live execution. Prior E26 audits imported as historical evidence."""
import argparse,csv,json,itertools
from copy import deepcopy
from pathlib import Path
from collections import Counter
from rc5.canonical import canonical,compile_workflow
from rc5.clarification import digest
from rc5.e26_pipeline import manifest,compute_body,seal
from rc5.e28_workflow_wire import encode_record,decode_record,FORMATS
from rc5.e29_dependencies import native_project,signed_confirm,signed_handoff
from rc5.e24_benchmark import KEY,PUB
from rc5.extended_canonical import compile_extended
from rc5.context_review import quantity_review,reference_review
from rc4_workflow_carry_demo import OPS

# New author-specified expectations. No fitted output labels.
CLAUSES=[
 ('navaḥ devaḥ pustakam ānayati','single','kartā'),
 ('navam devaḥ pustakam ānayati','single','karma'),
 ('navā devaḥ pustakam ānayati','hold',None),
 ('nave devaḥ vane gacchati','ambiguous',None),
 ('deva, rāmaḥ phalam paṭhati','single',None),
 ('rāmaḥ sītayā saha vane gacchati','single',None),
 ('rāmaḥ sītayā vinā grāmam gacchati','single',None),
 ('navaḥ rāmaḥ sītayā saha grāmam gacchati','unsupported',None),
 ('rāmaḥ pustakam paṭhitum gacchati','unsupported',None),
 ('unknown rāmaḥ pustakam paṭhati','unsupported',None),
]
# Structured, interacting evidence challenges. Expected truth supplied separately.
GUARDS=[
 ({'all':[{'fact':'permit','is':True},{'any':[{'completed_step':'send','is':True},{'fact':'override','is':True}]}]},True),
 ({'any':[{'fact':'permit','is':False},{'all':[{'completed_step':'send','is':True},{'not':{'fact':'override','is':True}}]}]},True),
 ({'not':{'all':[{'fact':'permit','is':True},{'completed_step':'send','is':True}]}},False),
 ({'all':[{'fact':'permit','is':True},{'not':{'any':[{'completed_step':'send','is':False},{'fact':'override','is':True}]}}]},True),
]
BASE={'facts':{'permit':True,'override':False,'display':True},'outcomes':{'send':True,'other':False}}

def run():
 rows=[]
 def add(family,id,expected,actual,**kw):
  rows.append(dict(family=family,id=id,expected=expected,actual=actual,passed=canonical(expected)==canonical(actual),**kw))
 for i,(src,status,target) in enumerate(CLAUSES):
  r=compile_extended(src); targets=[c['extension'].get('target_role') for c in r['candidates']]
  # Only score target where a specific attachment is claimed; ambiguous retained cardinality separately.
  actual={'status':r['status'],'target':targets[0] if target is not None and len(targets)==1 else None}
  add('new_clause_challenge',f'C{i+1}',{'status':status,'target':target},actual,source=src,candidates=r['candidates'])
 # Fresh combinations of typed reference and quantified evidence; exercise non-final outcomes.
 for i,(m,vals,k,expected) in enumerate([
  ('exactly',[True,False,None,False],1,None),('exactly',[True,False,False,False],1,True),
  ('at_least',[True,None,False,True],2,True),('at_most',[True,None,False,True],1,False),
  ('all',[True,True,None,True],None,None),('any',[False,False,None,False],None,None),
  ('all',[True,None,False,True],None,False),('any',[True,None,False,False],None,True)]):
  ids=['receiptA','receiptB','receiptC','receiptD'];r=quantity_review(m,ids,dict(zip(ids,vals)),k)
  add('new_quantified_challenge',f'Q{i+1}',expected,r['truth'],mode=m,evidence=vals,count=k,report=r)
 for i,(obs,confirmed,status,surv) in enumerate([
  ({'draftA':{'type':'note','version':7},'draftB':{'type':'note','version':8}},None,'ambiguous',['draftA','draftB']),
  ({'draftA':{'type':'note','version':7},'draftB':{'type':'note','version':8}},'draftB','review_ready',['draftB']),
  ({'draftA':{'type':'note','version':7}},'draftA','hold',['draftA']),
  ({'draftA':{'type':'note','version':7},'draftB':{'type':'person','version':8}},'draftB','hold',['draftA'])]):
  r=reference_review(['draftA','draftB'],'note',obs,confirmed);add('new_reference_challenge',f'R{i+1}',[status,surv],[r['status'],r['surviving']],report=r)
 # Automatically discovered premises, no manually supplied dependency list.
 for i,(tree,truth) in enumerate(GUARDS):
  q='Confirm the intended conditional workflow?';runid=f'guard-{i+1}'
  rec=signed_confirm(q,'confirmed condition',runid,'v1',tree,BASE,KEY);anchor=digest(rec)
  facts,required,actual_truth=native_project(tree,BASE)
  add('guard_discovery',f'G{i+1}-base',{'truth':truth,'deps':sorted(['guard','facts:permit','outcomes:send']+([] if i==2 else ['facts:override']))},{'truth':actual_truth,'deps':sorted(required)},tree=tree)
  for mut,expected in [('same','reuse'),('irrelevant','reuse'),('permit','reask'),('outcome','reask'),('missing','hold'),('unknown','hold'),('tree','reask'),('stale','hold'),('tamper','hold'),('wrong_run','hold')]:
   snap=deepcopy(BASE);t=deepcopy(tree);env=deepcopy(rec);a=anchor;rid=runid
   if mut=='irrelevant':snap['facts']['display']=False;snap['outcomes']['other']=True
   if mut=='permit':snap['facts']['permit']=False
   if mut=='outcome':snap['outcomes']['send']=False
   if mut=='missing':del snap['facts']['permit']
   if mut=='unknown':snap['outcomes']['send']=None
   if mut=='tree':t={'not':t}
   if mut=='stale':a='0'*64
   if mut=='tamper':env['body']['record']['answer']='different'
   if mut=='wrong_run':rid='wrong'
   result=signed_handoff(env,PUB,a,q,rid,'v2',t,snap)
   add('guard_handoff',f'G{i+1}-{mut}',expected,result['decision'],report=result,tree=t,evidence=snap,mutation=mut)
 # Unsupported structural predicates explicitly hold rather than silently omit a dependency.
 rec=signed_confirm('Q','A','unsupported','1',GUARDS[0][0],BASE,KEY)
 for i,tree in enumerate([{'fact':'permit','is':1},{'fact':'permit','is':True,'extra':True},{'threshold':2}, {'all':[]}, {'any':[{'fact':'permit','is':True},{'unrecognized':True}]}]):
  r=signed_handoff(rec,PUB,digest(rec),'Q','unsupported','2',tree,BASE)
  add('unsupported_guard',f'U{i+1}','hold',r['decision'],tree=tree,report=r)
 # Signed workflow envelope benchmark. 22 existing cases, not independent.
 bytes_by=Counter(); workflow_rows=[]
 for e in manifest():
  if e['case'].get('group')!='workflow':continue
  b=compute_body(e);r=seal(b);id=e['case']['id'];sizes={};wires={}
  for f in FORMATS:
   try:
    w=encode_record(r,f);sizes[f]=len(w.encode());wires[f]=w; bytes_by[f]+=sizes[f]
    exact=canonical(decode_record(w,f,compute_body(e)))==canonical(b)
   except Exception as exc:
    add('workflow_transport',id+'-'+f,True,False,error=repr(exc));continue
   add('workflow_transport',id+'-'+f,True,exact,bytes=sizes[f],format=f)
   bad=deepcopy(b);bad['context_digest']='0'*64
   try:decode_record(w,f,bad);reject=False
   except (ValueError,TypeError,KeyError):reject=True
   add('workflow_context_rejection',id+'-'+f,True,reject)
  workflow_rows.append(dict(id=id,bytes=sizes,candidates=len(b['analysis']['candidates']),wires=wires))
 # Novel native workflow sources tested for candidate preservation; labels authored first.
 for i,(src,n) in enumerate([
 ('Have Sita share memoQ with Rama at 2027-04-03T09:00:00Z before 2027-04-03T10:00:00Z. Then have Rama read it at 2027-04-03T09:30:00Z after the share.',4),
 ('Have Sita share memoQ with Rama at 2027-04-03T09:00:00Z before 2027-04-03T10:00:00Z for this step only. Then have Rama read it at 2027-04-03T09:30:00Z after step 1 succeeds.',1),
 ('Have Rama read memoQ at 2027-04-03T09:00:00Z. Then have the same actor read memoR at 2027-04-03T09:30:00Z. Have Sita read memoQ at 2027-04-03T10:00:00Z.',1),
 ('Have Rama read memoQ at 2027-04-03T09:00:00Z.\n\nThen have the same actor read memoR at 2027-04-03T09:30:00Z.',0)]):
  r=compile_workflow(src,operations=OPS);add('new_workflow_challenge',f'W{i+1}',n,len(r['candidates']),source=src,status=r['status'],candidates=[x['ir'] for x in r['candidates']])
 return dict(classification='authored development only; no model inference; not independent holdout',checks=len(rows),passed=sum(x['passed'] for x in rows),by_family={f:{'checks':sum(x['family']==f for x in rows),'passed':sum(x['family']==f and x['passed'] for x in rows)} for f in sorted({x['family'] for x in rows})},workflow_envelope_bytes=dict(bytes_by),workflow_cases=workflow_rows,rows=rows)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',required=True,type=Path);a=p.parse_args();r=run();a.output.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');print({k:v for k,v in r.items() if k not in ('rows','workflow_cases')});print([(x['id'],x['expected'],x['actual']) for x in r['rows'] if not x['passed']]);raise SystemExit(r['passed']!=r['checks'])
