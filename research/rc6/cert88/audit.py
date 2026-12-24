"""Independent lanes: historical raw, upstream helper projection, source-scoped
CERT66 replacements; no promotion of any frozen benchmark.
"""
import argparse,json,subprocess,sys
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT))
from rc6.native_backend import REV

def native(binary,requests):
    p=subprocess.run([str(Path(binary).resolve()),'--jsonl'],input=''.join(json.dumps(q)+'\n' for q in requests),
                     capture_output=True,text=True,check=True,timeout=180)
    rows=[json.loads(x) for x in p.stdout.splitlines()]
    if len(rows)!=len(requests):raise ValueError('native response count mismatch')
    for r in rows:
        if r.get('schema')!='scl.rc6.native-derivation/1' or r.get('source_revision')!=REV or r.get('authorized') is not False or r.get('executed') is not False:
            raise ValueError('invalid native envelope')
    return [r['report'] for r in rows]

def codes(v):
    return {s['code'] for s in v['history'] if s['source']=='Ashtadhyayi'}

def projection(row,v):
    """Replicate exact pinned Tester filter for these audited helpers only."""
    t=v['surface_slp1'];mode=row['request']['mode'];helper=row['helper'];reasons=[]
    allowed={
        'tinanta':{'assert_has_tip','assert_has_ta','assert_has_hi','assert_has_nal','assert_has_thal','assert_has_lat'},
        'subanta':{'assert_has_sup_1s','assert_has_sup_1d','assert_has_sup_1p','assert_has_sup_2p','assert_has_sup_3s','assert_has_sup_4s','assert_has_sup_ss','assert_has_stri'},
        'samasa':{'assert_has_avyaya_tatpurusha','assert_has_dvitiya_tatpurusha','assert_has_trtiya_tatpurusha'},
        'krdanta':{'assert_has_krdanta'},
        'taddhita':{'assert_has_taddhita','assert_has_artha_taddhita'},
    }
    if helper not in allowed.get(mode,set()):raise ValueError('unreviewed helper filter')
    if any(c['rule']=='Ashtadhyayi("8.4.59")' and c['decision']=='Accept' for c in v['rule_choices']):reasons.append('accepted_8.4.59')
    if (mode in ('tinanta','subanta','krdanta') or helper=='assert_has_artha_taddhita') and 'cS' in t:reasons.append('noisy_cS')
    if mode in ('tinanta','subanta') and t.endswith(('d','q','g','b')):reasons.append('bad_final')
    return reasons

def scoped_cases():
    # CERT66 test cert66_6_4_130_typed_distributive, not the historical inputs.
    def c(x,aff,artha,comp=''):
        return dict(mode='taddhita',expression=f'(tadDita (:samAsa bahuvrIhi (:sup (:prAtipadika {x}) Pum Prathama Bahu) (:sup (:prAtipadika pAda) Pum Prathama Bahu){comp}) {aff} (arTa {artha}))')
    return [(c('dvi','vun','DistributiveUnits'),'dvipadikA','DistributiveUnits',{'6.4.130'}),
            (c('tri','vun','DistributiveUnits'),'tripadikA','DistributiveUnits',{'6.4.130'}),
            (c('vyAGra','yaY','Gotra',' (arTa Resemblance)'),'vEyAGrapadya','Gotra',{'6.4.130','7.3.3'})]

def audit(binary):
    source=json.loads((ROOT/'research/rc6/cert87/fixture-replay.json').read_text())
    reports=native(binary,[x['request'] for x in source])
    counts=Counter();evidence=[];residual=[]
    for row,report in zip(source,reports):
        if report['status'] not in ('derived','no_derivation_returned'):raise ValueError('raw native status drift')
        actual=sorted({v['surface_slp1'] for v in report['variants']})
        if actual!=row['actual'] or report['status']!=row['native_status']:raise ValueError('historical raw drift')
        keep=[];removed=[]
        for v in report['variants']:
            reasons=projection(row,v)
            if reasons:removed.append(dict(surface=v['surface_slp1'],reasons=reasons,rule_choices=v['rule_choices']))
            else:keep.append(v)
        projected=sorted({v['surface_slp1'] for v in keep})
        exact=projected==row['expected']
        counts['helper_exact' if exact else 'helper_nonexact']+=1
        if row['result']=='exact':counts['raw_exact']+=1
        if exact and row['result']!='exact':counts['additional_helper_exact']+=1
        if not exact:residual.append((row,report))
        evidence.append(dict(file=row['file'],line=row['line'],raw=actual,expected=row['expected'],helper_view=projected,removed=removed))
    if len(residual)!=4:raise ValueError('unexpected residual inventory')
    # Preserve both competing compound derivations, with their distinct traces.
    comp=[(r,p) for r,p in residual if r['source_rule_id']=='6.4.11']
    if len(comp)!=1:raise ValueError('missing compound residual')
    row,r=comp[0]
    expected={'bahvAmpi':('6.4.11','5.4.154'),'bahvapkAni':('5.4.154','6.4.11')}
    if {v['surface_slp1'] for v in r['variants']}!=set(expected):raise ValueError('compound alternatives drift')
    for v in r['variants']:
        yes,no=expected[v['surface_slp1']]
        if yes not in codes(v) or no in codes(v):raise ValueError('compound trace conflict')
    cases=scoped_cases();out=native(binary,[c[0] for c in cases]);typed=[]
    for (q,form,artha,required),r in zip(cases,out):
        if r['status']!='derived' or {v['surface_slp1'] for v in r['variants']}!={form}:raise ValueError('source-conditioned forms drift')
        if any(v['artha']!=f'Taddhita({artha})' or not required<=codes(v) for v in r['variants']):
            raise ValueError('source-conditioned trace drift')
        typed.append(dict(request=q,expected=form,required_rules=sorted(required),variants=r['variants']))
    counts['source_conditioned_distinct']=len(typed)+1
    return dict(total=len(source),counts=dict(counts),source_scoped_accounted=counts['helper_exact']+len(typed)+1,
                independent_approval=False,strict_vedic_promoted=False,authorized=False,
                rows=evidence,compound_alternatives=comp[0][1]['variants'],typed_replacements=typed)

def main():
    p=argparse.ArgumentParser();p.add_argument('--binary',required=True);p.add_argument('--output',required=True);a=p.parse_args()
    result=audit(a.binary);Path(a.output).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ('rows','compound_alternatives','typed_replacements')},indent=2))
if __name__=='__main__':main()
