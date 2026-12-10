"""Matched system-level no-SCL versus integrated RC5 comparison.
Two arms only. Two communication modes. Model-only JSON never calls SCL.
SCL protected review and downstream advisory model output remain separate.
A reference may be supplied only to the offline scorer, never to either agent.
"""
import argparse,hashlib,json,time
from pathlib import Path
from copy import deepcopy
from collections import Counter
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from core080.grounded089 import pubkey
from rc5 import integrated as g
from rc5 import no_scl_model as raw

ARMS=('no_scl_json','integrated_scl')
MODES=('human_to_agent','agent_to_agent')
# Fictional keys. The coordinator stands in for the authenticated controller.
CONTROLLER=Ed25519PrivateKey.from_private_bytes(bytes(range(32))); CP=pubkey(CONTROLLER)
SENDER=Ed25519PrivateKey.from_private_bytes(bytes(range(1,33))); SP=pubkey(SENDER)

def public_context(p):
    x=p['context']
    if x.get('receipts') or x.get('member_facts'):raise ValueError('live comparison requires a shared human-readable evidence schema; opaque native receipt keys excluded')
    return dict(entities=[{k:e[k] for k in ('id','name','kind','version','pronoun')} for e in x['entities']],facts=deepcopy(x.get('facts',{})),now=x.get('now'),calendar_zone=x.get('calendar_zone'),addressee=x.get('addressee'),operations=sorted(set(x.get('predicates',{}))|{'read','share','transfer'}))

def project_rows(rows):
    out=[];role_names={'kartā':'actor','karma':'object','sampradāna':'recipient','karaṇa':'instrument','adhikaraṇa':'location','apādāna':'source'}
    for row in rows:
        seq=[]
        for e in row['semantic']:
            if 'intent' not in e:raise ValueError('this benchmark projects English source only')
            d=deepcopy(e['deadline'])
            if isinstance(d,dict):d['exclusive']=e['deadline_exclusive']
            mods=[]
            for m in e['modifiers']:
                role=m['target'].removeprefix('role:');prop={'nava':'new','navā':'new','śubha':'good'}.get(m['lemma'],m['lemma']);mods.append(dict(property=prop,role=role_names.get(role,role)))
            subs=[dict(operation=s['predicate'],relation=s['relation'],roles=s['roles']) for s in e.get('subordinate_actions',[])]
            seq.append(dict(step=e['label'],operation=e['predicate'],roles=e['roles'],intent=e['intent'],force=e.get('directive_force'),at=e['schedule']['at'],after=e['schedule']['after'],needs=e['schedule']['needs'],condition=e['guard'],deadline=d,mode=e['mode'],modifiers=mods,subordinates=subs))
        out.append(seq)
    return out

def candidates_for(review,dialogue):
    if dialogue.get('status')=='unique_candidate' and 'candidate' in dialogue:return [dialogue['candidate']]
    ids=dialogue.get('remaining')
    if ids is not None:return [r for r in review['candidates'] if g.digest(r['semantic']) in ids]
    # For an unanswered question, option partitions cover the surviving set.
    if dialogue.get('status')=='question':
        ids={i for o in dialogue['options'] for i in o['candidates']}
        return [r for r in review['candidates'] if g.digest(r['semantic']) in ids]
    return review['candidates']

class Meter:
    def __init__(self,backend,budget):self.backend=backend;self.budget=budget;self.calls=[]
    def call(self,prompt):
        remaining=self.budget-sum(r['input_tokens']+r['output_tokens'] for r in self.calls if r.get('input_tokens') is not None and r.get('output_tokens') is not None)
        if remaining<=0:raise RuntimeError('token budget exhausted')
        try:r=self.backend(prompt,remaining)
        except Exception as exc:
            self.calls.append(dict(prompt=prompt,input_tokens=None,output_tokens=None,error=f'{type(exc).__name__}: {exc}'));raise
        self.calls.append(dict(prompt=prompt,**r))
        if any(type(r.get(k)) is not int or r[k]<0 for k in ('input_tokens','output_tokens')):raise ValueError('missing actual token ledger')
        if r['input_tokens']+r['output_tokens']>remaining:raise ValueError('token budget violated')
        return r['text']
    def totals(self):
        if any(r.get('input_tokens') is None or r.get('output_tokens') is None for r in self.calls):return None
        return sum(r['input_tokens']+r['output_tokens'] for r in self.calls)

