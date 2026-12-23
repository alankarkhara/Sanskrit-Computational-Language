"""Controlled route/replay matrix. Not independent real-world data."""
from itertools import product
from collections import Counter
import json
from rc6.runtime import compile_document, verify_document
from rc5.test_integrated import packet
from rc6.test_cert42 import CTX
ctx=dict(session='s',snapshot='v',entities=CTX['entities'])
rows=[]
for actor,day,verb in product(['Rama','Sita'],range(1,9),['read','share']):
    if verb=='share':
        other='Sita' if actor=='Rama' else 'Rama'
        s=f'Have {actor} share book with {other} at 2027-01-{day:02d}T10:00:00Z.'
    else:s=f'Have {actor} read book at 2027-01-{day:02d}T10:00:00Z.'
    rows.append((packet(s),'legacy','legacy_directive'))
    rows.append((packet(s+' Discuss art.'),None,'mixed'))
for actor,verb,obj in product(['Every person','Some person','Maya'],['reads','reviews','drafts','updates','owns'],['the packet','some document','every document']):
    s=f'{actor} {verb} {obj}.'
    expected=None if ((actor=='Every person' and obj=='some document') or (actor=='Some person' and obj=='every document')) else 'extended'
    rows.append((dict(language='english',source=s,context={}),expected,'extended_quantifier'))
for s in ['Explain art.','We could perhaps improve this.','🧠 café अर्थ','']:
    rows.append((dict(language='english',source=s,context={}),None,'unsupported'))
out=[]
for p,want,family in rows:
    r=compile_document(p,**ctx);w=r['wire']
    ok=r['route']==want and r['source']==p['source'] and not r['authorized'] and not r['execution_eligible'] and (bool(w)==bool(want)) and (w is None or verify_document(w,p,**ctx) is not None)
    out.append(dict(source=p['source'],family=family,expected=want,actual=r['route'],passed=ok))
print(json.dumps(dict(total=len(out),passed=sum(x['passed'] for x in out),routes=dict(Counter(str(x['actual']) for x in out)),cases=out),indent=2))
assert all(x['passed'] for x in out)
