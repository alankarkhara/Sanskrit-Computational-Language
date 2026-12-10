"""E1.1 development: matched free vs compiler-assisted clause transport, no live actions."""
import argparse, hashlib, json, random, statistics, time
from pathlib import Path
from rc5.canonical import *
from rc5.model_transport_trial import ARMS, manifest, project, strict_json
from grammar.clause_roles_rc4 import _MORPHOLOGY, _VERBS

FIELDS=('lemma','liṅga','vacana','vibhakti')
# Separate worked examples, not E1 test clauses.
DEMO=('devaḥ phalam ānayati','sītā grāmam gacchati')

def unique(s):
    r=compile_clause(s)
    if r['status']!='single': raise ValueError('not a unique clause')
    return r['candidates'][0]

def from_projection(p):
    if type(p) is not dict or set(p)!= {'predicate','number','roles'}: raise ValueError('projection fields')
    if type(p['roles']) is not dict or set(p['roles'])-set(ROLES): raise ValueError('roles')
    parts=['S5',p['predicate']]
    for k in ROLES:
        if k not in p['roles']:continue
        v=p['roles'][k]
        if type(v) is not list or len(v)!=4 or not all(type(x) is str for x in v):raise ValueError('role fields')
        lemma,g,n,c=v
        parts.append(f'{ROLES.index(k)}:{lemma}:{GENDERS.index(g)}{NUMBERS.index(n)}{CASES.index(c)}')
    ir=decode('|'.join(parts))
    if project(ir)!=p:raise ValueError('projection mismatch')
    return ir

def render(arm,ir):
    if arm=='rc5':return encode(ir)
    if arm=='typed_json':return compact_json(ir)
    if arm=='rc4':
        s=' '.join([_MORPHOLOGY.generate(b['lemma'],b['vibhakti'],b['vacana']).surface for k in ROLES if (b:=ir['roles'].get(k)) is not None]+[ir['verb']['surface']])
        if unique(s)!=ir:raise ValueError('RC4 surface not uniquely reversible')
        return s
    p=project(ir)
    return f"The predicate is {p['predicate']} and verbal number is {p['number']}. "+' '.join(f"The {k} has lemma {v[0]}, gender {v[1]}, number {v[2]}, and case {v[3]}." for k,v in sorted(p['roles'].items()))

FORM={
 'plain_text':'Return only natural-language sentences explicitly naming predicate, verbal number, each role, lemma, gender, number and case. No arrays, JSON, code or markup.',
 'typed_json':'Return only JSON array ["S5",verb,[role_index,lemma,feature_digits],...]. Roles in ascending index.',
 'rc4':'Return only one unsandhied IAST Sanskrit clause, with the inflected nouns and finite verb, no punctuation or explanation.',
 'rc5':'Return only S5|verb|role_index:lemma:feature_digits|... with roles in ascending index.'}
CODE='Role indices: '+str(list(enumerate(ROLES)))+'; gender indices: '+str(list(enumerate(GENDERS)))+'; number indices: '+str(list(enumerate(NUMBERS)))+'; case indices: '+str(list(enumerate(CASES)))+'. Three digits = gender, number, case.'

def prompt(arm,stage,source,initial=True):
    out='Review only; no tools or execution. Preserve all grammatical meaning. '
    if stage=='sender':
        out+=FORM[arm]+' '+(CODE if arm in ('typed_json','rc5') else '')
        out+=' Input is '+('an IAST Sanskrit clause.' if initial else 'a named semantic JSON record (predicate, number, roles).')
        for s in DEMO:
            ir=unique(s); out+='\nExample input: '+(s if initial else canonical(project(ir)))+'\nExample output: '+render(arm,ir)
    else:
        out+='Interpret the incoming message. '+FORM[arm].split('Return only ',1)[-1].split('.')[0]+' is the incoming format.'+' '+(CODE if arm in ('typed_json','rc5') else '')
        out+='\nReturn ONLY a named JSON object with predicate (IAST surface), number (IAST verbal number), roles (map of IAST role to [lemma, gender, number, case]); or null if not uniquely interpretable.'
        for s in DEMO:
            ir=unique(s);out+='\nExample incoming: '+render(arm,ir)+'\nExample response: '+canonical(project(ir))
    return [{'role':'system','content':out},{'role':'user','content':source}]

def check_wire(arm,wire):
    if arm=='rc5':return decode(wire)
    if arm=='typed_json':return decode_compact_json(wire)
    if arm=='rc4':return unique(wire)
    if not wire.strip() or any(x in wire for x in ('[',']','{','}','```','S5|')):raise ValueError('not prose')
    return None # prose interpretation scored at receiver, not a full prose parser

