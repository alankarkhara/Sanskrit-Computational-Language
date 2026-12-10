"""E2.11 matched signed transport experiment. 256 historical E2.6 cases,
3 equivalent transport arms. Actual inference optional, never fabricated.
All raw proposals remain diagnostic; protected output scored independently.
"""
import argparse, json, random, statistics, time
from pathlib import Path
from collections import Counter
from copy import deepcopy
from rc5.canonical import canonical
from rc5.clarification import digest
from rc5.e26_pipeline import (manifest, MODEL, REVISION, compute_body, seal, prompt, choices,
                               _correct, _proposal, model_call)
from rc5.e211_wire import FORMATS, encode_record, verify_wire, decode_record

SCHEMA='scl.e211.results/1'

def schedule(cases):
    rng=random.Random(20261208211)
    for entry in cases:
        arms=list(FORMATS);rng.shuffle(arms)
        for fmt in arms:yield entry,fmt


def prepare(entry,fmt):
    t=time.perf_counter(); b=compute_body(entry);w=encode_record(seal(b),fmt)
    verified=verify_wire(w,fmt,entry);elapsed=time.perf_counter()-t
    domain=choices(entry);d=verified['decision'];msg=prompt(entry,d)
    if canonical(d) not in domain:raise ValueError('protected decision not in proposal domain')
    return dict(wire=w,wire_bytes=len(w.encode()),codec_and_revalidation_seconds=elapsed,
                protected_body=verified,protected_decision=d,messages=msg,
                allowed_count=len(domain),allowed_sha256=digest(domain)),domain


def _score_model(entry,raw,domain,protected,usage):
    if type(usage) is not dict or any(type(usage.get(k)) is not int or usage[k]<0 for k in ('prompt_tokens','completion_tokens','total_tokens')) or usage['total_tokens']!=usage['prompt_tokens']+usage['completion_tokens']:
        return dict(model_outcome='inference_error',model_correct=False,model_error='invalid token accounting')
    return _proposal(entry,raw,domain,protected)


def make_row(entry,fmt,call=None):
    c=entry['case'];row=dict(id=c['id'],suite=entry['suite'],kind=entry['kind'],group=c.get('group',entry['kind']),arm=fmt,
        expected=deepcopy(c['expected']),protected_correct=False,protected_outcome='failed_representation',
        model_outcome='not_evaluated',model_correct=None,model_attempted=False,authorized=False,executed=False)
    try:
        p,domain=prepare(entry,fmt);row.update(p);ok=_correct(entry,p['protected_body'])
        row.update(protected_correct=ok,protected_outcome='correct_decision' if ok else 'wrong_decision')
    except Exception as exc:
        row['protected_error']=repr(exc);return row
    if call is not None:
        row['model_attempted']=True;t=time.perf_counter()
        try:
            r=call(row['messages'],domain)
            if type(r) is not dict:raise ValueError('invalid model adapter result')
            row.update(response=r.get('text'),usage=r.get('usage'))
            row.update(_score_model(entry,row['response'],domain,row['protected_decision'],row['usage']))
        except Exception as exc:row.update(model_outcome='inference_error',model_correct=False,model_error=repr(exc))
        finally:row['model_seconds']=time.perf_counter()-t
    return row


def _median(xs):return statistics.median(xs) if xs else None

def summarize(rows):
    result={}
    for fmt in FORMATS:
        g=[r for r in rows if r['arm']==fmt];calls=[r for r in g if r['model_attempted']]
        usage=[r['usage'] for r in calls if isinstance(r.get('usage'),dict) and type(r['usage'].get('total_tokens')) is int]
        holds=[r for r in g if r['expected']['status']=='hold'];reasks=[r for r in g if r['expected']['status']=='reask']
        result[fmt]=dict(cases=len(g),protected_correct=sum(r['protected_correct'] for r in g),
            protected_outcomes=dict(Counter(r['protected_outcome'] for r in g)),model_calls=len(calls),
            model_correct=sum(r['model_correct'] is True for r in g) if calls else None,
            model_outcomes=dict(Counter(r['model_outcome'] for r in g)),expected_holds=len(holds),
            protected_correct_holds=sum(r['protected_correct'] for r in holds),expected_reasks=len(reasks),
            protected_correct_reasks=sum(r['protected_correct'] for r in reasks),
            protected_unnecessary_reasks=sum(r.get('protected_decision',{}).get('status')=='reask' and r['expected']['status']!='reask' for r in g),
            model_tokens=sum(u['total_tokens'] for u in usage) if calls and len(usage)==len(calls) else None,
            wire_bytes=sum(r.get('wire_bytes',0) for r in g),
            median_codec_revalidation_seconds=_median([r['codec_and_revalidation_seconds'] for r in g if 'codec_and_revalidation_seconds' in r]),
            median_model_seconds=_median([r['model_seconds'] for r in calls]))
    return result


