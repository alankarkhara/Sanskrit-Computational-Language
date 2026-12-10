"""Matched semantic control for clarification records; not a model trial."""
import json, copy
from pathlib import Path
from rc5.clarification import confirm, revalidate

def validate(record, current):
    if record.get('state') != 'confirmed_clarification':
        return {'decision':'hold','authorized':False,'executed':False}
    return revalidate(record, **current)

def run():
    rows=[]
    for family in ('deadline_scope','note_version','reviewed_selection'):
        for change in ('same','unrelated','changed','missing','run_changed','question_changed','dependency_added'):
            facts={family:{'value':'original'},'unrelated':0}
            record=confirm('Confirm '+family,'yes','run1','v1',facts,[family])
            current=dict(question=record['question'],run_id='run1',plan_version='v2',facts=copy.deepcopy(facts),required=[family])
            expected='reuse'
            if change=='unrelated': current['facts']['unrelated']=1
            if change=='changed': current['facts'][family]={'value':'changed'}; expected='reask'
            if change=='missing': del current['facts'][family]; expected='hold'
            if change=='run_changed': current['run_id']='run2'; expected='hold'
            if change=='question_changed': current['question']='Different question'; expected='reask'
            if change=='dependency_added': current['required'].append('unrelated'); expected='reask'
            wire=json.dumps(record,ensure_ascii=False,separators=(',',':'),allow_nan=False)
            native=validate(record,current)
            typed=validate(json.loads(wire),current)
            rows.append(dict(id=family+'-'+change,expected=expected,rc5=native,typed_json_equivalent=typed,match=native==typed,correct=native['decision']==expected and typed['decision']==expected,json_bytes=len(wire.encode())))
    return dict(classification='synthetic semantic equivalence control; shared validator, no independent agents or natural language interpretation',cases=len(rows),matched=sum(r['match'] for r in rows),correct=sum(r['correct'] for r in rows),rows=rows)

if __name__=='__main__':
    r=run(); Path('rc5/json_equivalence_results.json').write_text(json.dumps(r,indent=2)+'\n'); print({k:v for k,v in r.items() if k!='rows'}); assert r['correct']==r['matched']==r['cases']