def run(data,call,mode,hops=3,fixture=False):
    if mode not in ('free','controlled') or hops<1:raise ValueError('configuration')
    rows=[]; rng=random.Random(20261208)
    for case in data['cases']:
        arms=list(ARMS);rng.shuffle(arms)
        for arm in arms:
            row=dict(id=case['id'],arm=arm,mode=mode,stages=[],hop_correct=[],outcome='failed_representation',authorized=False,executed=False)
            def invoke(stage,messages,hop):
                t=time.perf_counter(); item=dict(stage=stage,hop=hop,messages=messages);row['stages'].append(item)
                try:
                    try: r=call(messages)
                    except Exception as e: raise RuntimeError('model call failed: '+str(e)) from e
                    item.update(response=r['text'],usage=r.get('usage'));return r['text'].strip()
                finally:item['elapsed_s']=time.perf_counter()-t
            try:
                ir=unique(case['source']) if mode=='controlled' else None
                if ir is not None:row['source_compiler_correct']=project(ir)==case['expected']
                source=case['source']
                for hop in range(1,hops+1):
                    row['failure_stage']='sender'
                    if mode=='controlled':wire=render(arm,ir);row.setdefault('compiler_wires',[]).append(wire)
                    else:wire=invoke('sender',prompt(arm,'sender',source,hop==1),hop)
                    w=check_wire(arm,wire)
                    row['failure_stage']='receiver'
                    received=strict_json(invoke('receiver',prompt(arm,'receiver',wire),hop))
                    if received is None:row['outcome']='inappropriate_hold';break
                    ir=from_projection(received)
                    row['hop_correct'].append(project(ir)==case['expected'] and (w is None or project(w)==case['expected']))
                    source=canonical(project(ir))
                else:
                    row['outcome']='correct_usable' if all(row['hop_correct']) and row.get('source_compiler_correct',True) else 'wrong_plan';row.pop('failure_stage',None)
            except (ValueError,TypeError,KeyError,IndexError) as e:row['error']=str(e)[:300]
            except Exception as e:row['outcome']='inference_error';row['error']=type(e).__name__+': '+str(e)[:300]
            rows.append(row)
    totals={}
    for arm in ARMS:
        g=[r for r in rows if r['arm']==arm];st=[s for r in g for s in r['stages']];u=[s.get('usage') for s in st];known=[x['total_tokens'] for x in u if isinstance(x,dict) and type(x.get('total_tokens')) is int];correct=sum(r['outcome']=='correct_usable' for r in g);tok=sum(known) if len(known)==len(st) and st else None
        totals[arm]=dict(cases=len(g),outcomes={k:sum(r['outcome']==k for r in g) for k in ('correct_usable','wrong_plan','failed_representation','inappropriate_hold','inference_error')},calls=len(st),completed_chains=sum(len(r['hop_correct'])==hops for r in g),tokens=tok,known_token_subtotal=sum(known),calls_with_usage=len(known),median_call_seconds=statistics.median(s['elapsed_s'] for s in st) if st else None,correct_per_1000_tokens=1000*correct/tok if tok else None)
    matched=sorted({c['id'] for c in data['cases'] if all(any(r['id']==c['id'] and r['arm']==a and len(r['hop_correct'])==hops for r in rows) for a in ARMS)})
    for arm in ARMS:
        g=[r for r in rows if r['arm']==arm and r['id'] in matched]; stages=[s for r in g for s in r['stages']]; us=[s.get('usage') for s in stages]; complete=bool(us) and all(isinstance(u,dict) and type(u.get('total_tokens')) is int for u in us)
        totals[arm]['matched_completed_cases']=len(g);totals[arm]['matched_completed_tokens']=sum(u['total_tokens'] for u in us) if complete else None;totals[arm]['matched_completed_elapsed_s']=sum(s['elapsed_s'] for s in stages) if g else None
    return dict(matched_completed_ids=matched,classification='fixture only' if fixture else 'synthetic development, not held out',mode=mode,hops=hops,manifest_sha256=hashlib.sha256(canonical(data).encode()).hexdigest(),totals=totals,rows=rows)

def model_call(model,revision):
    import torch
    from transformers import AutoTokenizer,AutoModelForCausalLM
    tok=AutoTokenizer.from_pretrained(model,revision=revision); net=AutoModelForCausalLM.from_pretrained(model,revision=revision,torch_dtype=torch.float16,device_map='auto').eval()
    def call(messages):
        x=tok.apply_chat_template(messages,tokenize=True,add_generation_prompt=True,return_tensors='pt',return_dict=True).to(net.device)
        with torch.inference_mode(): y=net.generate(**x,max_new_tokens=384,do_sample=False,pad_token_id=tok.eos_token_id)
        n=x['input_ids'].shape[-1]; out=y[0,n:];return dict(text=tok.decode(out,skip_special_tokens=True),usage=dict(prompt_tokens=n,completion_tokens=len(out),total_tokens=n+len(out)))
    return call

def main():
    p=argparse.ArgumentParser();p.add_argument('--mode',choices=['free','controlled'],required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--model',default='Qwen/Qwen2.5-3B-Instruct');p.add_argument('--revision',default='aa8e72537993ba99e69dfaafa59ed015b17504d1');p.add_argument('--hops',type=int,default=3);a=p.parse_args();r=run(manifest(),model_call(a.model,a.revision),a.mode,a.hops);r.update(model=a.model,revision=a.revision);a.output.open('x').write(json.dumps(r,ensure_ascii=False,indent=2)+'\n');print(r['totals'])
if __name__=='__main__':main()
