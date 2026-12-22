"""Developer-designed diagnostic inventory (not the original 40 or independent evaluation)."""
import json,sys
from collections import Counter
from rc6.analyzer31 import analyze
from rc6.review import Document
from rc6.workflow import Person
D=[Document('a','Budget A',('budget sheet',),provenance='fixture:a'),Document('m','Minutes',('minutes',),provenance='fixture:m')]
P=[Person(x.lower(),x,(x,),'fixture:'+x) for x in ('Mina','Ali','Isa')]
D2=D+[Document('b','Budget B',('budget sheet',),provenance='fixture:b')]
cases=[
('simple action','Have Mina review the budget sheet.',D),
('explicit recipient','Have Mina email the budget sheet to Ali.',D),
('exact deadline','Have Mina email the budget sheet to Ali before 2027-02-04T08:30:00-08:00.',D),
('explicit sequence','Have Mina review the budget sheet. Then have Ali read it.',D),
('independent steps','Have Mina review the budget sheet. Also have Ali draft the minutes.',D),
('negative restriction','Have Mina review the budget sheet. Do not send it.',D),
('ambiguous object','Have Mina review the budget sheet.',D2),
('missing object','Have Mina review the budget sheet.',[]),
('approval scope','If Isa approves, have Mina review the budget sheet.',D),
('conflicting prohibition','Have Mina email the budget sheet to Ali. Do not send it.',D),
('relative time','Have Mina email the budget sheet to Ali before tomorrow.',D),
('unbound reference','Have Mina review it.',D),
('disjunction','Have Mina email the budget sheet to Ali or Isa.',D),
('subordination','Have Mina review the budget sheet unless Ali objects.',D),
('quantification','Have everyone review each budget sheet.',D),
('implicit actor','Review the budget sheet.',D),
('ellipsis','Mina reviews the budget sheet; Ali the minutes.',D),
('metaphor','Get the ball rolling on the budget.',D),
('pragmatic implication','It would be nice if the budget were ready.',D),
('open lexical action','Have Mina reconcile the budget sheet.',D),
('mixed partial prose','Have Mina review the budget sheet. Then take care of the usual things.',D),
('cross paragraph anaphora','Mina saw Ali with the budget sheet.\n\nAsk her to fix it.',D),
('ambiguity of attachment','Have Mina review the budget sheet with Ali.',D),
('unknown language','請先查看預算，再發送。',D),
]
def main():
 out=[]
 for category,s,docs in cases:
    r=analyze(dict(language='english',source=s,context={}),docs,P,session='diagnostic',snapshot='fixture')
    assert r['source']==s and not r['authorized'] and not r['executed'] and not r['execution_eligible']
    assert ''.join(x['text'] for x in r['sentence']['spans'])==s
    out.append(dict(category=category,source=s,status=r['status'],workflow_status=r['workflow'].get('report',{}).get('status'),questions=[dict(kind=q['kind'],field=q['field'],text=q['text']) for q in r['questions']],safe_hold=not r['execution_eligible']))
 print(json.dumps(dict(scope='developer_diagnostic_not_independent_accuracy',count=len(out),status_counts=dict(Counter(x['status'] for x in out)),no_execution=len(out),cases=out),ensure_ascii=False,indent=2))
if __name__=='__main__':main()
