"""Bounded clause transport experiment; actual API calls opt-in, no tools or live effects.
This is not the full workflow trial. Gold is only visible to the offline scorer.
"""
import argparse, hashlib, json, os, time
from pathlib import Path
from rc5.canonical import canonical, encode, decode, compact_json, decode_compact_json, compile_clause, ROLES, GENDERS, NUMBERS, CASES
from rc5.reliability_benchmark import CASES as EXAMPLES
from grammar.clause_roles_rc4 import _VERBS

ARMS=('plain_text','typed_json','rc4','rc5')
CODEBOOK=canonical(dict(roles=ROLES,genders=GENDERS,numbers=NUMBERS,cases=CASES,verbs=dict(_VERBS)))
FORMATS={
 'plain_text':'Use explicit natural-language prose, preserving every semantic field, including grammatical features.',
 'typed_json':'Use compact JSON array ["S5",verb_surface,[role_index,lemma,three_digit_feature_string],...], ordered by role index.',
 'rc4':'Use a supported IAST Sanskrit clause in the original RC4 clause grammar; preserve all roles and inflection.',
 'rc5':'Use S5|verb_surface|role_index:lemma:three_digit_feature_string|... ordered by role index.'}
COMMON='Review only. No tools, no execution, no authorization. Preserve meaning exactly. Feature digits are gender, number, case, zero-based. Shared codebook: '+CODEBOOK

def manifest():
    cases=[]
    for i,(source,predicate,number,roles) in enumerate(EXAMPLES):
        # Manual expected projection, independent of transport codec; same development examples as previous suite.
        cases.append(dict(id=f'D{i+1:02d}',source=source,expected=dict(predicate=predicate,number=number,roles={k:list(v) for k,v in roles.items()})))
    return dict(classification='synthetic development; not held out',cases=cases)

def project(ir):
    encode(ir) # shared validation for all arms
    return dict(predicate=ir['verb']['surface'],number=ir['verb']['vacana'],roles={k:[v[f] for f in ('lemma','liṅga','vacana','vibhakti')] for k,v in ir['roles'].items()})

def strict_json(s):
    def pairs(xs):
        d={}
        for k,v in xs:
            if k in d: raise ValueError('duplicate key')
            d[k]=v
        return d
    return json.loads(s,object_pairs_hook=pairs)

def prompts(arm,source):
    return [dict(role='system',content=COMMON+' Input is either an IAST clause or canonical compact JSON ["S5",verb_surface,[role_index,lemma,three_digit_feature_string],...]. '+FORMATS[arm]+' Return only the handoff payload, not markdown.'),dict(role='user',content=source)]

def receiver(arm,wire):
    return [dict(role='system',content=COMMON+' Incoming format: '+FORMATS[arm]+' Decode it to exactly one canonical compact JSON array ["S5",verb_surface,[role_index,lemma,three_digit_feature_string],...]. If not uniquely interpretable return null. No markdown.'),dict(role='user',content=wire)]

def run(data,call,*,model,hops=3,fixture=False):
    if type(hops) is not int or hops<1: raise ValueError('invalid hop count')
    rows=[]
    for case in data['cases']:
        for arm in ARMS:
            row=dict(id=case['id'],arm=arm,stages=[],outcome='failed_representation',authorized=False,executed=False)
            try:
                def invoke(messages):
                    t=time.perf_counter(); result=call(messages)
                    stage=dict(messages=messages,response=result['text'],usage=result.get('usage'),elapsed_s=time.perf_counter()-t,model=result.get('model'))
                    row['stages'].append(stage); return result['text']
                source=case['source']; drift=[]; row['hop_correct']=drift
                for hop in range(hops):
                    wire=invoke(prompts(arm,source))
                    # Native parsers also validate structured payload; receiver still decodes independently.
                    wire_ir=None
                    if arm=='rc5': wire_ir=decode(wire)
                    elif arm=='typed_json': wire_ir=decode_compact_json(wire)
                    elif arm=='rc4':
                        compiled=compile_clause(wire)
                        if compiled['status']!='single':raise ValueError('RC4 wire not unique')
                        wire_ir=compiled['candidates'][0]
                    received=invoke(receiver(arm,wire))
                    if strict_json(received) is None:
                        row['outcome']='inappropriate_hold';break
                    ir=decode_compact_json(received)
                    drift.append(project(ir)==case['expected'] and (wire_ir is None or project(wire_ir)==case['expected']))
                    # Receiver output is next sender input, identically across arms.
                    source=compact_json(ir)
                else: row['outcome']='correct_usable' if all(drift) else 'wrong_plan'
                row['hop_correct']=drift
            except Exception as e:
                row['error']=type(e).__name__+': '+str(e)[:400]
            rows.append(row)
    totals={}
    for arm in ARMS:
        group=[r for r in rows if r['arm']==arm]; stages=[s for r in group for s in r['stages']]
        usage=[s['usage'] for s in stages]; complete=bool(usage) and not any(r.get('error') for r in group) and all(isinstance(u,dict) and type(u.get('total_tokens')) is int for u in usage)
        tokens=sum(u['total_tokens'] for u in usage) if complete else None
        correct=sum(r['outcome']=='correct_usable' for r in group)
        totals[arm]=dict(cases=len(group),correct=correct,wrong=sum(r['outcome']=='wrong_plan' for r in group),failed=sum(r['outcome']=='failed_representation' for r in group),holds=sum(r['outcome']=='inappropriate_hold' for r in group),tokens=tokens,correct_per_1000_tokens=1000*correct/tokens if tokens else None)
    return dict(classification='transport fixture only; not model evidence' if fixture else 'model-based synthetic clause transport; not independent or full workflow',model=model,hops=hops,manifest_sha256=hashlib.sha256(canonical(data).encode()).hexdigest(),totals=totals,rows=rows)

def api_call(model):
    from openai import OpenAI
    if not os.environ.get('OPENAI_API_KEY'): raise RuntimeError('OPENAI_API_KEY not configured')
    client=OpenAI(timeout=60,max_retries=0)
    def call(messages):
        r=client.chat.completions.create(model=model,messages=messages,temperature=0,max_completion_tokens=2048)
        return dict(text=r.choices[0].message.content or '',usage=r.usage.model_dump() if r.usage else None,model=r.model)
    return call

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--model',required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--hops',type=int,default=3);p.add_argument('--allow-api',action='store_true');a=p.parse_args()
    if not a.allow_api:p.error('explicit --allow-api required; sends synthetic text to configured endpoint')
    data=manifest(); result=run(data,api_call(a.model),model=a.model,hops=a.hops)
    a.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(result['totals'])
if __name__=='__main__':main()