def _asker(private):
    return lambda field,text:(field in private,deepcopy(private.get(field)))

def scl_dialogue(packet,session,ask,budget):
    current=deepcopy(packet);amendments=[];confirmations=[];questions=[]
    for _ in range(budget):
        r=g.evaluate(current);q=g.resume(current,session,confirmations,g.digest(confirmations),CP)
        if r.get('issue') or r['status']=='clarify_source':
            code=(r.get('issue') or {}).get('code',r.get('code'));field='calendar_zone' if code=='calendar_zone_required' else 'addressee' if code=='addressee' else 'source';text=(r.get('issue') or {}).get('message',r.get('reason'))
            available,val=ask(field,text);questions.append(dict(field=field,text=text,answered=available))
            if not available:break
            a=g.amend(current,session,g.digest(amendments),{field:val},CONTROLLER);amendments.append(a);current=g.replay_amendments(packet,session,amendments,g.digest(amendments),CP);confirmations=[];continue
        if q['status']!='question':break
        field=q['field'];available,val=ask(field,q['question_text']);questions.append(dict(field=field,text=q['question_text'],answered=available))
        if not available:break
        a=g.canonical(val)
        if a not in [o['answer'] for o in q['options']]:questions[-1]['outside_options']=True;break
        confirmations.append(g.confirm(current,session,confirmations,g.digest(confirmations),CP,a,CONTROLLER))
    review=g.evaluate(current);dialogue=g.resume(current,session,confirmations,g.digest(confirmations),CP)
    rows=candidates_for(review,dialogue);projected=project_rows(rows)
    status='clarify' if review.get('issue') or review['status']=='clarify_source' or dialogue['status']=='question' else 'unsupported' if review['status']=='unsupported' else 'candidate_set' if projected else 'hold'
    return dict(packet=current,review=review,dialogue=dialogue,amendments=amendments,confirmations=confirmations,questions=questions,projection=dict(status=status,candidates=projected,question=None))

