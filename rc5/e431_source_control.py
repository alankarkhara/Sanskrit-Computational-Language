"""Independent source-to-JSON adapter for the restricted E4.30 experiment.
Not a general Sanskrit parser. No native SCL parser or gold labels used here.
"""
import re,itertools,json,hashlib
from pathlib import Path
from rc5.e430_ambiguity import typed_solver,key

def parse(source):
    lines=source.strip().splitlines()
    if len(lines)!=2:raise ValueError('two-event profile')
    a=re.fullmatch(r'e1: (.+) dadāti\.',lines[0]);b=re.fullmatch(r'e2: (.+)\.',lines[1])
    if a is None or b is None or sorted(a.group(1).split())!=sorted(['rāmaḥ','sītāyai','pustakam']):raise ValueError('unsupported giving clause')
    text=b.group(1);temporal=False;deadline=None
    if text.startswith('yadā '):
        m=re.fullmatch(r'yadā e1 sampanna tadā (.+) yāvat ([a-z][a-z0-9_]*)',text)
        if not m:raise ValueError('unsupported temporal relation')
        text=m.group(1);temporal=True;deadline=m.group(2)
    tokens=text.split()
    if not tokens or tokens[-1]!='paṭhati':raise ValueError('unsupported predicate')
    ts=tokens[:-1];forms={'sā':'f','saḥ':'m','navā':'f','navaḥ':'m'}
    if ts.count('tat')!=1 or any(t not in set(forms)|{'tat','navam'} for t in ts) or any(ts.count(t)>1 for t in ts):raise ValueError('unsupported nominal')
    if 'sā' in ts and 'saḥ' in ts:raise ValueError('multiple explicit actors')
    g={forms[t] for t in ts if t in forms}
    if len(g)>1:raise ValueError('contradictory agreement')
    return dict(actor_lemma='rāma',recipient_lemma='sītā',object_lemma='pustaka',reader_gender=next(iter(g),None),coreference=True,temporal=temporal,deadline=deadline)

def audit(path):
    manifest=json.loads((path/'e430_manifest.json').read_text());rows=[]
    for c in manifest:
        x=c['input'];q=parse(x['source']);pred=typed_solver(x['entities'],q);gold=c['oracle'];rows.append(dict(id=c['id'],adapter_match=q==c['adapter'],exact=pred==gold,extra=len(set(pred)-set(gold)),missing=len(set(gold)-set(pred))))
    result=dict(cases=len(rows),exact=sum(r['exact'] for r in rows),adapter_match=sum(r['adapter_match'] for r in rows),extra=sum(r['extra'] for r in rows),missing=sum(r['missing'] for r in rows),rows=rows)
    (path/'e431_results.json').write_text(json.dumps(result,indent=2));return {k:v for k,v in result.items() if k!='rows'}
if __name__=='__main__':
    print(audit(Path('rc5')))
