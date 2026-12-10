"""Matched review experiment runner. Actual backend optional; no hidden gold in prompts.
All arms get same public packet; typed JSON proposes projections, assisted arms preserve
formal candidates. Model output is advisory; questions are deterministic on each set.
"""
import json
from copy import deepcopy
from rc5.e439_comparator import solve,canonical,ROLE
from rc5.e440_review import review
from rc5.e436_semantics import clarify,digest
from rc5.e46_certificate import digest as event_digest
from rc5.e433_certification_intake import ARMS
from rc5.e412_events import strict_json

def project(r):
    rows=[]
    for c in r['candidates']:
        labels={event_digest(e):e['label'] for e in c['events']}; out=[]
        for e in c['events']:
            g=e['guard']
            if g is not None:
                if len(g)!=1 or next(iter(g)) not in ('completed','requested','fact'):raise ValueError('projection guard unsupported')
                k,v=next(iter(g.items()));g={k:v if k=='fact' else labels[v]}
            if e.get('subordinate_actions'):raise ValueError('projection excludes subordinates')
            mods=[]
            for m in e['grammar']['modifiers']:
                target=m['target']
                if not target.startswith('role:') or target[5:] not in ROLE:raise ValueError('modifier target outside projection')
                mods.append(dict(position=m['position'],lemma=m['lemma'],target=ROLE[target[5:]]))
            out.append({k:e[k] for k in ('label','predicate','roles','deadline_name','mode')}|{'guard':g,'modifiers':sorted(mods,key=lambda m:m['position'])})
        rows.append(out)
    return validate(rows)

def validate(rows):
    if type(rows) is not list or len(rows)>256:raise ValueError('candidate collection')
    keys=set()
    for seq in rows:
        if type(seq) is not list or not 1<=len(seq)<=32:raise ValueError('event sequence')
        seen=set()
        for e in seq:
            if type(e) is not dict or set(e)!={'label','predicate','roles','guard','deadline_name','mode','modifiers'}:raise ValueError('event fields')
            if any(type(e[k]) is not str or not e[k] for k in ('label','predicate')) or e['label'] in seen:raise ValueError('event identity')
            if type(e['roles']) is not dict or not e['roles']:raise ValueError('roles')
            for group in e['roles'].values():
                if type(group) is not list or not group or any(type(p) is not list or len(p)!=2 or any(type(v) is not str or not v for v in p) for p in group) or len({p[0] for p in group})!=len(group):raise ValueError('role group')
            g=e['guard']
            if g is not None and (type(g) is not dict or len(g)!=1 or next(iter(g)) not in ('completed','requested','fact') or type(next(iter(g.values()))) is not str or (next(iter(g))!='fact' and next(iter(g.values())) not in seen)):raise ValueError('guard')
            if e['deadline_name'] is not None and type(e['deadline_name']) is not str:raise ValueError('deadline')
            if e['mode'] not in (None,'collective','distributive'):raise ValueError('mode')
            if type(e['modifiers']) is not list or any(type(m) is not dict or set(m)!={'position','lemma','target'} or type(m['position']) is not int or m['position']<0 or type(m['lemma']) is not str or m['target'] not in e['roles'] for m in e['modifiers']) or len({m['position'] for m in e['modifiers']})!=len(e['modifiers']):raise ValueError('modifiers')
            seen.add(e['label'])
        keys.add(canonical(seq))
    return [json.loads(k) for k in sorted(keys)]

