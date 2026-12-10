"""Synthetic development controls, no independent effectiveness claim."""
import json,argparse,itertools,copy
from pathlib import Path
from rc5.clause import interpret
from rc5.advanced import calculation_review,receipt,replay

def run():
    rows=[]
    def add(family,source,expected,actual,trace=None):
        rows.append(dict(id=f'A{len(rows)+1:03}',family=family,source=source,expected=expected,actual=actual,passed=expected==actual,trace=trace))
    for actor,forms in [('sītā',('rāmam','rāmeṇa','rāmāt')),('rāmaḥ',('devam','devena','devāt'))]:
        for form in forms:
            for goal,verb in [('grāmam','gacchati'),('pustakam','paṭhati')]:
                for parts in itertools.permutations((actor,form+' vinā',goal,verb)):
                    source=' '.join(parts);r=interpret(source)
                    add('exclusion_case',source,['single','excluded_participant'],[r['status'],r['surviving'][0]['attachment'] if len(r['surviving'])==1 else None],r)
    for source in ('sītā rāmasya vinā grāmam gacchati','vinā sītā rāmeṇa grāmam gacchati','sītā rāmeṇa vinā vinā gacchati','sītā rāmeṇa vinā pustakam dadāti','sītā xyz vinā grāmam gacchati'):
        r=interpret(source);add('exclusion_negative',source,'unsupported',r['status'],r)
    for op in ('add','subtract','multiply','divide'):
        for a,b in [(8,2),(-3,2),(0,2)]:
            req=dict(actor='Sita',object='calcA',version='v1',operation=op,a=a,b=b)
            expected=str({'add':a+b,'subtract':a-b,'multiply':a*b,'divide':__import__('fractions').Fraction(a,b)}[op])
            r=calculation_review(req,True);add('exact_preview',req,['review_ready',expected,False,False],[r['status'],r.get('preview'),r['authorized'],r['executed']],r)
            for missing in ('a','b'):
                q=req.copy();del q[missing];r=calculation_review(q,True);add('missing_operand',q,['clarification_required',[missing],False],[r['status'],r.get('missing'),r['executed']],r)
            for permission,status in [(False,'denied'),(None,'hold')]:
                q=req.copy();del q['a'];r=calculation_review(q,permission);add('authority',q,[status,False,False],[r['status'],r['authorized'],r['executed']],r)
            rec=receipt(req,True);add('replay',req,True,replay(rec,req,True))
            for field,value in [('actor','Rama'),('object','calcB'),('version','v2'),('a',a+1)]:
                add('replay_context_change',dict(req,**{field:value}),False,replay(rec,dict(req,**{field:value}),True))
            tampered=copy.deepcopy(rec);tampered['report']['preview']='999';add('replay_tamper',req,False,replay(tampered,req,True))
    for a,b,status in [(1,0,'hold'),(True,2,'unsupported'),(1.5,2,'unsupported'),(2,None,'clarification_required')]:
        q=dict(actor='Sita',object='calcA',version='v1',operation='divide',a=a,b=b);r=calculation_review(q,True);add('domain_control',q,status,r['status'],r)
    summary={}
    for row in rows:
        s=summary.setdefault(row['family'],dict(cases=0,passed=0));s['cases']+=1;s['passed']+=row['passed']
    return dict(classification='synthetic development only',total=len(rows),passed=sum(r['passed'] for r in rows),summary=summary,rows=rows)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=run();a.output.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k!='rows'},indent=2));raise SystemExit(r['passed']!=r['total'])
