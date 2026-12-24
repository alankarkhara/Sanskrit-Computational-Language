"""Preserve frozen raw benchmark; replay additive constructor repairs and full new assertions."""
import argparse,json,sys
from collections import Counter
from pathlib import Path
from translate91 import census
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'cert88'))
from audit import native,projection

def identity(p):return [p['file'],p['current_line'],p['function'],p['helper']]
def compare(p,r):
    actual=sorted({v['surface_slp1'] for v in r['variants']})
    expected=p['expected'];status=r['status']
    result='unsupported' if status=='unsupported_request' else 'exact' if actual==expected else 'extra_only' if set(expected)<set(actual) else 'missing_only' if set(actual)<set(expected) else 'different'
    return dict(status=status,classification=result,expected=expected,actual=actual,reason=r.get('reason'))
def plans():
    p,l=census();f=json.loads((HERE/'fixture-plans.json').read_text())
    if f!=dict(rows=p,remaining=l) or len(p)+len(l)!=316:raise ValueError('source census drift')
    return p,l
def expanded(binary):
    p,l=plans()
    counts=Counter();out=[]
    for i in range(0,len(p),32):
        batch=p[i:i+32]
        for x,r in zip(batch,native(binary,[r['request'] for r in batch])):
            result=compare(x,r)
            extra=[compare(c,v) for c,v in zip(x.get('additional_checks',[]),native(binary,[c['request'] for c in x['additional_checks']]))] if x.get('additional_checks') else []
            clas=result['classification'];predicate=None
            if extra and any(c['classification']!='exact' for c in extra):clas='compound_assertion_nonexact'
            if 'rule_checks' in x:
                z=x['rule_checks'];w=[{s['code'] for s in v['history']} for v in r['variants']]
                predicate=dict(constraint=z,variant_rules=[sorted(t) for t in w],passed=bool(w) and all(z['every_variant_uses'] in t and z['every_variant_excludes'] not in t for t in w))
                clas='unsupported' if r['status']=='unsupported_request' else 'rule_predicate_exact' if predicate['passed'] else 'rule_predicate_nonexact'
                result['classification']='not_surface_comparison'
            counts[clas]+=1
            out.append(dict(identity=identity(x),classification=clas,primary=result,additional=extra,predicate=predicate))
    return dict(plans=len(p),remaining=len(l),counts=counts,rows=out,authorized=False)
def prior90(binary,repair):
    p=json.loads((HERE.parent/'cert90/fixture-plans.json').read_text())['rows']
    old=json.loads((HERE.parent/'cert90/archived-replay.json').read_text())['rows']
    cases=[(x,y) for x,y in zip(p,old) if y['classification']!='exact']
    raw=native(binary,[x['request'] for x,y in cases])
    out=[];cnt=Counter()
    for (x,y),r in zip(cases,raw):
        result=compare(x,r);h=x['helper']
        if result['actual']!=y['actual'] or result['classification']!=y['classification']:
            raise ValueError('historical nonexact request drift')
        ev=dict(identity=identity(x),raw=result)
        if y['classification']=='unsupported':
            # New explicit marker; original request remains untouched.
            q=dict(x['request'],expression=x['request']['expression'].replace('Pum Prathama Eka))','Pum Prathama Eka source-subanta))'))
            ev['corrected_request']=q
            if repair:
                res=native(binary,[q])[0];ev['corrected']=compare(x,res)
                if ev['corrected']['classification']!='exact':raise ValueError('explicit constructor repair failed: '+str(ev))
                cnt['corrected_constructor_exact']+=1
        elif y['classification']=='extra_only':
            alias={'assert_has_upapada_krdanta':'assert_has_krdanta','assert_has_kta':'assert_has_krdanta'}.get(h,h)
            row=dict(x,helper=alias)
            kept=[];removed=[]
            for v in r['variants']:
                why=projection(row,v)
                if why:removed.append(dict(surface=v['surface_slp1'],reasons=why))
                else:kept.append(v['surface_slp1'])
            ev['helper_view']=sorted(set(kept));ev['removed']=removed
            if ev['helper_view']==x['expected']:cnt['helper_exact']+=1
            else:
                cnt['competing_derivation']+=1
                ev['retained_paths']=[dict(surface=v['surface_slp1'],choices=v['rule_choices'],rules=sorted({s['code'] for s in v['history'] if s['source']=='Ashtadhyayi'})) for v in r['variants']]
        else:
            cnt['ignored_raw_nonmatch']+=1
            ev['source_tokens']=x['source_tokens']
        out.append(ev)
    if cnt['helper_exact']!=11 or cnt['competing_derivation']!=1 or cnt['ignored_raw_nonmatch']!=8:raise ValueError('source-scope inventory drift')
    return dict(counts=cnt,rows=out,historical_raw_exact=298,authorized=False)
def controls(binary):
    p=json.loads((HERE.parent/'cert90/fixture-plans.json').read_text())['rows']
    q=next(x['request'] for x in p if x['file']=='kashika_7_1.rs' and x['current_line']==403)
    # Explicit marker cannot be used on a regular nominal or an incomplete cell.
    bad=[dict(q,expression='(samAsa tatpuruza (:avyaya naY) (:sup (:prAtipadika brAhmaRa) Pum Prathama Eka source-subanta))'),
         dict(q,expression=q['expression'].replace('Pum Prathama Eka','Pum source-subanta')),
         dict(q,expression=q['expression'].replace('Pum Prathama Eka','Pum Prathama Eka source-subanta source-subanta'))]
    results=native(binary,bad)
    if any(r['status']!='unsupported_request' for r in results):raise ValueError('constructor admission controls failed')
    return len(bad)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--binary',required=True);p.add_argument('--output',required=True);p.add_argument('--archived',action='store_true');a=p.parse_args()
    r=dict(bridge=expanded(a.binary),prior90=prior90(a.binary,not a.archived),constructor_negative_controls=0 if a.archived else controls(a.binary))
    Path(a.output).write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps(dict(bridge={k:v for k,v in r['bridge'].items() if k!='rows'},prior90=r['prior90']['counts'],constructor_negative_controls=r['constructor_negative_controls'])))
