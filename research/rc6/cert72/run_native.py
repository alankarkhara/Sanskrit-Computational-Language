"""Fresh native comparisons: exact named example profiles and productive controls."""
import argparse,json
from rc6 import runtime
from rc6.native_backend import NativeBackend
from rc6.sandhi_profiles import _review,KASIKA,KAUMUDI

def surfaces(vs):return sorted({v['surface_slp1'] for v in vs})
def run(binary):
    n=NativeBackend(binary);rows=[]
    def compare(id,words,profile,status,sets=None,selected=None,union=None):
        r=_review(n,words,profile)
        got={k:surfaces(v['variants']) for k,v in r['profiles'].items()}
        exp={k:sorted(v) for k,v in (sets or {}).items()}
        actual=dict(status=r['status'],profiles=got,selected=surfaces(r['selected_candidates']),
            research=surfaces(r['native_research']['variants']) if r['native_research'] else [])
        expected=dict(status=status,profiles=exp,selected=sorted(selected or []),research=sorted(union or []))
        flags=all(r[k] is False for k in ('authorized','executed','normative_authorized','independently_approved','global_exhaustiveness'))
        expected_local=status in ('bounded_profile_verified','clarification_required')
        rows.append(dict(id=id,expected=expected,actual=actual,passed=actual==expected and flags and r['exhaustive_within_model'] is expected_local,report=r))
    # Source citation examples: exact explicit sets, not derived from implementation.
    for left,kas,km in [
        ('agnicit',['agnicicCete','agnicitSete'],['agnicicCete','agnicicSete']),
        ('somasut',['somasucCete','somasutSete'],['somasucCete','somasucSete'])]:
        sets={KASIKA:kas,KAUMUDI:km}
        union=sorted(set(kas+km))
        for p in (None,KASIKA,KAUMUDI):
            compare(left+'_'+str(p),[left,'Sete'],p,'bounded_profile_verified' if p else 'clarification_required',sets,sets.get(p),union)
    for left,right,outputs in [
        ('tat','SivaH',['tacCivaH','tacSivaH']),
        ('etat','Sete',['etacCete','etacSete']),
        ('vidyut','Sete',['vidyucCete','vidyucSete']),
        ('hft','Saya',['hfcCaya','hfcSaya']),
        ('tat','SyenaH',['tacCyenaH','tacSyenaH']),
        ('tad','Sete',['tacCete','tacSete'])]:
        compare(left+'_'+right,[left,right],KAUMUDI,'bounded_profile_verified',{KAUMUDI:outputs},outputs)
    for left,right in [('tat','Slokena'),('tat','carati'),('vAk','Sete'),('ant','Sete'),('tat','S'),('tat','Sivas')]:
        compare(left+'_'+right,[left,right],KAUMUDI,'unsupported_scope')
    compare('nonattested_kasika',['tat','SivaH'],KASIKA,'unsupported_profile')
    compare('unknown_profile',['agnicit','Sete'],'unspecified_school','unsupported_profile')
    # A separate internal nasal transformation invalidates the intentionally
    # narrow boundary-only model, even though native final surfaces agree.
    compare('interaction_nasal',['tat','SAntim'],KAUMUDI,'blocked')
    a=runtime.analyze_sandhi_profiles(['agnicit','Sete'],binary=binary,profile=KASIKA)
    replay=runtime.verify_sandhi_profiles(a,binary=binary,expected_words=['agnicit','Sete'],profile=KASIKA)
    mismatch=not runtime.verify_sandhi_profiles(a,binary=binary,expected_words=['agnicit','Sete'],profile=KAUMUDI)
    return dict(total=len(rows),passed=sum(r['passed'] for r in rows),replay=replay,profile_mismatch_rejected=mismatch,rows=rows)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('binary');a=p.parse_args()
    r=run(a.binary);print(json.dumps(r,indent=2))
    if r['passed']!=r['total'] or not r['replay'] or not r['profile_mismatch_rejected']:raise SystemExit(1)