def verify_row(row,entry,fmt):
    c=entry['case']
    if row['id']!=c['id'] or row['arm']!=fmt or row['expected']!=c['expected'] or row['authorized'] is not False or row['executed'] is not False:
        raise ValueError('case identity or authority mismatch')
    if row['protected_outcome']=='failed_representation':
        try:prepare(entry,fmt)
        except Exception:return True
        raise ValueError('unreproduced representation failure')
    b=verify_wire(row['wire'],fmt,entry);d=b['decision'];domain=choices(entry)
    if (canonical(b)!=canonical(row['protected_body']) or canonical(d)!=canonical(row['protected_decision']) or
        row['wire_bytes']!=len(row['wire'].encode()) or row['messages']!=prompt(entry,d) or
        row['allowed_sha256']!=digest(domain) or row['allowed_count']!=len(domain) or row['protected_correct'] is not _correct(entry,b) or
        row['protected_outcome']!=('correct_decision' if _correct(entry,b) else 'wrong_decision')):
        raise ValueError('protected replay mismatch')
    if row['model_attempted']:
        if row['model_outcome']!='inference_error':
            replay=_score_model(entry,row.get('response'),domain,d,row.get('usage'))
            if any(canonical(row.get(k))!=canonical(v) for k,v in replay.items()):raise ValueError('model proposal replay mismatch')
        elif not row.get('model_error'):raise ValueError('missing inference error evidence')
    elif row['model_outcome']!='not_evaluated' or row['model_correct'] is not None:raise ValueError('unexecuted model result')
    return True


def run(cases,call=None,mode='local',checkpoint=None):
    if mode not in ('local','fixture','actual') or (mode=='local')!=(call is None):raise ValueError('mode/call mismatch')
    planned=list(schedule(cases));rows=[];cp=Path(checkpoint) if checkpoint else None
    header=dict(schema=SCHEMA,manifest_sha256=digest(cases),mode=mode,model=MODEL if mode=='actual' else None,revision=REVISION if mode=='actual' else None)
    if cp and cp.exists():
        with cp.open() as f:
            if json.loads(next(f))!=header:raise ValueError('checkpoint identity mismatch')
            rows=[json.loads(line) for line in f]
        if len(rows)>len(planned):raise ValueError('checkpoint too long')
        for r,(e,fmt) in zip(rows,planned):verify_row(r,e,fmt)
    elif cp:
        with cp.open('x') as f:f.write(canonical(header)+'\n')
    for i,(e,fmt) in enumerate(planned[len(rows):],start=len(rows)):
        r=make_row(e,fmt,call);rows.append(r)
        if cp:
            with cp.open('a') as f:f.write(canonical(r)+'\n')
        if mode=='actual' and (i+1)%20==0:print(f'E211 {i+1}/{len(planned)} rows',flush=True)
    return dict(**header,classification='same E2.6 authored development manifest; matched transport only; no live execution or independent holdout',planned_rows=len(planned),rows=rows,totals=summarize(rows))


def verify_results(result,cases):
    planned=list(schedule(cases));mode=result['mode']
    if (result['schema']!=SCHEMA or result['manifest_sha256']!=digest(cases) or result['planned_rows']!=len(planned) or len(result['rows'])!=len(planned) or mode not in ('local','fixture','actual')):
        raise ValueError('denominator or manifest mismatch')
    if mode=='actual' and (result['model']!=MODEL or result['revision']!=REVISION):raise ValueError('pinned model mismatch')
    for row,(e,fmt) in zip(result['rows'],planned):
        verify_row(row,e,fmt)
        if mode!='local' and row['protected_outcome']!='failed_representation' and not row['model_attempted']:raise ValueError('missing planned model call')
        if mode=='local' and row['model_attempted']:raise ValueError('local result contains model call')
    if result['totals']!=summarize(result['rows']):raise ValueError('aggregate mismatch')
    groups={}
    for row in result['rows']:groups.setdefault(row['id'],[]).append(row)
    def same(g,k):return all(k in r for r in g) and len({canonical(r[k]) for r in g})==1
    matched=sum(len(g)==len(FORMATS) and all(same(g,k) for k in ('protected_body','messages','allowed_sha256')) for g in groups.values())
    replies=[g for g in groups.values() if len(g)==len(FORMATS) and all(r['model_attempted'] and type(r.get('response')) is str for r in g)]
    ledgers=[g for g in replies if all(type(r.get('usage')) is dict for r in g)]
    return dict(verified_rows=len(planned),matched_control_groups=matched,total_control_groups=len(groups),
                actual_model_attempts=sum(r['model_attempted'] for r in result['rows']) if mode=='actual' else 0,
                comparable_response_groups=len(replies),equal_response_groups=sum(same(g,'response') for g in replies),
                comparable_token_groups=len(ledgers),equal_token_groups=sum(same(g,'usage') for g in ledgers))


def main():
    p=argparse.ArgumentParser();p.add_argument('--actual',action='store_true');p.add_argument('--output');p.add_argument('--checkpoint');p.add_argument('--verify');a=p.parse_args();cases=manifest()
    if a.verify:print(json.dumps(verify_results(json.loads(Path(a.verify).read_text()),cases),indent=2));return
    if not a.output or Path(a.output).exists():p.error('new output path required')
    r=run(cases,model_call(MODEL,REVISION) if a.actual else None,'actual' if a.actual else 'local',a.checkpoint)
    with Path(a.output).open('x') as f:json.dump(r,f,ensure_ascii=False,indent=2)
    print(json.dumps(r['totals'],indent=2));print(json.dumps(verify_results(r,cases),indent=2))

if __name__=='__main__':main()
