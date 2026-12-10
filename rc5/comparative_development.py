"""Controlled RC4/RC5 component contrast, not an independent four-arm trial."""
import json, copy
from pathlib import Path
from rc4_workflow_carry_demo import OPS,snapshot
from rc4_workflow_clarification_demo import MULTI
from core080.workflow_clarification_rc4 import dialogue
from rc5.workflow import record_answer,handoff
from rc5.score import score

def run():
    cases=[]; obs=[]
    for day in range(1,13):
        source=MULTI.replace('2026-12-07',f'2026-12-{day:02}')
        before=snapshot(); q=dialogue(source,operations=OPS)['question']
        answer={'question_id':q['id'],'option_id':'option1'}
        record=record_answer(source,'option1',f'run-{day}','v1',before,operations=OPS)
        for change,expected in [('same','reuse'),('unrelated','reuse'),('note','reask'),('missing','hold'),('deadline','reask')]:
            current=copy.deepcopy(before); src=source
            if change=='unrelated': current['objects']['noteA']['state']['text']='unrelated revision'
            if change=='note': current['objects']['noteB']['state']['text']='relevant revision'
            if change=='missing': del current['objects']['noteB']
            if change=='deadline': src=src.replace('18:00:00Z','18:01:00Z')
            i=f'{day:02}-{change}'
            cases.append(dict(id=i,source=src,original_source=source,change=change,expected=expected,reuse_expected='reuse' if expected=='reuse' else 'invalidate',classification='synthetic_development',before=before,after=current,original_answer=answer))
            try:
                replay=dialogue(src,operations=OPS,answers=[answer]); decision='reuse'; trace=replay
            except ValueError as e:
                decision='reask'; trace={'error':str(e)}
            r=handoff(record,src,f'run-{day}','v2',current,operations=OPS)
            for arm,d,t in [('rc4',decision,trace),('rc5',r['decision'],r)]:
                # Component decision correctness is not usable-plan correctness.
                obs.append(dict(id=i,arm=arm,decision=d,expected=expected,decision_correct=d==expected,reuse_decision=d,outcome='not_evaluated',trace=t))
    result=score(cases,obs)
    summary={a:{'cases':len(cases),'correct_component_decisions':sum(o['decision_correct'] for o in obs if o['arm']==a),'stale_reuse':result['arms'][a]['stale_reuse'],'needless_reasking':result['arms'][a]['needless_reasking']} for a in ('rc4','rc5')}
    return dict(classification='synthetic component contrast; RC4 dialogue replay is not full RC4 plan review; no plain-text or JSON agents evaluated',summary=summary,cases=cases,observations=result['rows'],plan_metrics=result['arms'])
if __name__=='__main__':
    r=run(); Path('rc5/comparative_development_results.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');print(json.dumps(r['summary'],indent=2))
