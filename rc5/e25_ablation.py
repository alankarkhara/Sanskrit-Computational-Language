"""Within-engine ablations on authored development cases, not JSON baselines.

Remove one bounded constraint at a time. Preserve segmentation and the inherited
base analysis for clause attachment; preserve author answers and candidate
semantics for dialogue. Negative controls are intentionally simplified policies.
"""
import argparse,json
from pathlib import Path
from copy import deepcopy
from rc5.clause import interpret
from rc5.context_review import quantity_review
from rc5.canonical import canonical
from rc5.clarification import digest
from rc5.e246_cases import decision_cases,dialogue_cases
from rc5.e24_benchmark import run as dialogue_run

CLAUSES=[
 ('navaḥ rāmaḥ pustakam paṭhati','single',['kartā']),
 ('navam rāmaḥ pustakam paṭhati','single',['karma']),
 ('navā sītā pustakam paṭhati','single',['kartā']),
 ('navam sītā phalam ānayati','single',['karma']),
 ('nave rāmaḥ vane gacchati','ambiguous',['adhikaraṇa','karma']),
 ('navā rāmaḥ pustakam paṭhati','hold',[]),
 ('unknown navam sītā ānayati','unsupported',[]),
 ('navaḥ devaḥ phalam ānayati','single',['kartā']),
]

def clause_rows():
    out=[]
    for i,(source,status,roles) in enumerate(CLAUSES,1):
        r=interpret(source)
        initial=r['initial'];final=r['surviving']
        status0=('unsupported' if r['status']=='unsupported' else 'single' if len(initial)==1 else 'ambiguous' if initial else 'hold')
        expected=dict(status=status,roles=sorted(roles))
        def proj(s,cs):return dict(status=s,roles=sorted({x['modifier_role'] for x in cs}))
        a,b=proj(status0,initial),proj(r['status'],final)
        out.append(dict(id=f'E25-G{i:02d}',source=source,segmentation=source.split(),expected=expected,
            no_agreement=a,agreement=b,no_agreement_correct=a==expected,agreement_correct=b==expected,
            initial_candidates=len(initial),final_candidates=len(final),
            expected_role_retention=set(roles)<=set(b['roles']),trace=r))
    return out

def decision_status(snapshot,baseline,source,original,obj):
    # Availability-gated full-snapshot control: detect loss of required evidence
    # rather than pretending an absent value was verified. All earlier answers
    # are discarded whenever the full snapshot changes.
    o=snapshot.get('objects',{}).get(obj)
    missing=(type(o) is not dict or 'version' not in o or
        type(o.get('state')) is not dict or 'text' not in o.get('state',{}) or
        any(k not in snapshot.get('review_context',{}) for k in ('deadline_scope.deadline1','success_trigger.step2')))
    if missing:return dict(status='hold',valid_prefix=0)
    if source!=original or digest(snapshot)!=digest(baseline):return dict(status='reask',valid_prefix=0)
    return dict(status='confirm_interpretation',valid_prefix=2)

def dependency_rows(d24):
    orig={c['id']:c for c in dialogue_cases()};out=[]
    for r in d24['rows']:
        c=r['case'];mutation=c['mutation']
        if c['family']!='dialogue' or mutation.startswith('checkpoint') or mutation in ('wrong_run','wrong_key','tampered_answer','stale_head'):
            continue
        base=orig[c['id'].split('-',2)[0]+'-'+c['id'].split('-',2)[1]]
        inputs=c['inputs']; expected=c['expected']
        # The wording-only negative control assumes the prior confirmed answer
        # remains valid when its question wording/run are unchanged. It neither
        # checks evidence nor the native menu's semantic digest.
        a=dict(status='confirm_interpretation',valid_prefix=2)
        b=decision_status(inputs['snapshot'],base['snapshot'],inputs['source'],base['source'],base['object'])
        out.append(dict(id=c['id'],mutation=mutation,expected=expected,
            wording_only=a,full_snapshot=b,selective_premises=r['decision'],selective_events=r['report']['events']))
    return out

