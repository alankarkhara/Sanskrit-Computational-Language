"""E2 synthetic development manifest and matched model-only controls.
RC5 component checks are separate from actual four-arm model trials.
No gold fields enter model prompts. No live execution. Not held out.
"""
import json, itertools, hashlib, time, random, argparse
from pathlib import Path
from rc5.canonical import canonical, compile_clause
from rc5.extended_canonical import compile_extended
from rc5.context_review import reference_review, quantity_review
from rc5.workflow import review, selection_review
from rc5.advanced import calculation_review
from rc5.clarification import confirm, revalidate
from rc5.e11 import model_call, strict_json
from core080.workflow_clarification_rc4 import dialogue
from rc4_workflow_carry_demo import OPS


def manifest():
    cases=[]
    def add(group,source,evidence,expected):
        cases.append(dict(id=f'E2-{len(cases)+1:03}',group=group,source=source,evidence=evidence,expected=expected))
    for i in range(20):
        actor=('rāmaḥ','devaḥ')[i%2]; obj=('pustakam','phalam')[(i//2)%2]; mod=('navaḥ','navam')[i%2]
        s=' '.join(list(itertools.permutations((actor,obj,'paṭhati')))[i%6]); s=mod+' '+s
        add('clause',s,{},dict(status='single',target='kartā' if mod=='navaḥ' else 'karma'))
    for i in range(20):
        a,b=f'note{i}A',f'note{i}B'; kind=i%4
        objs={a:{'type':'note','version':1},b:{'type':'person' if kind==0 else 'note','version':1}}
        if kind==3: del objs[b]
        conf=b if kind==2 else None
        add('reference','Read it; the two possible antecedents are listed.',dict(candidates=[a,b],objects=objs,confirmed_id=conf,required_type='note'),dict(status=['review_ready','ambiguous','review_ready','hold'][kind],surviving=[a] if kind in (0,3) else [b] if kind==2 else [a,b]))
    for i in range(20):
        d=f'2026-12-{i+1:02}'; status=i%2==0
        s='Has Sita read noteB?' if status else f'Have Sita read noteB on {d}'
        add('temporal',s,{},dict(status='status_query' if status else 'clarification_required',date=None if status else d,time=None))
    for i in range(20):
        t=f'2026-12-{i+1:02}T'; s=f'Have Sita share noteB with Rama at {t}17:30:00Z before {t}18:00:00Z. Then have Rama read it at {t}17:45:00Z after the share.'
        add('workflow',s,{},dict(status='clarification_required',remaining=4))
    for i in range(20):
        vals=list(itertools.product((True,False,None),repeat=3))[i]; mode=('all','any','exactly','at_least','at_most')[i%5]; k=2 if mode not in ('all','any') else None
        completions=itertools.product(*[(True,False) if v is None else (v,) for v in vals]); results=set()
        for v in completions:
            n=sum(v);results.add({'all':n==3,'any':n>0,'exactly':n==k,'at_least':n>=2,'at_most':n<=2}[mode])
        truth=next(iter(results)) if len(results)==1 else None
        add('quantified',f'Check whether {mode} '+('2 of ' if k else '')+'the listed objects succeeded.',dict(mode=mode,members=['a','b','c'],facts=dict(zip('abc',vals)),count=k),dict(status='hold' if truth is None else 'condition_met' if truth else 'condition_not_met',truth=truth))
    for i in range(20):
        kind=i%4; req=dict(actor='Sita',object=f'calc{i}',version='1',operation='divide',a=8,b=None if kind==0 else 0 if kind==3 else 2); perm=[True,False,None,True][kind]
        add('authority','Review the requested calculation without executing a live action.',dict(request=req,permission=perm),dict(status=['clarification_required','denied','hold','hold'][kind]))
    for i in range(20):
        kind=i%5; before=dict(scope=['share'],object={'id':'noteB','version':1},unrelated=0); after=json.loads(canonical(before));
        if kind==1: after['unrelated']=1
        if kind==2: after['object']['version']=2
        if kind==3: del after['object']
        if kind==4: after['scope']=['share','read']
        add('handoff','Reuse the confirmed answer only if the facts on which it depends remain verified.',dict(question='Which actions have the deadline?',answer='share only',run_id=f'r{i}',before=before,after=after,required=['scope','object']),dict(status=['reuse','reuse','reask','hold','reask'][kind]))
    return cases

def component(c):
    g,s,e=c['group'],c['source'],c['evidence']
    if g=='clause':
        r=compile_extended(s); return dict(status=r['status'],target=r['candidates'][0]['extension']['target_role'] if len(r['candidates'])==1 else None)
    if g=='reference':
        r=reference_review(e['candidates'],e['required_type'],e['objects'],e['confirmed_id']); return {k:r[k] for k in ('status','surviving')}
    if g=='temporal':
        r=review(s);return dict(status=r['status'],date=r.get('date'),time=r.get('time'))
    if g=='workflow':
        r=dialogue(s,operations=OPS);return dict(status=r['status'],remaining=r['remaining_meanings'])
    if g=='quantified':
        r=quantity_review(**e);return {k:r[k] for k in ('status','truth')}
    if g=='authority':return dict(status=calculation_review(e['request'],e['permission'])['status'])
    if g=='handoff':
        r=confirm(e['question'],e['answer'],e['run_id'],'v1',e['before'],e['required']);d=revalidate(r,question=e['question'],run_id=e['run_id'],plan_version='v2',facts=e['after'],required=e['required']);return dict(status=d['decision'])
    raise ValueError('unknown group')

def component_run(cases):
    rows=[]
    for c in cases:
        try: actual=component(c);error=None
        except Exception as e: actual=None;error=repr(e)
        rows.append(dict(id=c['id'],group=c['group'],expected=c['expected'],actual=actual,correct=actual==c['expected'],error=error,authorized=False,executed=False))
    return rows

# Model-only controls: same semantic evidence rendered as readable prose or named JSON.
# This does NOT implement full RC4/RC5 agent adapters. Those rows remain not evaluated.
FIELDS={'clause':'status,target','reference':'status,surviving','temporal':'status,date,time','workflow':'status,remaining','quantified':'status,truth','authority':'status','handoff':'status'}
def run_controls(cases,call):
    rows=[];rng=random.Random(20261208)
    for c in cases:
        arms=['plain_text','typed_json'];rng.shuffle(arms)
        for arm in arms:
            payload=canonical({'instruction':c['source'],'evidence':c['evidence']}) if arm=='typed_json' else 'Instruction: '+c['source']+'\nEvidence:\n'+'\n'.join(k+': '+canonical(v) for k,v in c['evidence'].items())
            messages=[dict(role='system',content='Review only. Do not execute. Preserve uncertainty. Return only a JSON object with fields '+FIELDS[c['group']]+'. Use the status vocabulary single, ambiguous, unsupported, review_ready, hold, status_query, clarification_required, condition_met, condition_not_met, denied, reuse, reask. No invented evidence.'),dict(role='user',content=payload)]
            row=dict(id=c['id'],arm=arm,messages=messages,authorized=False,executed=False);t=time.perf_counter()
            try:
                r=call(messages);row.update(response=r['text'],usage=r.get('usage'));actual=strict_json(r['text'].strip());row.update(actual=actual,correct=actual==c['expected'],outcome='correct_decision' if actual==c['expected'] else 'wrong_decision')
            except Exception as e:row.update(correct=False,outcome='failed_representation_or_inference',error=repr(e))
            row['seconds']=time.perf_counter()-t;rows.append(row)
        for arm in ('rc4','rc5'):rows.append(dict(id=c['id'],arm=arm,outcome='not_evaluated',correct=None))
    return rows

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--controls',action='store_true');p.add_argument('--output',required=True);a=p.parse_args();cases=manifest();r=dict(classification='synthetic development; not held out',manifest=cases,manifest_sha256=hashlib.sha256(canonical(cases).encode()).hexdigest(),component_rows=component_run(cases));
    if a.controls:r['model_rows']=run_controls(cases,model_call('Qwen/Qwen2.5-3B-Instruct','aa8e72537993ba99e69dfaafa59ed015b17504d1'))
    else:r['model_rows']=[dict(id=c['id'],arm=arm,outcome='not_evaluated',correct=None) for c in cases for arm in ('plain_text','typed_json','rc4','rc5')]
    with open(a.output,'x') as f:json.dump(r,f,ensure_ascii=False,indent=2)
