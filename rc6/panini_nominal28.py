"""Bounded nominal morphology and contextual case exclusions, SLP1."""
from rc6.panini_primitives import result,VOWELS,CONSONANTS
from rc6.panini_relations import derive as relation_derive

def compound_gender(*,members,kind,vedic=False,first_gender=None,ardharca_list=False):
    a=locals().copy();r=None;v=None
    if isinstance(members,(list,tuple)) and len(members)==2 and kind in ('dvandva','tatpurusha'):
        pair=tuple(members)
        if kind=='dvandva' and pair==('aSva','vaqavA') and first_gender in ('Pum','Stri','Napumsaka'):r='2.4.27';v=[first_gender]
        elif kind=='dvandva' and vedic is True and pair in (('hemanta','SiSira'),('ahan','rAtri')) and first_gender in ('Pum','Stri','Napumsaka'):r='2.4.28';v=[first_gender]
        elif members[-1] in ('rAtra','ahna','aha'):r='2.4.29';v=['Pum']
        elif kind=='tatpurusha' and pair==('a','paTa'):r='2.4.30';v=['Napumsaka']
        elif ardharca_list is True and pair==('arDa','fc'):r='2.4.31';v=['Pum','Napumsaka']
    return result('compound_gender',a,v,[r] if r else [])

def anaphoric(*,stem,affix,anaphora,distinct_referent=None):
    a=locals().copy();r=None;v=None
    if anaphora is True and distinct_referent is False:
        if stem in ('idam','etad') and affix in ('am','Ow','Sas','wA','os'):r='2.4.34';v={'replacement':'ena','accent':'anudatta'}
        elif stem=='etad' and affix in ('tra','tas'):r='2.4.33';v={'replacement':'a','suffix':affix,'accent':'anudatta','suffix_accent':'anudatta'}
        elif stem=='idam' and affix in ('ByAm','Bis','Ne','Byas','Nasi','Nas','Am','Ni','sup'):r='2.4.32';v={'replacement':'a','accent':'anudatta'}
    return result('anaphoric',a,v,[r] if r else [])

def lineage(*,stem,affix,relation,number,gender,same_suffixed_word,base_class=None,school=None,region=None,compound=None,base_affix=None):
    a=locals().copy();r=None;v=None
    def out(n,vals):return result('lineage',a,vals,['2.4.'+str(n)])
    if relation=='yuvan' and affix in ('aR','iY'):
        if stem=='tOlvali':return out(61,['retain_affix'])
        if stem=='pEla':return out(59,['luk'])
        if base_class in ('ksatriya_clan','seer','Yit_stem') or base_affix=='Rya':return out(58,['luk'])
        if base_affix=='iY' and school=='eastern':return out(60,['luk'])
    if relation=='gotra' and number=='Bahu' and gender in ('Pum','Napumsaka') and same_suffixed_word is True:
        if stem=='gopavana':return out(67,['retain_affix'])
        if stem=='yaska':return out(63,['luk'])
        if stem in ('atri','Bfgu','kutsa','vasizWa','gotama','aNgiras'):return out(65,['luk'])
        if stem=='tikakitava' and compound=='dvandva':return out(68,['luk'])
        if stem=='upaka' and compound=='none':return out(69,['luk','retain_affix'])
        if stem in ('Agastya','kORqinya'):return out(70,[{'replacement':{'Agastya':'agasti','kORqinya':'kuRqinac'}[stem]}])
        if affix in ('yaY','aY'):return out(64,['luk'])
        if affix=='iY' and region in ('eastern','bharata') and sum(c in VOWELS for c in stem)>1:return out(66,['luk'])
    return result('lineage',a,None,[])

def case_scope(domain,**f):
    """Actual scoped use of earlier relation rule engine plus genitive exceptions."""
    a=dict(domain=domain,**f)
    if domain=='case' and f.get('relation')=='krt_dependent' and f.get('expressed') is False and f.get('role') in ('karta','karman'):
        af=f.get('affix');sense=f.get('sense')
        if ((af=='aka' and sense=='future') or (af=='in' and sense=='indebtedness')):
            return result('case_scope',a,{'exclude':['Sasthi'],'only_krt_dependency':True},['2.3.70'])
        if af in ('Satf','SAnac','u','uka','ktvA','lyap','tumun','tfn','Kal','kta','ktavatu') and f.get('exception') is False and not (af=='kta' and (f.get('present_sense') is True or f.get('locative_participle') is True)):
            return result('case_scope',a,{'exclude':['Sasthi'],'only_krt_dependency':True},['2.3.69'])
    # The actual dependent rule must fire; scope headers alone are never credited.
    try:report=relation_derive(domain,f)
    except ValueError:return result('case_scope',a,None,[])
    if report['values']:
        scope={'karaka':'1.4.23','particle':'1.4.83','case':'2.3.1'}[domain]
        if domain=='case' and f.get('expressed') is not False:return result('case_scope',a,None,[])
        return result('case_scope',a,{'values':report['values'],'dependent_rules':[x['rule_id'] for x in report['trace']]},[scope])
    return result('case_scope',a,None,[])

def special_morphology(*,root,affix,register,stem=None,ending=None,compound=None,case=None):
    a=locals().copy();r=None;v=None
    if register=='Vedic':
        if root=='ad' and affix=='laN' and ending=='tAm':r='2.4.39';v={'intermediate_roots':['Gas','ad'],'not_exhaustive':True}
        elif root=='trE' and affix=='Sap' and ending=='Dvam':r='2.4.73';v={'elision':'luk','attested_surface':'trADvam'}
        elif root=='dA' and affix=='Sap' and ending=='tip':r='2.4.76';v={'block_slu':True,'attested_surface':'dAti'}
    if register=='mantra':
        if root=='Gas' and affix=='cli':r='2.4.80';v={'elision':'luk'}
    if affix=='liw_after_Am' and root=='eD':r='2.4.81';v={'elision':'luk','retained':'eDAm','auxiliary_required':True}
    if compound=='avyayibhava' and isinstance(stem,str) and stem.endswith('a') and case in (3,7) and affix=='sup':
        # Bahulam is not unrestricted optionality. Restrict to bounded lexical
        # examples attested separately, not every stem.
        if stem=='upakfzRa':r='2.4.84';v={'alternatives':['am','ordinary'],'not_exhaustive':True}
    return result('special_morphology',a,v,[r] if r else [])
def accent_group(*,first,first_category,next_word,next_vocative,connected):
    a=locals().copy()
    if first_category=='subanta' and next_vocative is True and connected is True and first and next_word:
        return result('accent_group',a,{'accent_group':[first,next_word],'first_treated_as_part_of_second':True},['2.1.2'])
    return result('accent_group',a,None,[])

def lexical_compound(*,members,meaning,connected):
    a=locals().copy()
    if connected is True and isinstance(members,(tuple,list)):
        rows={('tizWat','go','milking_time'):('2.1.17','tizWadgu','avyayibhava'),('pAtre','samita','censure'):('2.1.48','pAtresamita','tatpurusha'),('mayUra','vyaMsaka','cunning_comparison'):('2.1.72','mayUravyaMsaka','tatpurusha')}
        key=tuple(members)+(meaning,)
        if key in rows:
            rid,word,kind=rows[key]
            return result('lexical_compound',a,{'surface':word,'kind':kind},[rid])
    return result('lexical_compound',a,None,[])