def run(arm,packet,backend,answer_provider):
    if arm not in ARMS or set(packet)!={'id','source','context','question_budget','token_budget'}:raise ValueError('packet')
    if any(type(packet[k]) is not int or packet[k]<0 for k in ('question_budget','token_budget')):raise ValueError('budgets')
    x=deepcopy(packet['context']);x['source']=packet['source'];record=dict(id=packet['id'],status='unavailable',authorized=False,executed=False,calls=[],questions=[],projection=None,review=None)
    try:
        tool=None
        if arm=='independent_json_solver':tool=validate(solve(x))
        elif arm in ('native_scl','json_shared_scl'):
            if arm=='json_shared_scl':x=json.loads(canonical(x))
            record['review']=review(x);tool=project(record['review'])
            if not tool and record['review']['status'] not in ('conflict',):raise ValueError('native projection unavailable')
        prompt=canonical(dict(task='Return only JSON array of candidate event sequences; preserve uncertainty. Each event has label,predicate,roles (role to list of [identity,version]),guard (null or fact/completed/requested with string name),deadline_name,mode (null or collective/distributive),modifiers (list of position,lemma,target role). No execution.',packet=packet,computational_candidates=tool))
        record['prompt_sha256']=__import__('hashlib').sha256(prompt.encode()).hexdigest()
        raw=backend(prompt,packet['token_budget']);record['calls'].append(raw)
        if type(raw['input_tokens']) is not int or type(raw['output_tokens']) is not int or min(raw['input_tokens'],raw['output_tokens'])<0 or raw['input_tokens']+raw['output_tokens']>packet['token_budget']:raise ValueError('token accounting')
        try:proposal=validate(strict_json(raw['text']));record['raw_proposal']=proposal
        except (ValueError,TypeError,KeyError):proposal=None;record['raw_proposal']=None
        if tool is None and proposal is None:return dict(record,status='invalid',reason='invalid model proposal')
        rows=proposal if tool is None else tool
        clarification_status='budget_or_resolved'
        for _ in range(packet['question_budget']):
            fs=[]
            for seq in rows:
                f={'candidate_id':digest(seq)}
                for e in seq:
                    for k,v in e.items():
                        if k=='roles':
                            for role,g in v.items():f[e['label']+'.role.'+role]=g
                        elif k!='label':f[e['label']+'.'+k]=v
                fs.append(f)
            keys=sorted(set.intersection(*(set(f) for f in fs))-{'candidate_id'}) if fs else []
            q=clarify(fs,keys)
            if q['status']!='question':
                clarification_status=q['status'];break
            answer=answer_provider(q['field'],[o['answer'] for o in q['options']]);record['questions'].append(dict(question=q,answer=answer))
            if answer is None:clarification_status='answer_unavailable';break
            opts=[o for o in q['options'] if o['answer']==answer]
            if len(opts)!=1:clarification_status='answer_outside_options';break
            ids=set(opts[0]['candidates']);rows=[s for s,f in zip(rows,fs) if digest(f) in ids]
        return dict(record,status='valid',initial_projection=proposal if tool is None else tool,projection=rows,clarification_status=clarification_status,meaning_status='unique' if len(rows)==1 else 'ambiguous' if rows else 'no_candidates')
    except (ValueError,TypeError,KeyError,RuntimeError,RecursionError) as exc:return dict(record,reason=str(exc))

class QwenBackend:
    """Actual pinned inference. Total per-call token budget includes chat template."""
    revision='aa8e72537993ba99e69dfaafa59ed015b17504d1'
    def __init__(self):
        import torch, transformers
        if transformers.__version__!='4.57.3':raise RuntimeError('pinned transformers 4.57.3 required')
        if not torch.cuda.is_available():raise RuntimeError('CUDA GPU required for the pinned FP16 experiment')
        self.environment=dict(torch=torch.__version__,transformers=transformers.__version__,cuda=torch.version.cuda,gpu=torch.cuda.get_device_name(0),precision='FP16',decoding='greedy',max_generated_tokens=4096)
        from transformers import AutoTokenizer,AutoModelForCausalLM
        self.torch=torch; name='Qwen/Qwen2.5-3B-Instruct';self.tokenizer=AutoTokenizer.from_pretrained(name,revision=self.revision);self.model=AutoModelForCausalLM.from_pretrained(name,revision=self.revision,torch_dtype=torch.float16).to('cuda').eval()
    def __call__(self,prompt,budget):
        import time
        ids=self.tokenizer.apply_chat_template([{'role':'user','content':prompt}],tokenize=True,add_generation_prompt=True,return_tensors='pt').to('cuda');n=ids.shape[-1]
        if budget<=n:raise ValueError('insufficient token budget')
        start=time.perf_counter()
        with self.torch.inference_mode():out=self.model.generate(ids,do_sample=False,max_new_tokens=min(4096,budget-n),pad_token_id=self.tokenizer.eos_token_id)
        self.torch.cuda.synchronize();t=out[0,n:].tolist();return dict(text=self.tokenizer.decode(t,skip_special_tokens=True),input_tokens=n,output_tokens=len(t),generated_ids=t,prompt_ids=ids[0].tolist(),seconds=time.perf_counter()-start,model_revision=self.revision,environment=self.environment)
