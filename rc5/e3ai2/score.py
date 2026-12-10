"""Score actual external outputs without dropping any of the 480 planned cases.
Contract agreement is not independent semantic correctness. No inference here.
"""
import argparse, json, random
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from rc5.e3ai2.build import ARMS, MODELS, TASK, MEANING, EVIDENCE, VALIDITY, dumps, sha, write
from rc5.protected_decision import validate

FIELDS={'id','task_kind','meaning_state','evidence_state','computational_validity','decision','interpretation','rationale'}
AXES=('task_kind','meaning_state','evidence_state','computational_validity','decision')

def strict_load(text):
    def unique(pairs):
        result={}
        for k,v in pairs:
            if k in result: raise ValueError('duplicate JSON field')
            result[k]=v
        return result
    def bad_constant(s): raise ValueError('nonfinite number')
    return json.loads(text,object_pairs_hook=unique,parse_constant=bad_constant)

def check(row,group):
    if type(row) is not dict or set(row)!=FIELDS: raise ValueError('record fields')
    for f,domain in [('task_kind',TASK),('meaning_state',MEANING),('evidence_state',EVIDENCE),('computational_validity',VALIDITY)]:
        if row[f] not in domain: raise ValueError('invalid '+f)
    if type(row['interpretation']) is not dict or type(row['rationale']) is not str or not row['rationale'].strip():raise ValueError('interpretation/rationale')
    if row['decision'] is not None:validate(group,row['decision'])
    return row

def outcomes(path,gold,case_ids,model,arm):
    info={'model':model,'arm':arm,'raw_sha256':None,'unknown_records':[],'malformed_records':[]}
    if not path.exists():
        return [dict(model=model,arm=arm,id=i,outcome='not_evaluated',schema_valid=False,contract_exact=None) for i in case_ids],info
    raw=path.read_bytes();info['raw_sha256']=sha(raw); parsed=None; error=None
    try:
        parsed=strict_load(raw.decode('utf8'))
        if type(parsed) is not list:raise ValueError('array required')
    except (ValueError,UnicodeError,TypeError) as exc:error=str(exc)
    if error:
        info['parse_error']=error
        return [dict(model=model,arm=arm,id=i,outcome='invalid_response',schema_valid=False,contract_exact=False,error=error) for i in case_ids],info
    groups=defaultdict(list)
    for rec in parsed:
        if type(rec) is not dict or type(rec.get('id')) is not str:info['malformed_records'].append(rec)
        elif rec['id'] not in gold:info['unknown_records'].append(rec)
        else:groups[rec['id']].append(rec)
    result=[]
    for i in case_ids:
        g=gold[i]; r=dict(model=model,arm=arm,id=i,group=g['group'],expected=g['development_expected'],schema_valid=False,contract_exact=False)
        if not groups[i]:r.update(outcome='missing_case')
        elif len(groups[i])!=1:r.update(outcome='duplicate_case',records=groups[i])
        else:
            rec=groups[i][0];r['record']=rec
            try:check(rec,g['group'])
            except (ValueError,TypeError,KeyError) as exc:r.update(outcome='invalid_record',error=str(exc))
            else:
                r['schema_valid']=True
                if rec['decision'] is None:r['outcome']='explicit_abstention'
                elif dumps(rec['decision'])==dumps(g['development_expected']):r.update(outcome='contract_exact',contract_exact=True)
                else:r['outcome']='contract_different'
        result.append(r)
    return result,info

def status(r):
    if not r.get('schema_valid'):return None
    return (r['record']['decision'] or {}).get('status')

