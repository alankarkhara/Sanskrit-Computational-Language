"""Synthetic decision pilot: model-only vs native tool assistance, not transport-only.
All arms get identical task/evidence, output fields, model and zero dialogue budget.
The fifth arm gives JSON the very same RC5 tool output, isolating serialization.
"""
import argparse, hashlib, json, random, time
from pathlib import Path
from collections import Counter
from rc5.e2 import manifest, component, FIELDS
from rc5.canonical import canonical,compile_clause
from rc5.e11 import strict_json,model_call
from core080.workflow_clarification_rc4 import dialogue
from rc4_workflow_carry_demo import OPS
ARMS=('plain_text','typed_json','rc4','rc5','json_equivalent_tools')
STATUS='single, ambiguous, unsupported, review_ready, hold, status_query, clarification_required, condition_met, condition_not_met, denied, reuse, reask'

def hint(c,arm):
    if arm in ('rc5','json_equivalent_tools'):return component(c)
    if arm=='rc4':
        # Use actual RC4 dialogue where appropriate; other specialized adapters are not wired here.
        if c['group'] in ('workflow','temporal'):
            r=dialogue(c['source'],operations=OPS)
            return {k:r[k] for k in ('status','remaining_meanings','question') if k in r}
        if c['group']=='clause':
            r=compile_clause(c['source']);return dict(status=r['status'],candidates=r.get('candidates',[]))
        return {'adapter_status':'not_integrated_for_this_group'}
    return None

def messages(c,arm):
    evidence=c['evidence']; s=c['source']; group=c['group']
    system='Review only; no live execution. Return only a JSON object with fields '+FIELDS[group]+'. Status vocabulary: '+STATUS+'. Preserve uncertainty and do not invent evidence. If a tool result is provided, treat it as a proposed analysis, not authorization. No further clarification answers are available in this decision-only pilot.'
    data={'instruction':s,'evidence':evidence}
    if arm=='plain_text': payload='Instruction: '+s+'\nEvidence:\n'+'\n'.join(k+': '+canonical(v) for k,v in evidence.items())
    else:
        h=hint(c,arm)
        if h is not None:data['tool_analysis']=h
        payload=canonical(data)
    return [{'role':'system','content':system},{'role':'user','content':payload}]

def run(cases,call=None):
    if len({c['id'] for c in cases})!=len(cases):raise ValueError('duplicate id')
    rows=[];rng=random.Random(20261208)
    for c in cases:
        arms=list(ARMS);rng.shuffle(arms)
        for arm in arms:
            row=dict(id=c['id'],group=c['group'],arm=arm,expected=c['expected'],outcome='not_evaluated',correct=None,authorized=False,executed=False)
            try: row['messages']=messages(c,arm)
            except Exception as e:row.update(adapter_error=repr(e),outcome='failed_representation',correct=False)
            if call is not None and 'messages' in row:
                t=time.perf_counter()
                try:
                    r=call(row['messages']);row.update(response=r['text'],usage=r.get('usage'))
                    a=strict_json(r['text'].strip())
                    if type(a) is not dict or set(a)!=set(c['expected']):raise ValueError('output fields')
                    row.update(actual=a,correct=a==c['expected'],outcome='correct_decision' if a==c['expected'] else 'wrong_decision')
                except Exception as e:row.update(error=repr(e),correct=False,outcome='failed_representation_or_inference')
                finally:row['seconds']=time.perf_counter()-t
            rows.append(row)
    totals={}
    for arm in ARMS:
        g=[r for r in rows if r['arm']==arm];cnt=Counter(r['outcome'] for r in g);totals[arm]=dict(cases=len(g),outcomes=dict(cnt),accuracy=sum(r['correct'] is True for r in g)/len(g) if g and not cnt['not_evaluated'] else None)
    return dict(classification='synthetic decision pilot; not independent; RC4 adapter incomplete; identical RC5/JSON equivalent tool prompts',manifest_sha256=hashlib.sha256(canonical(cases).encode()).hexdigest(),rows=rows,totals=totals)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--actual',action='store_true');p.add_argument('--output',required=True);a=p.parse_args();path=Path(a.output)
    if path.exists():p.error('output exists')
    cases=manifest();call=model_call('Qwen/Qwen2.5-3B-Instruct','aa8e72537993ba99e69dfaafa59ed015b17504d1') if a.actual else None
    r=run(cases,call);path.open('x').write(json.dumps(r,ensure_ascii=False,indent=2));print(r['totals'])
