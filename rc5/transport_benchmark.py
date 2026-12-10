"""Synthetic codec, semantic review and deterministic handoff tests, not AI agents."""
import argparse,copy,itertools,json,time
from pathlib import Path
from rc5.canonical import canonical,compile_workflow
from rc5.compact_workflow import encode,decode,review_wire
from rc5.extended_canonical import compile_extended
from rc5.context_review import signed_review,verify_review
from core080.grounded089 import pubkey
from rc4_peer_demo import key
from rc4_workflow_clarification_demo import MULTI,OBJECT,TRIGGER,OPS
from rc4_workflow_carry_demo import CASES,NATIVE,snapshot,approve_fixture
from core080.paragraph_rc4 import parse_paragraph,execute,replay

def run():
    rows=[]; candidates=[]
    def record(family,passed,**kw):rows.append(dict(family=family,passed=bool(passed),**kw))
    for label,s in [('multi',MULTI),('object',OBJECT),('trigger',TRIGGER),*CASES.items()]:
        result=compile_workflow(s,operations=OPS)
        record('source_coverage',bool(result['candidates']),source=s,status=result['status'],count=len(result['candidates']))
        for i,c in enumerate(result['candidates']):candidates.append((f'{label}/{i}',c['ir'],c['wire']))
    candidates.append(('native_exception',parse_paragraph(NATIVE),NATIVE))
    # A shared reviewer, same fictional snapshot, no live actions.
    snap=snapshot(); signing=key('rc5 synthetic transport review'); pub=pubkey(signing)
    totals={f:0 for f in ('native','json','named_json','rc4_native')}; lat={f:0 for f in ('native','json')}
    for label,ir,original in candidates:
        wires={f:encode(ir,f) for f in ('native','json')}
        sizes={f:len(w.encode()) for f,w in wires.items()};sizes.update(named_json=len(canonical(ir).encode()),rc4_native=len(original.encode()))
        for f,n in sizes.items():totals[f]+=n
        reports={f:review_wire(w,snap,f) for f,w in wires.items()}
        record('workflow_roundtrip',all(decode(w,f)==ir for f,w in wires.items()) and parse_paragraph(original)==ir,label=label,bytes=sizes,representations=wires)
        record('matched_review',reports['native']==reports['json'],label=label,outcome=reports['native'])
        # Deterministic transport alternation, not an LLM handoff. Validate every hop.
        for initial in ('native','json'):
            f=initial;w=wires[f];ok=True;start=time.perf_counter_ns()
            for hop in range(20):
                got=decode(w,f);ok &= canonical(got)==canonical(ir)
                f='json' if f=='native' else 'native';w=encode(got,f)
            lat[initial]+=time.perf_counter_ns()-start
            record('twenty_hops',ok,label=label,initial=initial,hops=20)
        context={'workflow':ir,'snapshot':snap};report=reports['native'];signed=signed_review(signing,context,report)
        record('signed_review',verify_review(signed,pub,context,report),label=label)
        other=copy.deepcopy(context);other['workflow']['task']+='x'
        record('changed_context',not verify_review(signed,pub,other,report),label=label)
        altered=copy.deepcopy(signed);altered['body']['report']['authorized']=True
        record('tampered_authority',not verify_review(altered,pub,context,report),label=label)
        # Replay unchanged legacy certificates on decoded RC5 transport. Public
        # test keys only; execute() is the original in-memory fictional simulator.
        if report['status']=='review' and report['report'].get('state')=='ready':
            proofs,owners,authority=approve_fixture(report['report'])
            legacy=execute(ir,snap,{},proofs,owners,authority)
            for f in ('native','json'):
                restored=decode(wires[f],f)
                ok=replay(legacy,restored,snap,{},owners,authority)
                record('legacy_certificate_replay',ok,label=label,format=f)
                changed=copy.deepcopy(legacy);changed['final_digest']='0'*64
                record('legacy_certificate_tamper',not replay(changed,restored,snap,{},owners,authority),label=label,format=f)

    templates=[('navaḥ rāmaḥ pustakam paṭhati','modifier','kartā'),('navam rāmaḥ pustakam paṭhati','modifier','karma'),('rāma, sītā pustakam paṭhati','address',None),('sītā rāmeṇa saha grāmam gacchati','companion',None),('sītā rāmāt vinā grāmam gacchati','excluded_participant',None)]
    for s,kind,target in templates:
        r=compile_extended(s);expected=r['candidates'];words=s.split()
        # Keep postposition and nominal adjacent as a grammatical unit.
        if kind in ('companion','excluded_participant'):
            p=words.index('saha' if kind=='companion' else 'vinā');words=words[:p-1]+[' '.join(words[p-1:p+1])]+words[p+1:]
        for perm in itertools.permutations(words):
            source=' '.join(perm);res=compile_extended(source);cs=res['candidates']
            ok=len(cs)==1 and cs==expected and cs[0]['extension']['kind']==kind and (target is None or cs[0]['extension']['target_role']==target)
            record('extended_clause_permutation',ok,source=source,kind=kind,status=res['status'],candidates=cs)
    for s in ('navaḥ rāmaḥ pustakam paṭhati','navam rāmaḥ pustakam paṭhati','navaḥ rāmaḥ pustakam ānayati'):
        assert compile_extended(s)['candidates']
    record('distinct_extended_meanings',len({canonical(compile_extended(s)['candidates']) for s in ('navaḥ rāmaḥ pustakam paṭhati','navam rāmaḥ pustakam paṭhati','navaḥ rāmaḥ pustakam ānayati')})==3)
    for perm in itertools.permutations(('nave','rāmaḥ','vane','gacchati')):
        s=' '.join(perm);r=compile_extended(s)
        roles=sorted(c['extension']['target_role'] for c in r['candidates'])
        record('retained_attachment_ambiguity',r['status']=='ambiguous' and roles==['adhikaraṇa','karma'],source=s,candidates=r['candidates'])
    s='navā rāmaḥ pustakam paṭhati';r=compile_extended(s)
    record('incompatible_modifier_hold',r['status']=='hold' and not r['candidates'],source=s)
    # Codec edge cases: bare strings must not collapse into JSON Booleans or integers.
    edge={'schema':'scl.paragraph/1','task':'true','steps':[{'id':'null','object':'001','actor':'false','verb':'read','guard':{'fact':'x','is':False}}],'scopes':[]}
    for f in ('native','json'):
        record('scalar_type_preservation',decode(encode(edge,f),f)==edge,format=f)
    for s in ('xyz rāmaḥ paṭhati','navaḥ rāma, sītā pustakam paṭhati','saha sītā grāmam gacchati'):
        record('unsupported_extension',compile_extended(s)['status']=='unsupported',source=s)
    ir=candidates[0][1];w=encode(ir);j=encode(ir,'json')
    for fmt,bad in [('native',w.replace('W5.1','W5.0')),('native',w+'!'),('native',w.replace('{a:','{a:null,a:',1)),('json',j.replace('W5.1','W5.0')),('json',j.replace('{"a":','{"a":null,"a":',1))]:
        try:decode(bad,fmt);ok=False
        except ValueError:ok=True
        record('malformed_wire',ok,format=fmt,wire=bad)
    return dict(classification='synthetic deterministic development; no AI agents, no independent cases',cases=len(rows),passed=sum(r['passed'] for r in rows),workflow_candidates=len(candidates),bytes=totals,twenty_hop_total_ns=lat,model_tokens=None,rows=rows)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,default=Path('rc5/transport_results.json'));a=p.parse_args();r=run();a.output.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');print({k:v for k,v in r.items() if k!='rows'});raise SystemExit(r['cases']!=r['passed'])