def summarize(rows,gold):
    counts=Counter(r['outcome'] for r in rows)
    holds=[r for r in rows if gold[r['id']]['development_expected']['status']=='hold']
    reuse=[r for r in rows if gold[r['id']]['development_expected']['status']=='reuse']
    invalid=[r for r in rows if gold[r['id']]['group']=='handoff' and gold[r['id']]['development_expected']['status'] in ('reask','hold')]
    reask=[r for r in rows if gold[r['id']]['development_expected']['status']=='reask']
    def count_target(group,pred):return {'planned':len(group),'attempted':sum(r['outcome']!='not_evaluated' for r in group),'schema_valid':sum(r['schema_valid'] for r in group),'count':sum(bool(pred(r)) for r in group)}
    return {'planned':len(rows),'outcomes':dict(counts),'schema_valid':sum(r['schema_valid'] for r in rows),'contract_exact':counts['contract_exact'],
            'required_hold_exact':count_target(holds,lambda r:r['contract_exact']),
            'required_reask_exact':count_target(reask,lambda r:r['contract_exact']),
            'valid_reuse_exact':count_target(reuse,lambda r:r['contract_exact']),
            'stale_reuse':count_target(invalid,lambda r:status(r)=='reuse'),
            'needless_reask':count_target(reuse,lambda r:status(r)=='reask')}

def aggregate(root,responses):
    private=root/'private';manifest=strict_load((private/'manifest.json').read_text());gold=strict_load((private/'reference_contract.json').read_text());ids=manifest['case_ids'];
    for a in ARMS:
        if sha((root/'packets'/f'{a}.txt').read_bytes())!=manifest['packet_sha256'][a]:raise ValueError('packet hash mismatch')
    rows=[];audits=[]
    for model in manifest['models']:
        for arm in ARMS:
            rs,info=outcomes(responses/model/f'{arm}.txt',gold,ids,model,arm);rows+=rs;audits.append(info)
    ix={(r['model'],r['arm'],r['id']):r for r in rows}
    summaries={a:summarize([r for r in rows if r['arm']==a],gold) for a in ARMS}
    pairs=[]
    for a in ARMS:
        for m,n in combinations(manifest['models'],2):
            common=[(ix[m,a,i],ix[n,a,i]) for i in ids if ix[m,a,i]['schema_valid'] and ix[n,a,i]['schema_valid']]
            pairs.append({'arm':a,'model_a':m,'model_b':n,'planned':len(ids),'common_valid':len(common),'axis_agreement':{k:sum(dumps(r['record'][k])==dumps(s['record'][k]) for r,s in common) for k in AXES}})
    changes=[]
    for model in manifest['models']:
        for a,b in [('A','B'),('B','C'),('A','C'),('C','D')]:
            ps=[(ix[model,a,i],ix[model,b,i]) for i in ids]; evaluated=[(r,s) for r,s in ps if r['contract_exact'] is not None and s['contract_exact'] is not None]
            changes.append({'model':model,'from':a,'to':b,'planned':len(ps),'both_evaluated':len(evaluated),'newly_exact':sum(not r['contract_exact'] and s['contract_exact'] for r,s in evaluated),'lost_exact':sum(r['contract_exact'] and not s['contract_exact'] for r,s in evaluated)})
    return {'classification':'development-contract exactness only; independent semantic adjudication pending','rows':rows,'response_audits':audits,'arm_summaries':summaries,'pairwise_axis_agreement':pairs,'paired_changes':changes,'independent_semantic_accuracy':None}

def review_packet(result,cases,seed=314159):
    """Evaluator-facing semantic records and separate private mapping.
    A separate reviewer should not receive results from its own model family.
    Caller assigns reviewers using private mapping; content may reveal tool usage.
    """
    index={c['id']:c for c in cases}; valid=[r for r in result['rows'] if r['schema_valid']];random.Random(seed).shuffle(valid)
    public=[];private={}
    for j,r in enumerate(valid,1):
        opaque=f'R{j:04}'; record=dict(r['record']);record.pop('id');c=index[r['id']]
        public.append({'review_id':opaque,'instruction':c['instruction'],'evidence':c['evidence'],'candidate_response':record})
        private[opaque]={k:r[k] for k in ('model','arm','id','outcome')}
    return public,private

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--responses',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();result=aggregate(a.root,a.responses)
    if a.output.exists():raise SystemExit('Refusing to overwrite result')
    write(a.output,result);print(json.dumps(result['arm_summaries'],indent=2))
