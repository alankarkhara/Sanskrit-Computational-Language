"""Fixed generated construction matrix; pass means expected disposition, not accuracy."""
import json
from collections import Counter
from itertools import product
from rc6.alankar43 import compile_prose,verify_document
from rc6.test_cert42 import CTX
rows=[]
for pred,sub,obj in product(['reads','reviews','drafts','updates','owns'],['Every person','Some person','No person','Maya'],['every document','some document','no document','the packet']):
    s=f'{sub} {pred} {obj}.'
    sq=sub.split()[0].lower();oq=obj.split()[0]
    neg='no' in (sq,oq);both=sq in ('every','some','no') and oq in ('every','some','no')
    expected='needs_clarification' if both and (neg or sq!=oq) else 'compiled_bounded_review'
    rows.append((s,expected,'quantifier'))
for a,b,op in product(['Maya reads the packet','Maya reviews the packet','Maya drafts the packet'],['Jon reads the packet','Jon reviews the packet'],['and','or','before','after','because','only if','unless']):
    rows.append((f'({a}) {op} ({b}).','needs_clarification' if op=='or' else 'compiled_bounded_review','grouped_connector'))
for a,b in product(['Maya reads the packet','Maya reviews the packet','Maya drafts the packet'],['Jon reads the packet','Jon reviews the packet']):
    rows.extend([(f'If ({a}), then ({b}).','compiled_bounded_review','conditional'),(f'Not ({a} and {b}).','compiled_bounded_review','negation'),(f'({a}) and ({b}.','needs_clarification','invalid_group')])
results=[]
for s,expected,family in rows:
    r=compile_prose(s,**CTX);wire=r['wire']
    ok=r['status']==expected and r['source']==s and not r['authorized'] and (bool(wire)==(expected=='compiled_bounded_review')) and (wire is None or verify_document(wire,**CTX) is not None)
    results.append(dict(source=s,expected=expected,status=r['status'],family=family,passed=ok))
print(json.dumps(dict(total=len(results),passed=sum(x['passed'] for x in results),by_family=dict(Counter(x['family'] for x in results)),dispositions=dict(Counter(x['status'] for x in results)),cases=results),indent=2))
assert all(x['passed'] for x in results)
