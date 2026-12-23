"""CERT72: source-separated external dental + ś sandhi, bounded replay.

A Kāśikā cited-example inventory is not a universal exclusion rule. The
Kaumudī composition is independently modeled at the sound boundary and
verified against every native history, including optional decisions.
"""
from copy import deepcopy
from rc6.native_backend import NativeBackend
from rc6.source_variants import _native, RULE

SCHEMA='scl.rc6.sandhi-profile-review/1'
KASIKA='kasika_cited_examples'
KAUMUDI='kaumudi_composition'
EXAMPLES={('agnicit','Sete'),('somasut','Sete')}
PROVENANCE={
    KASIKA: ['kasika:8.4.63:two_named_examples'],
    KAUMUDI: ['siddhanta-kaumudi:120-121','laghu-siddhanta-kaumudi:76',
              'whitney:203','ashtadhyayi:8.2.39','ashtadhyayi:8.4.40',
              'ashtadhyayi:8.4.55','ashtadhyayi:8.4.63'],
}
# Deliberately excludes am-extension cases, consonant clusters before t/d,
# nonliteral atoms and final s (which may trigger unrelated visarga rules).
ALPHABET='aAiIuUfFxXeEoOkKgGNcCjJYwWqQRtTdDnpPbBmyrlvSzshMH'
VOWELS='aAiIuUfFxXeEoO'
def _in_scope(words):
    return (isinstance(words,(list,tuple)) and len(words)==2 and
            all(type(w) is str and 2<=len(w)<=100 and set(w)<=set(ALPHABET) for w in words) and
            words[0][-1] in 'td' and words[0][-2] in VOWELS and
            words[1][0]=='S' and words[1][1] in VOWELS+'hyvr' and
            words[1][-1] not in 's')

def expected_paths(words, profile):
    """Independent finite boundary relation. Does not consult native output."""
    if not _in_scope(words):raise ValueError('outside bounded dental/pada/ś+aṭ scope')
    left,right=words;stem=left[:-1];tail=right[1:]
    voiced=[stem+'d',right]
    palatal=[stem+'j',right]
    hard=[stem+'c',right]
    common=[('8.2.39',voiced),('8.4.40',palatal),('8.4.55',hard)]
    aspirate={'surface':stem+'cC'+tail,'steps':common+[('8.4.63',[stem+'c','C'+tail])],
              'choices':{'8.4.40':'Accept','8.4.63':'Accept'}}
    unaspirate={'surface':stem+'cS'+tail,'steps':common,
                'choices':{'8.4.40':'Accept','8.4.63':'Decline'}}
    retained={'surface':stem+'tS'+tail,'steps':[('8.2.39',voiced),('8.4.55',[stem+'t',right])],
              'choices':{'8.4.40':'Decline'}}
    if profile==KAUMUDI:return [aspirate,unaspirate]
    if profile==KASIKA and tuple(words) in EXAMPLES:return [aspirate,retained]
    raise ValueError('source profile not licensed for input')

def _match(report, expected, *, research):
    """Exact set and every required intermediate state/decision, no truncation."""
    exp={p['surface']:p for p in expected}
    variants=report['variants']
    if len(variants)!=len(exp) or {v['surface_slp1'] for v in variants}!=set(exp):
        raise ValueError('native/profile surface set discrepancy')
    for v in variants:
        path=exp[v['surface_slp1']]
        relevant={'8.2.39','8.4.40','8.4.55','8.4.63'}
        trace=[(h['code'],h['result_slp1']) for h in v['history']
               if h['source']=='Ashtadhyayi' and h['code'] in relevant]
        if trace!=path['steps']:raise ValueError('source boundary state/precedence discrepancy')
        wanted=dict(path['choices'])
        if not research:wanted.pop('8.4.40')
        choices=[(c['rule'],c['decision']) for c in v['rule_choices']]
        expected_choices=[(f'Ashtadhyayi("{r}")',d) for r,d in wanted.items()]
        if choices!=expected_choices:raise ValueError('missing or extra optional decision')
    return {v['surface_slp1']:deepcopy(v) for v in variants}

def _review(n, words, profile=None):
    r=dict(schema=SCHEMA,rule_id=RULE,words=deepcopy(words),profile=profile,
           status='unsupported_scope',profiles={},selected_candidates=[],
           native_default=None,native_research=None,questions=[],reason=None,
           exhaustive_within_model=False,global_exhaustiveness=False,
           independently_approved=False,normative_authorized=False,
           authorized=False,executed=False)
    if not _in_scope(words):return r
    words=list(words);r['words']=words
    applicable=[KAUMUDI]+([KASIKA] if tuple(words) in EXAMPLES else [])
    if profile is not None and profile not in applicable:
        r.update(status='unsupported_profile',reason='No licensed cited-example profile for this input.')
        return r
    try:
        q=dict(mode='sandhi',words=words)
        default=_native(n,q);r['native_default']=default
        kp=expected_paths(words,KAUMUDI)
        default_paths=_match(default,kp,research=False)
        r['profiles'][KAUMUDI]=dict(source_scope='bounded_composition_inference',sources=list(PROVENANCE[KAUMUDI]),
                variants=[default_paths[p['surface']] for p in kp],expected_paths=kp)
        if KASIKA in applicable:
            cp=expected_paths(words,KASIKA)
            union={p['surface']:p for p in kp+cp}
            research=_native(n,dict(q,scl_context='kasika_dental_sha_variants'));r['native_research']=research
            all_paths=_match(research,list(union.values()),research=True)
            r['profiles'][KASIKA]=dict(source_scope='exact_named_example_inventory',sources=list(PROVENANCE[KASIKA]),
                    variants=[all_paths[p['surface']] for p in cp],expected_paths=cp)
        r['exhaustive_within_model']=True
        if profile is None:
            r.update(status='clarification_required',questions=['Which explicitly scoped source profile is intended? '+', '.join(applicable)])
        else:
            r.update(status='bounded_profile_verified',selected_candidates=deepcopy(r['profiles'][profile]['variants']),
                reason='Exact only for the declared evidence model; other source paths remain preserved.')
    except (ValueError,KeyError,TypeError) as e:
        r.update(status='blocked',reason=str(e),exhaustive_within_model=False,selected_candidates=[])
    return r

def analyze_sandhi_profiles(words, *, binary, profile=None):
    """Return source-specific finite inventories; never infer a source choice."""
    return _review(NativeBackend(binary),words,profile)

def verify_sandhi_profiles(report, *, binary, expected_words, profile=None):
    """Replay with independently supplied input and profile."""
    return type(report) is dict and report==analyze_sandhi_profiles(expected_words,binary=binary,profile=profile)