def trial(case,arm,mode,backend,token_budget=16000,question_budget=2):
    if arm not in ARMS or mode not in MODES or type(token_budget) is not int or token_budget<=0 or type(question_budget) is not int or not 0<=question_budget<=16:raise ValueError('trial contract')
    p=case['packet'];context=public_context(p);ask=_asker(case.get('answers',{}));session=case['id']+'-'+mode+'-'+arm;head=g.digest(context);m=Meter(backend,token_budget)
    base=dict(id=case['id'],arm=arm,mode=mode,backend_revision=getattr(backend,'revision',None),fixture_backend=bool(getattr(backend,'fixture',False)),public_context_bytes=len(raw.dump(context).encode()),status='unavailable',questions=[],wire=None,wire_bytes=None,wire_tokens=None,protected=None,raw_agent=None,authorized=False,executed=False)
    try:
        if arm=='no_scl_json':
            s=raw.run(p['source'],context,ask,m.call,question_budget);base['sender']=s;base['questions']=s['questions'];base['raw_agent']=s['output'];base['status']=s['status']
            if mode=='agent_to_agent':
                # No-SCL sender may include original English, just as the native replay wire does.
                wire=raw.dump(dict(source=p['source'],sender_output=s['output'],confirmed_answers=s['answers']))
                base['wire']=wire;base['wire_bytes']=len(wire.encode());base['wire_tokens']=backend.count_wire(wire) if hasattr(backend,'count_wire') else None
                if s['output'] is None:base['status']='invalid_sender'
                else:
                    r=raw.run(None,context,ask,m.call,max(0,question_budget-len(s['questions'])),message=raw.strict_load(wire),answers=s['answers']);base['receiver']=r;base['questions']+=r['questions'];base['raw_agent']=r['output'];base['status']=r['status']
        elif arm=='integrated_scl':
            s=scl_dialogue(p,session,ask,question_budget);base['questions']=s['questions'];base['review']=s['review'];base['dialogue']=s['dialogue'];base['protected']=s['projection'];base['status']=s['projection']['status'];base['source_amendments']=s['amendments'];base['confirmations']=s['confirmations']
            if mode=='agent_to_agent':
                wire=g.handoff(p,session,head,s['amendments'],g.digest(s['amendments']),s['confirmations'],g.digest(s['confirmations']),CP,SENDER)
                base['wire']=wire;base['wire_bytes']=len(wire.encode());base['wire_tokens']=backend.count_wire(wire) if hasattr(backend,'count_wire') else None
                rec=g.receive(wire,p['context'],session,head,g.digest(s['amendments']),g.digest(s['confirmations']),CP,SP,g.digest(p['source']))
                actual=project_rows(candidates_for(rec['review'],rec['dialogue']));base['handoff_verified']=actual==s['projection']['candidates'];
                if not base['handoff_verified']:raise ValueError('handoff semantic mismatch')
                base['protected']=dict(s['projection'],candidates=actual)
            # Same pinned model as raw arm, used for a downstream advisory response.
            # The deterministic protected result is not overwritten by a generated answer.
            # An unsupported English input remains unsupported; a speculative model
            # translation is not silently promoted to a confirmed interpretation.
            payload=dict(original_source=s['packet']['source'],public_context=public_context(s['packet']),verified_semantic_review=base['protected'],review_status=s['review']['status'],source_issue=s['review'].get('issue'),clarification=s['dialogue'].get('question_text'),instruction='Present the reviewed meanings. Any alternative is advisory and does not alter the verified record.')
            text=m.call(raw.SCHEMA_GUIDE+'\n'+raw.dump(payload))
            try:base['raw_agent']=raw.parse(text);base['advisory_status']='valid'
            except (ValueError,TypeError,KeyError,OverflowError) as exc:base['advisory_status']='invalid';base['advisory_error']=str(exc)
        else:raise ValueError('unknown arm')
    except Exception as exc:base['error']=f'{type(exc).__name__}: {exc}';base['status']='unavailable';base['protected_status']=(base['protected'] or {}).get('status')
    base['calls']=m.calls;base['model_tokens']=m.totals();base['model_calls']=len(m.calls);base['completed_model_calls']=sum('text' in r for r in m.calls)
    return base

def keyset(candidates):
    """Normalize only unordered candidate and role collections, not semantic values."""
    rows=set()
    for seq in candidates:
        x=deepcopy(seq)
        for e in x:
            for group in e['roles'].values():group.sort()
            for k in ('after','needs'):e[k].sort()
            e['modifiers'].sort(key=raw.dump)
            for sub in e['subordinates']:
                if type(sub) is dict and type(sub.get('roles')) is dict:
                    for group in sub['roles'].values():group.sort()
        rows.add(raw.dump(x))
    return rows

