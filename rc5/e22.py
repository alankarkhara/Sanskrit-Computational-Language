"""Matched finite-output constrained decoding for E2. Development only."""
import argparse, itertools, json, re, random, time, hashlib
from collections import Counter
from pathlib import Path
from rc5.e2 import manifest
from rc5.e2_comparison import ARMS, messages
from rc5.protected_decision import STATUSES, validate, context
from rc5.canonical import canonical
from rc5.e11 import strict_json

def alternatives(case):
    # No oracle or tool result enters the output language. Finite domains apply to every arm.
    c=context(case); g=c['group']; e=c['evidence']; s=c['source']; out=[]
    for status in sorted(STATUSES[g]):
        if g=='clause': fields=[{'target':x} for x in (('kartā','karma','karaṇa','sampradāna','adhikaraṇa','apādāna') if status=='single' else (None,))]
        elif g=='reference':
            ids=e['candidates'];
            if len(ids)>8: raise ValueError('bounded reference domain')
            fields=[{'surviving':list(p)} for n in range(len(ids)+1) for p in itertools.permutations(ids,n)]
        elif g=='temporal':
            dates=[None]+sorted(set(re.findall(r'\b\d{4}-\d{2}-\d{2}\b',s)))
            times=[None]+sorted(set(re.findall(r'\b\d{2}:\d{2}(?::\d{2})?(?:Z)?\b',s)))
            fields=[dict(date=d,time=t) for d,t in itertools.product(dates,times)]
        elif g=='workflow': fields=[dict(remaining=n) for n in range(33)]
        elif g=='quantified': fields=[dict(truth={'hold':None,'condition_met':True,'condition_not_met':False}[status])]
        else: fields=[{}]
        for f in fields: out.append(canonical(validate(g,dict(status=status,**f))))
    return sorted(set(out))

class Trie:
    def __init__(self, paths, eos):
        self.root={}; self.eos=eos
        for p in paths:
            if not p or eos in p: raise ValueError('invalid token path')
            node=self.root
            for t in p: node=node.setdefault(t,{})
            node[eos]={}
    def allowed(self,prefix):
        node=self.root
        for t in prefix:
            if t not in node: raise ValueError('off-trie generation')
            node=node[t]
        return sorted(node) or [self.eos]

def model_call(model,revision):
    import torch
    from transformers import AutoTokenizer,AutoModelForCausalLM
    tok=AutoTokenizer.from_pretrained(model,revision=revision)
    net=AutoModelForCausalLM.from_pretrained(model,revision=revision,torch_dtype=torch.float16,device_map='auto').eval()
    def call(msg, allowed):
        x=tok.apply_chat_template(msg,tokenize=True,add_generation_prompt=True,return_tensors='pt',return_dict=True).to(net.device)
        n=x['input_ids'].shape[-1]; paths=[tok.encode(a,add_special_tokens=False) for a in allowed]
        if any(tok.decode(p,skip_special_tokens=True)!=a for p,a in zip(paths,allowed)): raise ValueError('tokenizer round trip')
        trie=Trie(paths,tok.eos_token_id)
        with torch.inference_mode():
            y=net.generate(**x,max_new_tokens=max(map(len,paths))+1,do_sample=False,pad_token_id=tok.eos_token_id,eos_token_id=tok.eos_token_id,prefix_allowed_tokens_fn=lambda batch,ids:trie.allowed(ids[n:].tolist()))
        out=y[0,n:]; return dict(text=tok.decode(out,skip_special_tokens=True),usage=dict(prompt_tokens=n,completion_tokens=len(out),total_tokens=n+len(out)))
    return call

def run(cases,call=None):
    rows=[];rng=random.Random(20261208)
    for c in cases:
        choices=alternatives(c); arms=list(ARMS);rng.shuffle(arms)
        for arm in arms:
            msg=messages(c,arm); msg[0]['content']+=' Output is constrained to a finite set of schema-valid records; choose the correct decision.'
            row=dict(id=c['id'],group=c['group'],arm=arm,expected=c['expected'],messages=msg,allowed_count=len(choices),allowed_sha256=hashlib.sha256(canonical(choices).encode()).hexdigest(),outcome='not_evaluated',correct=None,authorized=False,executed=False)
            if call is not None:
                t=time.perf_counter()
                try:
                    r=call(msg,choices);row.update(response=r['text'],usage=r['usage']); a=strict_json(r['text']);
                    if canonical(a) not in choices: raise ValueError('off-contract response')
                    correct=canonical(a)==canonical(c['expected']);row.update(actual=a,correct=correct,outcome='correct_decision' if correct else 'wrong_decision')
                except Exception as exc:row.update(error=repr(exc),correct=False,outcome='failed_representation_or_inference')
                row['seconds']=time.perf_counter()-t
            rows.append(row)
    return dict(classification='synthetic matched finite-output decoding; RC4 adapter partial; not held out',rows=rows,totals={a:dict(Counter(r['outcome'] for r in rows if r['arm']==a)) for a in ARMS})

def main():
    p=argparse.ArgumentParser();p.add_argument('--actual',action='store_true');p.add_argument('--output',required=True);a=p.parse_args();path=Path(a.output)
    if path.exists():p.error('output exists')
    r=run(manifest(),model_call('Qwen/Qwen2.5-3B-Instruct','aa8e72537993ba99e69dfaafa59ed015b17504d1') if a.actual else None)
    with path.open('x') as f:json.dump(r,f,ensure_ascii=False,indent=2)
    print(r['totals'])
if __name__=='__main__':main()
