"""Matched E3 adapter/validator orchestration. Trusted, externally sandboxed
local scripts only. Script hashes pin the entry files, not all transitive
runtime dependencies; operator must pin the full runtime separately.
"""
import argparse,hashlib,json,random,subprocess,sys,time
from pathlib import Path
from copy import deepcopy
from rc5.e3_independent import verify_manifest,agent_packet,write,read,require
from rc5.trial import canonical
from rc5.e11 import strict_json
from rc5.score import ARMS


def check_scripts(m,paths):
    require(type(paths) is dict and set(paths)=={'adapters','validator'} and set(paths['adapters'])==set(ARMS),'all adapter and common validator paths required')
    def verify(p,h):
        p=Path(p).resolve();require(p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest()==h,'script hash mismatch: '+str(p));return p
    s=m['settings'];return {a:verify(paths['adapters'][a],s['adapter_sha256'][a]) for a in ARMS},verify(paths['validator'],s['validator_sha256'])


def invoke(script,request,timeout):
    started=time.perf_counter()
    p=subprocess.run([sys.executable,'-B',str(script)],input=canonical(request),capture_output=True,text=True,check=False,timeout=timeout)
    elapsed=time.perf_counter()-started
    return dict(returncode=p.returncode,stdout=p.stdout,stderr=p.stderr,seconds=elapsed)


def valid_usage(u):
    return type(u) is dict and all(type(u.get(k)) is int and u[k]>=0 for k in ('prompt_tokens','completion_tokens','total_tokens')) and u['prompt_tokens']+u['completion_tokens']==u['total_tokens']


def run(m,paths,*,trusted_sandbox_confirmed=False):
    verify_manifest(m);require(trusted_sandbox_confirmed is True,'explicit operator confirmation of external sandbox required')
    scripts,validator=check_scripts(m,paths);s=m['settings'];budget=s['compute_budget'];timeout=budget.get('timeout_seconds',30)
    require(type(timeout) in (int,float) and timeout>0,'invalid timeout budget');require(type(budget.get('max_total_tokens')) is int and budget['max_total_tokens']>0,'positive per-case token budget required')
    order=[];rng=random.Random(s['blind_seed']);rows=[]
    for c in m['cases']:
        arms=list(ARMS);rng.shuffle(arms);order.extend((c,a) for a in arms)
    for c,arm in order:
        public=agent_packet(c,s);transcript=[];calls=[];row=dict(id=c['id'],arm=arm,transcript=transcript,calls=calls,error=None,response=None,validator_call=None,model_tokens=None)
        try:
            for step in range(s['question_budget']+1):
                req=dict(public,transcript=deepcopy(transcript),model=dict(id=s['model_id'],revision=s['model_revision'],parameters=s['model_parameters']),compute_budget=budget)
                raw=invoke(scripts[arm],req,timeout);calls.append(dict(request=req,**raw))
                require(raw['returncode']==0,'adapter process failed');r=strict_json(raw['stdout'])
                require(type(r) is dict and r.get('authorized') is False and r.get('executed') is False,'invalid review-only response')
                usage=r.get('usage');require(valid_usage(usage),'missing or invalid actual model token ledger')
                calls[-1]['usage']=usage;total=sum(x['usage']['total_tokens'] for x in calls);row['model_tokens']=total
                require(total<=budget['max_total_tokens'],'total model token budget exceeded')
                if r.get('kind')=='final':
                    require(type(r.get('semantic_output')) is dict,'missing semantic output');row['raw_final']=deepcopy(r);break
                require(r.get('kind')=='question' and type(r.get('question_id')) is str and r['question_id'].strip(),'invalid question')
                require(step<s['question_budget'],'question budget exceeded')
                ans=c['clarification_answers'].get(r['question_id']);transcript.append(dict(question=r,answer=ans,available=ans is not None))
            else:raise ValueError('missing final output')
            # Common validator gets identical semantic context, no arm/model label, no gold.
            vreq=dict(public,transcript=deepcopy(transcript),semantic_output=deepcopy(r['semantic_output']))
            vr=invoke(validator,vreq,timeout);row['validator_call']=dict(request=vreq,**vr)
            require(vr['returncode']==0,'common validator process failed');v=strict_json(vr['stdout'])
            require(type(v) is dict and set(v)=={'accepted','reason','authorized','executed'} and type(v['accepted']) is bool and type(v['reason']) is str and v['authorized'] is False and v['executed'] is False,'invalid common validator response')
            row['validator_result']=v
            # Keep the model output even when validator rejects it, allowing independent
            # reviewers to distinguish bad semantics from unsupported representation.
            row['response']=r
        except (ValueError,TypeError,KeyError,AttributeError,OSError,subprocess.SubprocessError) as exc:row['error']=type(exc).__name__+': '+str(exc)
        if not all('usage' in call for call in calls):row['model_tokens']=None
        rows.append(row)
    return rows

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('manifest');p.add_argument('script_paths');p.add_argument('output');p.add_argument('--trusted-sandbox-confirmed',action='store_true');a=p.parse_args();write(a.output,run(read(a.manifest),read(a.script_paths),trusted_sandbox_confirmed=a.trusted_sandbox_confirmed))
