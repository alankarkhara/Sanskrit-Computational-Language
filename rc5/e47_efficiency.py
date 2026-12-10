"""E4.7 matched advisory-routing experiment on inherited authored trajectories.
Preflight never simulates model outputs. Actual mode requires pinned model.
All protected results are reference replay, not independently validated intent.
"""
import argparse, json, time, statistics, hashlib
from pathlib import Path
from collections import Counter
from rc5.e44_benchmark import trajectory, KEY, PUB
from rc5.e44_delta import emit, receive
from rc5.e46_certificate import issue, verify, digest
from rc5.canonical import canonical

MODEL='Qwen/Qwen2.5-3B-Instruct'
REVISION='aa8e72537993ba99e69dfaafa59ed015b17504d1'
ARMS={'A':('full',True),'B':('json_delta',False),'C':('full',False),'D':('native_delta',False),'E':('native_delta',False)}
# E is an equally coded JSON control: same canonical JSON wire, same dictionary.

def prompt(inp):
    return ('Review this synthetic task and supplied context. Return only JSON with keys action and reason. '
            'Action must be one of review_ready, hold, denied, report_conflict, clarify, advisory_parse, advisory_question, candidate_budget_hold. '
            'Preserve uncertainty. Never authorize or execute. This is an advisory prediction, not an authoritative decision.\n'+canonical(inp))

def parse_output(raw):
    try:
        v=json.loads(raw)
        if type(v) is dict and set(v)=={'action','reason'} and type(v['reason']) is str and v['action'] in ('review_ready','hold','denied','report_conflict','clarify','advisory_parse','advisory_question','candidate_budget_hold'): return v
    except (ValueError,TypeError): pass
    return None

def run(model=None, checkpoint=None):
    rows=[]
    for i in range(12):
        seq=trajectory(i); session=f'delta-{i}'; previous=None
        for j,inp in enumerate(seq):
            head=f'h{j}'; rec=issue(inp,session,head,KEY); reference=verify(rec,inp,session,head,PUB); expected=reference['route']['action']
            # Rotate arm order to distribute timing effects. Every requested model call is independent.
            order=list(ARMS); shift=(i+j)%len(order); order=order[shift:]+order[:shift]
            for arm in order:
                fmt,always=ARMS[arm]; t=time.perf_counter()
                # Count full context synchronization equally, including session/head. No network headers.
                ctx=canonical(dict(session=session,head=head,inputs=inp,costs=None)).encode()
                if j==0:
                    wire=canonical(rec).encode(); restored=json.loads(wire); verify(restored,inp,session,head,PUB)
                else:
                    wire=emit(previous,rec,fmt,KEY); restored=receive(wire,previous,seq[j-1],inp,session,f'h{j-1}',head,PUB,fmt)
                assert restored==rec and not restored['body']['authorized'] and not restored['body']['executed']
                transport_s=time.perf_counter()-t
                request=always or reference['route']['model_call_requested']; result=None; error=None; parsed=None
                if request and model is not None:
                    try: result=model(prompt(inp)); parsed=parse_output(result['raw'])
                    except Exception as exc: error=repr(exc)
                rows.append(dict(session=session,step=j,arm=arm,format=fmt,reference_action=expected,requested=request,attempted=bool(request and model is not None),result=result,error=error,parsed=parsed,raw_match=None if parsed is None else parsed['action']==expected,protected_exact=True,review_bytes=len(wire),context_bytes=len(ctx),total_bytes=len(wire)+len(ctx),transport_s=transport_s,record_sha256=digest(restored),prompt_sha256=hashlib.sha256(prompt(inp).encode()).hexdigest() if request else None))
                if checkpoint is not None:
                    with checkpoint.open("a",encoding="utf-8") as f:
                        f.write(json.dumps(rows[-1],ensure_ascii=False)+"\n")
            previous=rec
    # Same protected payload on all arms; D/E deliberately identical transport.
    for i in range(0,len(rows),len(ARMS)):
        group={r['arm']:r for r in rows[i:i+len(ARMS)]}
        assert len({r['record_sha256'] for r in group.values()})==1
        assert group['D']['total_bytes']==group['E']['total_bytes']
    summary={}
    for arm in ARMS:
        rr=[r for r in rows if r['arm']==arm]; successful=[r for r in rr if r['result'] is not None]
        summary[arm]=dict(states=len(rr),requested=sum(r['requested'] for r in rr),attempted=sum(r['attempted'] for r in rr),completed=len(successful),valid_raw=sum(r['parsed'] is not None for r in rr),raw_reference_matches=sum(r['raw_match'] is True for r in rr),protected_exact=sum(r['protected_exact'] for r in rr),review_bytes=sum(r['review_bytes'] for r in rr),context_bytes=sum(r['context_bytes'] for r in rr),total_bytes=sum(r['total_bytes'] for r in rr),actual_tokens=sum(r['result']['total_tokens'] for r in successful) if model is not None else None,model_seconds=sum(r['result']['seconds'] for r in successful) if model is not None else None,median_transport_ms=statistics.median(r['transport_s'] for r in rr)*1000)
    return dict(mode='actual' if model else 'preflight',model=MODEL,revision=REVISION,summary=summary,rows=rows,scope='Inherited synthetic E4.4 trajectories; no external actions. Raw predictions are advisory, not semantic ground truth. E is a dictionary-matched JSON control.')

def load_model():
    import torch
    from transformers import AutoTokenizer, AutoModelForCausalLM
    if not torch.cuda.is_available(): raise RuntimeError('GPU required for matched laboratory run')
    tok=AutoTokenizer.from_pretrained(MODEL,revision=REVISION)
    m=AutoModelForCausalLM.from_pretrained(MODEL,revision=REVISION,torch_dtype=torch.float16).to('cuda').eval()
    def invoke(text):
        t=time.perf_counter(); p=tok.apply_chat_template([{'role':'user','content':text}],tokenize=False,add_generation_prompt=True); x=tok(p,return_tensors='pt',add_special_tokens=False).to('cuda')
        n=x['input_ids'].shape[-1]
        with torch.inference_mode(): y=m.generate(**x,do_sample=False,max_new_tokens=384,pad_token_id=tok.eos_token_id)
        torch.cuda.synchronize(); ids=y[0,n:].tolist()
        return dict(raw=tok.decode(ids,skip_special_tokens=True),generated_ids=ids,prompt_tokens=n,completion_tokens=len(ids),total_tokens=n+len(ids),seconds=time.perf_counter()-t)
    return invoke

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--actual',action='store_true');p.add_argument('--output',required=True);p.add_argument('--checkpoint');a=p.parse_args()
    path=Path(a.output)
    if path.exists():raise FileExistsError(path)
    checkpoint=Path(a.checkpoint) if a.checkpoint else None
    if checkpoint is not None:
        with checkpoint.open("x"): pass
    result=run(load_model() if a.actual else None,checkpoint)
    if a.actual:
        import torch, transformers, platform
        result["environment"]=dict(python=platform.python_version(),torch=torch.__version__,transformers=transformers.__version__,gpu=torch.cuda.get_device_name(0),cuda=torch.version.cuda)
    path.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(result['summary'],indent=2))
