"""Synthetic development comparison; byte counts, no model-token or agent claim."""
import itertools,json,copy,argparse
from pathlib import Path
from rc5.canonical import *
from rc4_workflow_clarification_demo import MULTI,OBJECT,TRIGGER,OPS
from core080.paragraph_rc4 import parse_paragraph

TEMPLATES=[('rāmaḥ sītāyai pustakam dadāti','dadāti','rāma','pustaka'),('rāmaḥ pustakam paṭhati','paṭhati','rāma','pustaka'),('rāmaḥ pustakam ānayati','ānayati','rāma','pustaka'),('rāmau pustakam paṭhataḥ','paṭhataḥ','rāma','pustaka'),('sītā pustakam paṭhati','paṭhati','sītā','pustaka'),('rāmaḥ grāmam gacchati','gacchati','rāma','grāma'),('rāmaḥ pustakam karoti','karoti','rāma','pustaka')]
def run():
    rows=[]; distinct=[]
    for template,predicate,actor,obj in TEMPLATES:
        reference=compile_clause(template)['candidates']; distinct.append(canonical(reference))
        for order in itertools.permutations(template.split()):
            source=' '.join(order); result=compile_clause(source); candidates=result.get('candidates',[])
            ok=result['status']=='single' and candidates==reference
            details=[]
            for ir in candidates:
                native=encode(ir); j=canonical(ir); cj=compact_json(ir); p=proof(source,ir)
                ok &= ir['verb']['surface']==predicate and ir['roles']['kartā']['lemma']==actor and ir['roles']['karma']['lemma']==obj and decode(native)==json.loads(j)==decode_compact_json(cj)==ir and verify(p,source)
                details.append(dict(native=native,json=j,compact_json=cj,native_bytes=len(native.encode()),json_bytes=len(j.encode()),compact_json_bytes=len(cj.encode())))
            rows.append(dict(family='clause_permutation',source=source,passed=bool(ok),representations=details))
    rows.append(dict(family='distinct_meanings',passed=len(set(distinct))==len(TEMPLATES)))
    r=compile_clause('rāmaḥ vane gacchati'); rows.append(dict(family='ambiguity',source=r['source'],passed=r['status']=='ambiguous' and len(r['candidates'])==2 and len({encode(i) for i in r['candidates']})==2))
    for s in ('xyz rāmaḥ paṭhati','rāmaḥ pustakam','navaḥ rāmaḥ pustakam paṭhati'):
        rows.append(dict(family='unsupported',source=s,passed=compile_clause(s)['status']=='unsupported'))
    ir=compile_clause(TEMPLATES[0][0])['candidates'][0]; w=encode(ir); p=proof(TEMPLATES[0][0],ir)
    for bad in (w+'|0:rāma:000',w.replace('000','100'),w.replace('dadāti','paṭhati'),w.replace('rāma','unknown'),w.replace('201','200')):
        try: decode(bad); ok=False
        except ValueError: ok=True
        rows.append(dict(family='malformed_wire',wire=bad,passed=ok))
    for key,value in [('digest','0'*64),('authorized',True),('candidate_count',2),('source','other')]:
        q=dict(p);q[key]=value; rows.append(dict(family='proof_tampering',field=key,passed=not verify(q,p['source'])))
    for s,expected in [(MULTI,4),(OBJECT,4),(TRIGGER,2)]:
        r=compile_workflow(s,operations=OPS); cs=r['candidates']; details=[]
        for c in cs:
            j=canonical(c['ir']); details.append(dict(native=c['wire'],json=j,native_bytes=len(c['wire'].encode()),json_bytes=len(j.encode())))
        rows.append(dict(family='workflow_roundtrip',source=s,expected=expected,actual=len(cs),passed=len(cs)==expected and all(parse_paragraph(c['wire'])==json.loads(canonical(c['ir']))==c['ir'] for c in cs),representations=details))
    for s in ('Have Sita read noteB','xyz'):
        r=compile_workflow(s,operations=OPS); rows.append(dict(family='workflow_unresolved',source=s,status=r['status'],passed=not r['candidates'] and not r['authorized']))
    def totals(family):
        ds=[d for r in rows if r['family']==family for d in r.get('representations',[])];return {k:sum(d.get(k,0) for d in ds) for k in ('native_bytes','json_bytes','compact_json_bytes')}
    return dict(classification='synthetic development; repeated permutations, no token or agent results',cases=len(rows),passed=sum(r['passed'] for r in rows),clause_bytes=totals('clause_permutation'),workflow_bytes=totals('workflow_roundtrip'),rows=rows)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,default=Path('rc5/canonical_results.json')); a=p.parse_args();r=run();a.output.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');print({k:v for k,v in r.items() if k!='rows'});raise SystemExit(r['passed']!=r['cases'])
