"""Replay the prior 40 authored English targeted regression cases.
No model calls and no independent accuracy claim. Reference is separate.
"""
import json,csv,argparse,collections,time
from pathlib import Path
from rc5.integrated import evaluate,issue,verify,digest,resume
from core080.grounded089 import pubkey
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

# Public deterministic test key, never production authentication.
KEY=Ed25519PrivateKey.from_private_bytes(bytes(range(32))); PUB=pubkey(KEY)

def target_values(r,target):
    kind,idx=target.split(':');t=r.get('translation') or {}
    if kind=='clarify':
        codes={'actor':{'addressee','participant_reference','actor_carry_boundary','actor_carry_reference'},'object':{'antecedent','definite_reference','coordination_binding'},'recipient':{'participant_reference'},'force':{'directive_force'},'time':{'share_trigger_time','time_required','missing_time','time_anchor','time_zone','timezone','vague_time','relative_time','local_time_zone','time_ambiguity','calendar_zone_required'}}
        if r.get('code') in codes[idx] or (r.get('issue') or {}).get('code') in codes[idx]:return ['clarify']
        if r['candidates']:return ['no_targeted_clarification']
        return None
    vals=set();ix=int(idx)-1
    for row in r['candidates']:
        ev=row['semantic'][ix];rev=row['reviews'][ix]
        if kind=='effect':v=ev['predicate']
        elif kind in ('actor','object','recipient'):v=ev['roles'][kind][0][0]
        elif kind in ('guard','deadline','joint'):
            scope_id=('deadline' if kind=='deadline' else 'condition')+str(ix+1)
            scope=next(s for s in ev['scope_bindings'] if s['id']==scope_id)
            v=','.join(s.removeprefix('step') for s in scope['targets'])
            if kind=='joint':v=ev['predicate']+'|'+v
        elif kind=='trigger':v='success' if ev['schedule']['needs'] else 'order' if ev['schedule']['after'] else 'none'
        elif kind=='intent':v=ev['intent']
        elif kind=='precision':v=rev['precision']
        else:raise ValueError('unknown target')
        vals.add(v)
    return sorted(vals) if vals else None

def run(cases,reference,output):
    out=[];raw=[];gold={r['id']:r['expected'] for r in reference}
    for c in cases:
        p=c['packet'];start=time.perf_counter();r=evaluate(p);secs=time.perf_counter()-start
        try:vals=target_values(r,c['target']);error=None
        except (KeyError,IndexError,StopIteration,ValueError,TypeError) as ex:vals=None;error=str(ex)
        rec=issue(p,c['id'],'fixture-head',[],digest([]),PUB,KEY);ok=verify(rec,p,c['id'],'fixture-head',[],digest([]),PUB)
        if not ok:raise AssertionError(c['id']+' handoff failed')
        expected=sorted(gold[c['id']]);out.append(dict(id=c['id'],category=c['category'],target=c['target'],expected=expected,actual=vals,exact=vals==expected,outcome='unavailable' if vals is None else 'exact' if vals==expected else 'mismatch',status=r['status'],reason=r.get('reason'),code=r.get('code'),issue=(r.get('issue') or {}).get('code'),candidate_count=len(r['candidates']),native_derivations=sum(len(x.get('derivations',[x])) for x in r['candidates']),handoff_verified=ok,review_seconds=secs,projection_error=error,model_calls=0,model_tokens=None));raw.append(dict(id=c['id'],packet=p,report=r,record=rec))
    output.mkdir(parents=True,exist_ok=False)
    (output/'case_results.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
    (output/'raw_integrated.json').write_text(json.dumps(raw,ensure_ascii=False,indent=2)+'\n')
    with (output/'case_results.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=out[0].keys());w.writeheader();w.writerows(out)
    summary=dict(cases=len(out),outcomes=dict(collections.Counter(x['outcome'] for x in out)),handoff_verified=sum(x['handoff_verified'] for x in out),native_graph_cases=sum(x['candidate_count']>0 for x in out),native_derivations=sum(x['native_derivations'] for x in out),new_model_calls=0,model_tokens=None,scope='Historical 40 targeted authored development cases, additional declared registry; no blinded or raw JSON comparison.')
    (output/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2))
    for x in out:
        if not x['exact']:print(x['id'],x['target'],x['expected'],x['actual'],x['reason'])

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('reference',type=Path);a.add_argument('output',type=Path);a.add_argument('--cases',type=Path,default=Path(__file__).parent/'integration_examples'/'historical_40.json');v=a.parse_args();run(json.loads(v.cases.read_text()),json.loads(v.reference.read_text()),v.output)
