"""Retain raw results, source-specific projections and every subassertion."""
import argparse,json,sys
from collections import Counter
from pathlib import Path
from close92 import plans
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'cert91'))
from replay91 import native,compare,projection,identity

def one(p,r):
    if r["status"] not in ("derived","no_derivation_returned","unsupported_request"):raise ValueError("native backend error")
    e=compare(p,r)
    # An unsupported expression is never a successful negative assertion.
    f=p.get('source_filter')
    variants=r['variants']
    if f:
        kept=[v for v in variants if not (v['surface_slp1'].endswith('e') if f=='not_ends_e' else v['surface_slp1'].endswith(('d','q','g','b')))]
        e['source_view']=sorted({v['surface_slp1'] for v in kept})
        e['source_filter']=f
        e['source_view_exact']=e['source_view']==p['expected'] and r['status']!='unsupported_request'
    if 'required_rule' in p:
        rule=p['required_rule']
        e['required_rule']=rule
        e['rule_predicate_passed']=bool(variants) and all(any(s['code']==rule for s in v['history']) for v in variants)
    return e

def run(binary):
    staged=plans()
    if staged!=json.loads((HERE/'fixture-plans.json').read_text()):raise ValueError('plan drift')
    out=[];counts=Counter()
    for p in staged['rows']:
        checks=[p]+p.get('additional_checks',[])
        results=[one(x,r) for x,r in zip(checks,native(binary,[x['request'] for x in checks]))]
        if any(x['classification']=='unsupported' for x in results):c='unsupported'
        elif all(x['classification']=='exact' and x.get('rule_predicate_passed',True) for x in results):c='raw_exact'
        elif all((x['classification']=='exact' or x.get('source_view_exact',False)) and x.get('rule_predicate_passed',True) for x in results):c='source_filter_exact'
        else:c='nonexact'
        counts[c]+=1
        out.append(dict(identity=identity(p),classification=c,source_ignored=p['source_ignored'],checks=results))
    # Frozen prior CERT91 nonexact results: compare on fresh engine.
    p91=json.loads((HERE.parent/'cert91/fixture-plans.json').read_text())['rows']
    frozen=json.loads((HERE/'cert91-nonexact.json').read_text())
    idx={tuple(identity(p)):p for p in p91}
    older=[];prior_counts=Counter()
    for old in frozen:
        p=idx[tuple(old['identity'])]
        r=native(binary,[p['request']])[0]
        raw=compare(p,r)
        if raw!=old['primary']:raise ValueError('CERT91 raw nonexact drift: '+str(old['identity']))
        kept=[];removed=[]
        for v in r['variants']:
            t=v['surface_slp1']
            if p['helper']=='assert_has_vakya':
                why=(['noisy_cS'] if 'cS' in t else [])+(['bad_final'] if t.endswith(('d','q','g','b')) else [])
            else:
                why=projection(dict(p,helper='assert_has_tip' if p['helper']=='assert_has_tip_no_agama' else p['helper']),v)
            if why:removed.append(dict(surface=t,reasons=why))
            else:kept.append(v)
        source_view=sorted({v['surface_slp1'] for v in kept})
        c='helper_exact' if source_view==p['expected'] else 'retained_nonmatch'
        prior_counts[c]+=1
        older.append(dict(identity=old['identity'],raw=raw,source_view=source_view,removed=removed,classification=c))
    # Reject arbitrary rule choice and malformed frames.
    q=next(p['request'] for p in staged['rows'] if p['request']['mode']=='source_samasa')
    invalid=[dict(q,frame=dict(q['frame'],rule='1.1.1')),dict(q,frame=dict(q['frame'],decision='other')),dict(q,frame=dict(q['frame'],extra=True)),dict(q,expression='(sup (:prAtipadika deva) Pum Prathama Eka)')]
    if any(r['status']!='unsupported_request' for r in native(binary,invalid)):raise ValueError('admission guard')
    return dict(plans=len(out),blocked=len(staged['blocked']),counts=counts,rows=out,prior91_counts=prior_counts,prior91=older,negative_controls=len(invalid),strict_promoted=False,authorized=False)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--binary',required=True);a.add_argument('--output',required=True);a=a.parse_args()
    r=run(a.binary);Path(a.output).write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k not in ('rows','prior91')}))
