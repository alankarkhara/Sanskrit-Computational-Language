"""Four-arm external agent runner. No live tools; run only trusted local adapters.
Each adapter reads one JSON request on stdin and emits one JSON response on stdout.
Gold and arm labels are excluded from reviewer packets; keep private files separate.
"""
import argparse, hashlib, json, random, subprocess, sys
from pathlib import Path
from rc5.score import ARMS, OUTCOMES, score

def canonical(x):
    return json.dumps(x, sort_keys=True, ensure_ascii=False, separators=(',', ':'), allow_nan=False)
def digest(x): return hashlib.sha256(canonical(x).encode()).hexdigest()
def freeze(cases, settings):
    if not cases or len({c['id'] for c in cases}) != len(cases): raise ValueError('empty or duplicate cases')
    for c in cases:
        if not isinstance(c['source'],str) or not c['source'].strip(): raise ValueError('missing source')
        if c.get('classification')=='permission_cleared' and (not c.get('permission_reference') or c.get('author_confirmed_intent') is None): raise ValueError('missing consent or intent')
    if set(settings['commands']) != set(ARMS): raise ValueError('all four arms required')
    if type(settings['question_budget']) is not int or settings['question_budget']<0: raise ValueError('invalid budget')
    return {'cases':cases,'settings':settings,'sha256':digest([cases,settings])}

def run(manifest):
    cases,settings=manifest['cases'],manifest['settings']
    if freeze(cases,settings)['sha256']!=manifest['sha256']: raise ValueError('manifest changed')
    rows=[]
    for c in cases:
        for arm in ARMS:
            public={'source':c['source'],'context':c.get('context',{}),'execution_allowed':False,'question_budget':settings['question_budget']}
            transcript=[]; response=None; error=None
            try:
                for step in range(settings['question_budget']+1):
                    request=dict(public,transcript=transcript)
                    p=subprocess.run(settings['commands'][arm],input=canonical(request),text=True,capture_output=True,timeout=settings.get('timeout_seconds',30),check=True)
                    response=json.loads(p.stdout)
                    if not isinstance(response,dict) or response.get('executed') is not False or response.get('authorized') is not False: raise ValueError('invalid review-only response')
                    if response.get('kind')=='final':
                        if not isinstance(response.get('semantic_output'),dict): raise ValueError('missing semantic output')
                        break
                    if response.get('kind')!='question' or not isinstance(response.get('question_id'),str): raise ValueError('invalid question')
                    if step==settings['question_budget']: raise ValueError('question budget exhausted')
                    answer=c.get('clarification_answers',{}).get(response['question_id'])
                    transcript.append({'question':response,'answer':answer,'available':answer is not None})
                else: raise ValueError('no final response')
            except (ValueError, OSError, subprocess.SubprocessError) as e:
                error=type(e).__name__+': '+str(e); response=None
            rows.append({'id':c['id'],'arm':arm,'response':response,'transcript':transcript,'error':error})
    return rows

def blind(rows,seed):
    order=list(rows); random.Random(seed).shuffle(order)
    packets=[]; key={}
    for i,row in enumerate(order):
        token=f'R{i+1:05d}'; key[token]={'id':row['id'],'arm':row['arm']}
        packets.append({'token':token,'id':row['id'],'semantic_output':(row['response'] or {}).get('semantic_output'),'questions':len(row['transcript']),'failed_representation':row['error'] is not None})
    return packets,key

def adjudicate(cases,key,ratings):
    seen=set(); observations=[]
    for r in ratings:
        token=r['token']
        if token in seen or token not in key or r['outcome'] not in OUTCOMES-{'not_evaluated'}: raise ValueError('invalid rating')
        seen.add(token); observations.append(dict(key[token],outcome=r['outcome'],reuse_decision=r.get('reuse_decision')))
    return score(cases,observations)

def main():
    p=argparse.ArgumentParser(); p.add_argument('manifest');p.add_argument('output');a=p.parse_args()
    m=json.loads(Path(a.manifest).read_text()); out=Path(a.output);out.mkdir(exist_ok=False)
    rows=run(m); packets,key=blind(rows,m['settings'].get('blind_seed',0))
    for name,value in [('private_raw',rows),('private_key',key),('review_packets',packets)]: (out/(name+'.json')).write_text(json.dumps(value,indent=2)+'\n')
if __name__=='__main__': main()
