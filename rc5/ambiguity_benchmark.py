"""Synthetic native-engine ambiguity benchmark; no execution or independent claims."""
import json, math, argparse
from pathlib import Path
from core080.workflow_clarification_rc4 import dialogue, verify_dialogue
from rc4_workflow_carry_demo import OPS
from rc5.clarification import confirm, revalidate


def cases():
    for i in range(12):
        t=f'2026-12-{i+1:02d}T'
        share=f'Have Sita share noteB with Rama at {t}17:30:00Z'
        read=f'Then have Rama read it at {t}17:45:00Z after the share.'
        for scope in (['step1'],['step1','step2']):
            for needs in ([],['step1']):
                yield dict(id=f'{i+1:02d}-{len(scope)}-{len(needs)}',source=share+f' before {t}18:00:00Z. '+read,expected={'deadline_scope':scope,'success_trigger':needs},expected_initial=4,expected_at=t+'17:45:00Z')


def run():
    rows=[]
    for c in cases():
        row={**c,'pass':False,'classification':'synthetic_development'}
        try:
            r=dialogue(c['source'],operations=OPS); answers=[]; counts=[r['remaining_meanings']]; fields=[]
            while r['status']=='clarification_required' and len(answers)<8:
                q=r['question']; value=c['expected'][q['kind']]
                option=next(o for o in q['options'] if o['value']==value)
                fields.append(q['kind']); answers.append(dict(question_id=q['id'],option_id=option['id']))
                r=dialogue(c['source'],operations=OPS,answers=answers); counts.append(r['remaining_meanings'])
            p=r.get('paragraph',{}); steps=p.get('steps',[]); scopes=p.get('scopes',[])
            actual={'deadline_scope':next((s['targets'] for s in scopes if 'deadline' in s['set']),None),'success_trigger':steps[1].get('needs',[]) if len(steps)==2 else None}
            good=(counts==[4,2,1] and actual==c['expected'] and len(steps)==2 and steps[1]['at']==c['expected_at'] and r['status']=='confirm_interpretation' and verify_dialogue(r,answers=answers) and not r['executable_candidates'] and not r['authority_inferred'])
            row.update(pass_=good, status=r['status'],counts=counts,questions=fields,actual=actual,final_report=r,answers=answers);row['pass']=good
        except Exception as e: row['error']=repr(e)
        rows.append(row)
    handoffs=[]
    for row in rows:
        if not row['pass']: continue
        facts={'scope':row['actual']['deadline_scope'],'object':{'id':'noteB','version':1},'needs':row['actual']['success_trigger'],'unrelated':0}
        required=['scope','object','needs']; record=confirm('Confirm scope and dependency?',row['actual'],'run-'+row['id'],'v1',facts,required)
        for label,patch,remove,expected in [('unchanged',{},None,'reuse'),('unrelated',{'unrelated':1},None,'reuse'),('changed_scope',{'scope':['step2']},None,'reask'),('changed_object',{'object':{'id':'noteB','version':2}},None,'reask'),('missing_evidence',{},'object','hold')]:
            f=facts|patch
            if remove: del f[remove]
            result=revalidate(record,question=record['question'],run_id=record['run_id'],plan_version='v2',facts=f,required=required)
            handoffs.append(dict(id=row['id']+'-'+label,expected=expected,result=result,passed=result['decision']==expected and not result['authorized'] and not result['executed']))
    return dict(classification='synthetic development; RC4 native dialogue plus RC5 structured handoff prototype; not independent or a comparator trial',cases=rows,handoffs=handoffs,summary=dict(cases=len(rows),passed=sum(r['pass'] for r in rows),handoffs=len(handoffs),handoffs_passed=sum(r['passed'] for r in handoffs),initial_candidate_sum=sum(r.get('counts',[0])[0] for r in rows),final_candidate_sum=sum(r.get('counts',[0])[-1] for r in rows),questions=sum(len(r.get('questions',[])) for r in rows)))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=run();a.output.write_text(json.dumps(r,indent=2,ensure_ascii=False)+'\n');print(json.dumps(r['summary']));raise SystemExit(not (r['summary']['passed']==r['summary']['cases'] and r['summary']['handoffs_passed']==r['summary']['handoffs']))