def score(rows,reference,planned_ids):
    """Offline only. Missing/invalid/unsupported distinct; full planned denominator."""
    gold={x['id']:x for x in reference};seen={}
    for r in rows:
        k=(r['id'],r['mode'],r['arm'])
        if k in seen:raise ValueError('duplicate result slot')
        seen[k]=r
    outcomes=[]
    for i in planned_ids:
        for mode in MODES:
            for arm in ARMS:
                r=seen.get((i,mode,arm));expected=gold.get(i);d=dict(id=i,mode=mode,arm=arm,outcome='missing',exact=None,extra=None,lost=None,false_unique=None)
                if r is not None:
                    d.update(model_tokens=r['model_tokens'],wire_bytes=r['wire_bytes'],wire_tokens=r['wire_tokens'],questions=len(r['questions']))
                    v=r['protected'] if arm=='integrated_scl' else r['raw_agent']
                    if r['status'] in ('unavailable','invalid','invalid_sender'):d['outcome']=r['status']
                    elif expected is None:d['outcome']='unadjudicated'
                    elif v is None:d['outcome']='unavailable'
                    elif v['status']=='unsupported':d['outcome']='unsupported'
                    else:
                        try:
                            a,b=keyset(v['candidates']),keyset(expected['candidates']);d.update(exact=a==b and v['status']==expected['status'],extra=len(a-b),lost=len(b-a),false_unique=len(a)==1 and len(b)>1,outcome='scorable')
                        except (ValueError,TypeError,KeyError,AttributeError):d['outcome']='invalid_projection'
                outcomes.append(d)
    return outcomes

class QwenBackend:
    """Actual checkpoint, never silently substitute a model or invent tokens."""
    revision='aa8e72537993ba99e69dfaafa59ed015b17504d1';fixture=False
    def __init__(self):
        import torch,transformers
        if transformers.__version__!='4.57.3':raise RuntimeError('pinned Transformers 4.57.3 required')
        if not torch.cuda.is_available():raise RuntimeError('CUDA GPU required for pinned FP16 model experiment')
        name='Qwen/Qwen2.5-3B-Instruct';self.torch=torch;self.tokenizer=transformers.AutoTokenizer.from_pretrained(name,revision=self.revision);self.model=transformers.AutoModelForCausalLM.from_pretrained(name,revision=self.revision,torch_dtype=torch.float16).to('cuda').eval();self.environment=dict(torch=torch.__version__,transformers=transformers.__version__,gpu=torch.cuda.get_device_name(0),cuda=torch.version.cuda,precision='FP16',decoding='greedy')
    def count_wire(self,wire):return len(self.tokenizer.encode(wire,add_special_tokens=False))
    def __call__(self,prompt,budget):
        ids=self.tokenizer.apply_chat_template([{'role':'user','content':prompt}],tokenize=True,add_generation_prompt=True,return_tensors='pt').to('cuda');n=ids.shape[-1]
        if budget<=n:raise RuntimeError('insufficient remaining model token budget')
        start=time.perf_counter()
        with self.torch.inference_mode():out=self.model.generate(ids,do_sample=False,max_new_tokens=min(4096,budget-n),pad_token_id=self.tokenizer.eos_token_id)
        self.torch.cuda.synchronize();t=out[0,n:].tolist();return dict(text=self.tokenizer.decode(t,skip_special_tokens=True),input_tokens=n,output_tokens=len(t),prompt_ids=ids[0].tolist(),generated_ids=t,seconds=time.perf_counter()-start,model_revision=self.revision,environment=self.environment)

def main():
    p=argparse.ArgumentParser();p.add_argument('cases',type=Path);p.add_argument('output',type=Path);p.add_argument('--tokens',type=int,default=16000);p.add_argument('--questions',type=int,default=2);a=p.parse_args();cases=json.loads(a.cases.read_text());
    if len({c['id'] for c in cases})!=len(cases):raise ValueError('duplicate case IDs')
    # Validate the common factual input before beginning any real inference.
    for c in cases:
        if set(c)-{'id','packet','answers'}:raise ValueError('public run case must not include private reference/target')
        public_context(c['packet'])
    backend=QwenBackend()
    with a.output.open('x',encoding='utf-8') as f:
        for i,c in enumerate(cases):
            for mode in MODES:
                for arm in ARMS[i%2:]+ARMS[:i%2]:
                    row=trial(c,arm,mode,backend,a.tokens,a.questions);f.write(raw.dump(row)+'\n');f.flush()
if __name__=='__main__':main()
