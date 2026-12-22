"""CERT31: bounded metalinguistic, historical-corpus and derivation-order operations.
Never infers social status, authority, real-world meaning or unattested forms.
"""
from rc6.panini_recitation29 import _report
from rc6.panini_primitives import VOWELS

# Independent lexical usage, not computed from the denoted object's count.
NAMES={'paYcAlAH':('Pum','Bahu','region'),'varaRAH':('Pum','Bahu','city'),
       'ApaH':('Stri','Bahu','water'),'dArAH':('Pum','Bahu','wife'),
       'gfhAH':('Pum','Bahu','house'),'sikatAH':('Stri','Bahu','sand')}
# Explicit attested usage pairs from the commentary, not a universal semantics.
MEANINGS={'rAjapuruza':{'head':'puruza','qualified_by':'rAjan','relation':'associated_with'},
          'Opagava':{'head':'descendant','qualified_by':'upagu','relation':'descent'}}
TEMPORAL={'adya':'today','Svas':'tomorrow','hyas':'yesterday'}

def derive(**f):
    items=[];blocked=[]
    def add(r,kind,**v):items.append(dict(rule_id=r,license=dict(evidence_kind=kind,**v)))
    op=f.get('operation');w=f.get('word')
    if op=='conventional_name' and isinstance(w,str) and w in NAMES and f.get('attested_usage') is True:
        g,n,s=NAMES[w]
        add('1.2.53','metalinguistic_policy',word=w,gender=g,number=n,meaning=s,source='lexical_usage',infer_from_referent_count=False)
        if w in ('paYcAlAH','varaRAH') and f.get('derivational_relation_known') is False:
            add('1.2.54','metalinguistic_policy',word=w,derive_taddhita_from_relation=False,apply_lup=False)
        if w in ('paYcAlAH','varaRAH') and f.get('historical_relation_present') is False:
            add('1.2.55','metalinguistic_policy',word=w,retains_name=True,meaning=s)
    if op=='usage_meaning' and isinstance(w,str) and f.get('attested_usage') is True:
        if w in MEANINGS and f.get('kind')=='compound_or_suffix':
            add('1.2.56','metalinguistic_policy',word=w,meaning=MEANINGS[w],source='lexical_usage')
        if w in TEMPORAL and f.get('kind')=='time':
            add('1.2.57','metalinguistic_policy',word=w,relative_time=TEMPORAL[w],absolute_time=None,requires_context=True)
        if w=='upasarjana' and f.get('kind')=='subordination':
            add('1.2.57','metalinguistic_policy',word=w,meaning='subordinate',source='usage',syntactic_role_requires_context=True)
    # Only these attested historical text examples; no social classification of a person.
    if op=='historical_dvandva' and f.get('mode')=='historical_corpus' and f.get('annotation')=='traditional_non_excluded_class' and f.get('members') in (['takzan','ayaskAra'],['rajaka','tantuvAya']):
        a,b=f['members'];surface={'takzan':'takzAyaskAram','rajaka':'rajakatantuvAyam'}[a]
        add('2.4.10','historical_lexical_derivation',surface=surface,number='Eka',gender='Napumsaka',members=[a,b],not_modern_social_policy=True)
    if op=='affix_precedence' and f.get('root')=='kzip' and f.get('prefix')=='vi' and f.get('sense')=='agent' and f.get('feminine_scope') is False:
        # ṇvul/tṛc and exceptional ka have different realized affix forms.
        add('3.1.94','bounded_affix_interaction',affixes=['Rvul','tfc','ka'],surfaces=['vikzepaka','vikzeptf','vikzipa'],optional_exception=True,rule_pair=['3.1.133','3.1.135'])
    if op=='tadraja_designation' and f.get('base')=='paYcAla' and f.get('affix')=='aY' and f.get('license_rule')=='4.1.168' and f.get('sense') in ('descent','king') and f.get('historical_lexical_class')=='janapada_ksatriya':
        add('4.1.174','bounded_designation',designation='tadraja',surface_stem='pAYcAla',affix='aY',license_rule='4.1.168')
    if op=='anga_visibility' and f.get('root')=='han' and f.get('suffix')=='hi' and f.get('same_anga') is True:
        prior='han';after='ja'  # 6.4.36
        # 6.4.105 must inspect the same anga before the substitution.
        would_delete=after.endswith('a');does_delete=prior.endswith('a')
        add('6.4.22','bounded_derivation_order',before=[prior,'hi'],after=[after,'hi'],surface=after+('' if does_delete else 'hi'),hidden_rule='6.4.36',observer='6.4.105',observer_base=prior,without_visibility_rule_deletes_hi=would_delete,actual_deletes_hi=does_delete)
    if op=='tripadi_visibility' and f.get('left')=='asmAv' and f.get('right')=='udDara' and f.get('school')=='Sakalya' and f.get('samhita') is True:
        # 8.3.19 deletes final v after A before vowel; 6.1.87 cannot see that deletion.
        left=f['left'];right=f['right'];after=left[:-1]
        add('8.2.1','bounded_derivation_order',before=[left,right],after=[after,right],observer='6.1.87',observer_left=left,hidden_rule='8.3.19',guna_applies=left[-1] in 'aA' and right[0] in 'iuIU',surface=after+' '+right)
    if op=='nalopa_visibility' and f.get('stem')=='rAjan' and f.get('suffix')=='Bis' and f.get('pada') is True and f.get('observer')=='sup':
        before=f['stem'];after=before[:-1]
        # 7.1.9 ais after a-final stem; must see original n-final rajan.
        affix='Es' if before.endswith('a') else f['suffix']
        add('8.2.2','bounded_derivation_order',before=before,after=after,observer_base=before,observer_rule='7.1.9',affix=affix,surface=after+affix,hidden_rule='8.2.7')
    if op=='mu_visibility' and f.get('stem')=='adas' and f.get('suffix')=='wA' and f.get('case')=='Trtiya' and f.get('number')=='Eka':
        # Bounded instrumental singular, after replacement of s by a etc.
        before='ada';after=before[0]+'mu';affix='nA' if after.endswith('u') else 'wA'
        add('8.2.3','bounded_derivation_order',before=before,after=after,visible_rule='8.2.80',observer='7.3.120',observer_base=after,affix=affix,surface=after+affix)
    if op=='historical_greeting' and f.get('mode')=='historical_corpus' and f.get('annotation')=='traditional_greeting_eligible' and f.get('phrase')=='AyuzmAn Bava devadatta':
        phrase=f['phrase'];i=max(i for i,c in enumerate(phrase) if c in VOWELS)
        add('8.2.83','historical_recitation',phrase=phrase,vowel_index=i,morae=3,accent='udatta',not_modern_social_policy=True)
    if op=='name_retroflexion' and isinstance(w,str) and f.get('proper_name') is True:
        i=f.get('index')
        # Bounded i/u and velar triggers only; no intervening segments.
        if type(i) is int and 0<i<len(w)-1 and w[i:i+2]=='se' and w[i-1] in 'iIuUkKGN':
            add('8.3.99','bounded_phonology',forms=[w[:i]+'z'+w[i+1:]],intermediate=True,index=i)
    return _report('cert31_closure',f,items,blocked=blocked)
