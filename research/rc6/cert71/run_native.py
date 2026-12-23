"""Reproduce exact source-aware controls on an existing native binary."""
import argparse,json
from rc6.source_variants import SAM,SHYAI,VID,ATTESTED,_review
from rc6.native_backend import NativeBackend
from rc6 import runtime

def surfaces(vs):return sorted({v['surface_slp1'] for v in vs})
def run(binary):
    n=NativeBackend(binary)
    checks=[]
    def check(id,group,q,context,profile,expected_status,expected_selected,expected_branches,expected_legacy,expected_profile=None):
        r=_review(n,q,context,profile)
        actual=dict(status=r['status'],selected=surfaces(r['selected_candidates']),
            branches={b['label']:surfaces(b['variants']) for b in r['branches']},
            legacy=surfaces(r['legacy']['variants']) if r['legacy'] else [],
            profile_candidates=surfaces(r.get('profile_candidates',[])))
        expected=dict(status=expected_status,selected=sorted(expected_selected),
            branches={k:sorted(x) for k,x in expected_branches.items()},legacy=sorted(expected_legacy),
            profile_candidates=sorted(expected_profile or []))
        flags=all(r[k] is False for k in ('authorized','executed','normative_authorized','independently_approved','exhaustive'))
        # Full evidence contains actual native histories, including every held path.
        checks.append(dict(id=id,groups=group,passed=actual==expected and flags,actual=actual,expected=expected,report=r))
    # Explicit source-derived branches: 01.0938 versus 01.0934, crossed with
    # both ciNvat choices. Exact legacy set frozen from CERT70.
    sam_forms={
        'Lrt':(['SAmizyate','SAmayizyate'],['Samizyate','Samayizyate']),
        'Lrn':(['aSAmizyata','aSAmayizyata'],['aSamizyata','aSamayizyata']),
        'Lun':(['aSAmizAtAm','aSAmayizAtAm'],['aSamizAtAm','aSamayizAtAm']),
        'AshirLin':(['SAmizIzwa','SAmayizIzwa'],['SamizIzwa','SamayizIzwa']),
        'Lut':(['SAmitA','SAmayitA'],['SamitA','SamayitA']),
    }
    for expr in sorted(SAM):
        la=expr.split(')) (')[1].split()[0]
        a,b=sam_forms[la];branches={'darshana':a,'non_darshana':b}
        q=dict(mode='tinanta',expression=expr,dhatu_pada='Atmanepada')
        for c in (None,'darshana','non_darshana'):
            check(la+'_'+str(c),['6.4.62'],q,c,None,'bounded_context_review' if c else 'clarification_required',branches[c] if c else [],branches,a+b)
    for expr,pref in SHYAI.items():
        suffix='vat' if expr.endswith('ktavatu)') else ''
        stem='prati' if pref else ''
        branches={'disease':[stem+'SIna'+suffix],'prefixed_contact_experiment':[stem+'SIta'+suffix]} if pref else {'solidification':['SIna'+suffix],'contact':['SIta'+suffix]}
        q=dict(mode='krdanta',expression=expr)
        for c in ([None,'disease'] if pref else [None,'solidification','contact']):
            check(expr+'_'+str(c),['8.2.47'],q,c,None,'bounded_context_review' if c else 'clarification_required',branches[c] if c else [],branches,[stem+'SyAna'+suffix])
        if pref:check(expr+'_invalid_contact',['8.2.47'],q,'contact',None,'unsupported_context',[],{},[])
    q=dict(mode='krdanta',expression=VID);branches={'ordinary_gain':['vinna'],'wealth_or_recognition':['vitta']}
    for c in (None,'ordinary_gain','wealth_or_recognition'):
        check('vid_'+str(c),['8.2.58'],q,c,None,'bounded_context_review' if c else 'clarification_required',branches[c] if c else [],branches,['vidita','vinna'])
    for words,attested in ATTESTED.items():
        q=dict(mode='sandhi',words=list(words))
        aspiration=next(x for x in attested if x.endswith('Cete'))
        extra=aspiration[:-4]+'Sete'
        branches={'kasika_attested_examples':sorted(attested),'additional_generated':[extra]}
        for p in (None,'kasika_attested_examples','research_generated'):
            check(words[0]+'_'+str(p),['8.4.63','cert59_review_8_4_63_attested_membership'],q,None,p,'profile_review' if p else 'clarification_required',[],branches,[aspiration,extra],branches[p] if p=='kasika_attested_examples' else sorted(attested|{extra}) if p else [])
    q=dict(mode='krdanta',expression=VID)
    r=runtime.analyze_source_variants(q,binary=binary,context='ordinary_gain')
    replay=runtime.verify_source_variants(r,binary=binary,expected_request=q,context='ordinary_gain')
    mismatch=not runtime.verify_source_variants(r,binary=binary,expected_request=q,context='wealth_or_recognition')
    return dict(total=len(checks),passed=sum(c['passed'] for c in checks),replay_passed=replay,context_mismatch_rejected=mismatch,rows=checks)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('binary');a=p.parse_args()
    result=run(a.binary);print(json.dumps(result,indent=2))
    if result['total']!=result['passed'] or not result['replay_passed'] or not result['context_mismatch_rejected']:raise SystemExit(1)
