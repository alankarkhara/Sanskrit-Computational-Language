"""Controlled development contrasts; no real-data or comparator efficacy claim."""
import argparse,json,itertools,copy
from pathlib import Path
from rc5.clause import interpret
from rc5.workflow import review,record_answer,handoff,selection_review
from rc4_workflow_carry_demo import OPS,snapshot
from rc4_workflow_clarification_demo import MULTI
from grammar.clause_roles_rc4 import analyze_clause,ClauseRoleError

def run():
    rows=[]
    def add(family,source,expected,actual,ok,**extra):
        rows.append(dict(id=f'D{len(rows)+1:04}',family=family,source=source,expected=expected,actual=actual,passed=bool(ok),**extra))
    for adj,noun,role in [('navaḥ','rāmaḥ','kartā'),('navam','rāmaḥ','karma'),('navā','sītā','kartā'),('navam','sītā','karma')]:
        for words in itertools.permutations((adj,noun,'pustakam','paṭhati')):
            s=' '.join(words);r=interpret(s);a=[x['modifier_role'] for x in r['surviving']];add('agreement',s,[role],a,a==[role],initial=len(r['initial']),final=len(r['surviving']),trace=r)
    for words in itertools.permutations(('nave','rāmaḥ','vane','gacchati')):
        s=' '.join(words);r=interpret(s);a=sorted(x['modifier_role'] for x in r['surviving']);add('surviving_ambiguity',s,['adhikaraṇa','karma'],a,a==['adhikaraṇa','karma'],initial=len(r['initial']),final=len(r['surviving']),trace=r)
    for name in ('rāma,','bāla,','sīte,'):
        for words in itertools.permutations((name,'devaḥ','pustakam','paṭhati')):
            s=' '.join(words);r=interpret(s);a=[x['attachment'] for x in r['surviving']];add('direct_address',s,['address'],a,a==['address'],trace=r)
    for subject,companion,lemma in [('rāmaḥ','sītayā','sītā'),('sītā','rāmeṇa','rāma'),('devaḥ','sītayā','sītā')]:
        for parts in itertools.permutations((subject,companion+' saha','grāmam','gacchati')):
            s=' '.join(parts);r=interpret(s);a=[(x['attachment'],x['companion']) for x in r['surviving']];expected=[('companion',lemma)];add('accompaniment',s,expected,a,a==expected,trace=r)
    for s,expected in [('navā rāmaḥ pustakam paṭhati','hold'),('rāmaḥ pustakam paṭhati','single'),('xyz rāmaḥ paṭhati','unsupported'),('rāma, bāla, devaḥ pustakam paṭhati','unsupported')]:
        r=interpret(s);add('clause_control',s,expected,r['status'],r['status']==expected,trace=r)
    for actor,obj in itertools.product(('Sita','Rama','Maya'),('noteA','noteB','memo')):
        for tail in ('',' on 2026-12-07',' on 2026-12-08'):
            s=f'Have {actor} read {obj}{tail}';r=review(s,operations=OPS);e=tail[-10:] if tail else None;a=[r['status'],r['date'],r['time'],r['actor'],r['object']];expected=['clarification_required',e,None,actor,obj];add('date_precision',s,expected,a,a==expected,rc4_status=review(s,operations=OPS,mode='rc4')['status'])
        s=f'Has {actor} read {obj}?';r=review(s,operations=OPS);a=[r['status'],r['truth'],r['actor'],r['object']];expected=['status_query','unverified',actor,obj];add('speech_act',s,expected,a,a==expected,rc4_status=review(s,operations=OPS,mode='rc4')['status'])
    for day in range(1,13):
        s=MULTI.replace('2026-12-07',f'2026-12-{day:02}'); snap=snapshot();record=record_answer(s,'option1','r','v1',snap,operations=OPS)
        for change,expected in [('same','reuse'),('unrelated','reuse'),('note','reask'),('missing','hold'),('deadline','reask')]:
            current=copy.deepcopy(snap);src=s
            if change=='unrelated': current['objects']['noteA']['state']['text']='changed unrelated'
            if change=='note': current['objects']['noteB']['state']['text']='new revision'
            if change=='missing': del current['objects']['noteB']
            if change=='deadline': src=s.replace('18:00:00Z','18:01:00Z')
            r=handoff(record,src,'r','v2',current,operations=OPS);add('native_handoff',change+' '+s,expected,r['decision'],r['decision']==expected and not r['authorized'],trace=r)
    for order in itertools.permutations(['a','b','c','d']):
        order=list(order);original=['a','b','c','d'];expected='reuse' if order[:2]==original[:2] else 'reask';r=selection_review(original,order,2);add('ordered_selection',order,expected,r['decision'],r['decision']==expected,trace=r)
    r=selection_review(None,['a','b'],2);add('ordered_selection','missing review evidence','hold',r['decision'],r['decision']=='hold',trace=r)
    summary={}
    for family in sorted({r['family'] for r in rows}):
        group=[r for r in rows if r['family']==family];summary[family]={'cases':len(group),'passed':sum(r['passed'] for r in group)}
    counts=[r for r in rows if 'initial' in r];return dict(classification='synthetic development only',summary=summary,total=len(rows),passed=sum(r['passed'] for r in rows),attachment_initial=sum(r['initial'] for r in counts),attachment_final=sum(r['final'] for r in counts),rows=rows)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=run();a.output.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k!='rows'},indent=2));raise SystemExit(r['total']!=r['passed'])