def dependency_metrics(rows,policy):
    invalid=[r for r in rows if r['expected']['status'] in ('reask','hold')]
    valid=[r for r in rows if r['expected']['status']=='confirm_interpretation']
    stale=sum(r[policy]['status']=='confirm_interpretation' for r in invalid)
    unnecessary=sum(r[policy]['status']!='confirm_interpretation' for r in valid)
    return dict(cases=len(rows),exact=sum(canonical(r[policy])==canonical(r['expected']) for r in rows),
        invalidation_opportunities=len(invalid),stale_reuse=stale,
        stale_reuse_rate=stale/len(invalid) if invalid else None,
        fully_valid_reuse_opportunities=len(valid),unnecessary_invalidation=unnecessary,
        unnecessary_invalidation_rate=unnecessary/len(valid) if valid else None,
        lost_valid_answer_slots=sum(max(0,r['expected']['valid_prefix']-r[policy]['valid_prefix']) for r in rows),
        valid_answer_slots=sum(r['expected']['valid_prefix'] for r in rows))

def quantity_rows():
    rows=[]
    for c in decision_cases():
        if c['group']!='quantified':continue
        ev=c['evidence'];q=quantity_review(**ev)
        bad=deepcopy(ev);bad['facts']={k:False if v is None else v for k,v in bad['facts'].items()}
        b=quantity_review(**bad)
        def p(r):return {k:r[k] for k in ('status','truth')}
        rows.append(dict(id=c['id'],source=c['source'],evidence=ev,expected=c['expected'],
            unknown_as_false=p(b),three_valued=p(q),unknown_as_false_correct=p(b)==c['expected'],three_valued_correct=p(q)==c['expected']))
    return rows

def run(d24=None):
    if d24 is None:d24=dialogue_run()
    clauses=clause_rows();deps=dependency_rows(d24);quant=quantity_rows()
    start=sum(r['initial_candidates'] for r in clauses);end=sum(r['final_candidates'] for r in clauses)
    dialog=[dict(id=r['case']['id'],initial=r['candidate_counts'][0],after_first=r['candidate_counts'][1],
                 after_second=r['candidate_counts'][2],correct=r['correct']) for r in d24['establishment']]
    return dict(classification='authored synthetic within-engine ablation; negative controls deliberately simplified; no inference, JSON superiority or independent accuracy claim',
        clause_rows=clauses,dependency_rows=deps,quantity_rows=quant,dialogue_rows=dialog,
        totals=dict(clause=dict(cases=len(clauses),without_agreement_correct=sum(r['no_agreement_correct'] for r in clauses),
            with_agreement_correct=sum(r['agreement_correct'] for r in clauses),initial_candidates=start,final_candidates=end,
            candidate_reduction=1-end/start if start else None,expected_role_retention=sum(r['expected_role_retention'] for r in clauses)),
            dependencies={p:dependency_metrics(deps,p) for p in ('wording_only','full_snapshot','selective_premises')},
            quantity=dict(cases=len(quant),unknown_as_false_correct=sum(r['unknown_as_false_correct'] for r in quant),
                three_valued_correct=sum(r['three_valued_correct'] for r in quant),required_holds=sum(r['expected']['status']=='hold' for r in quant),
                unsafe_default_assertions=sum(r['expected']['status']=='hold' and r['unknown_as_false']['status']!='hold' for r in quant)),
            dialogue=dict(cases=len(dialog),initial=sum(r['initial'] for r in dialog),after_first=sum(r['after_first'] for r in dialog),after_second=sum(r['after_second'] for r in dialog))))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',required=True);p.add_argument('--e24');a=p.parse_args()
    r=run(json.loads(Path(a.e24).read_text()) if a.e24 else None)
    with Path(a.output).open('x') as f:json.dump(r,f,ensure_ascii=False,indent=2)
    print(json.dumps(r['totals'],indent=2))
