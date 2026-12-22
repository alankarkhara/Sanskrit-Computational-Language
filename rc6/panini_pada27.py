"""Bounded pada licensing over explicit kartari lexical/semantic premises.
Exclusions block only the indicated licensing rule, never assert the opposite pada.
"""
from rc6.panini_primitives import result

def pada(root, *, prefix='', sense='', reciprocal=False, reciprocal_word=False,
         motion=False, injury=False, transitive=None, causative=False,
         base_pada=None, construction='', benefit=None, conscious=None, prayoga='Kartari'):
    a=locals().copy()
    def out(n,*values):return result('pada',a,list(values),['1.3.'+str(i) for i in n])
    if prayoga!='Kartari' or any(type(a[k]) is not bool for k in ('reciprocal','reciprocal_word','motion','injury','causative')):
        return result('pada',a,None,[])
    if construction in ('san','am_kr') and base_pada in ('Atmanepada','Parasmaipada'):
        return out([62 if construction=='san' else 63],base_pada)
    if reciprocal:
        if reciprocal_word:return out([16],'exclude_reciprocal_license')
        if motion or injury:return out([15],'exclude_reciprocal_license')
        return out([14],'Atmanepada')
    if causative:
        if root in ('gfD','vaYc') and sense=='deceive':return out([69],'Atmanepada')
        if root=='lI' and sense in ('deceive','honor','humble'):return out([70],'Atmanepada')
        if root=='kf' and prefix=='miTyA' and sense=='repeated_wrong_pronunciation':return out([71],'Atmanepada')
        if sense=='cause_swallow_or_move':return out([87],'Parasmaipada')
        if transitive is False and conscious is True:
            if root in ('pA','dam','Ayam','Ayas','parimuh','ruc','nft','vad','vas'):
                return out([89],'exclude_intransitive_causative_parasmaipada')
            return out([88],'Parasmaipada')
        if sense=='object_becomes_agent':return out([67],'Atmanepada')
        return result('pada',a,None,[])
    if root=='kf':
        if prefix=='vi' and transitive is False:return out([35],'Atmanepada')
        if not prefix and sense in ('fault_disclosure','revile','serve','violence','improve','recount','use'):return out([32],'Atmanepada')
    if root=='nI' and not prefix:
        if sense in ('honor','raise','teach','determine','pay_wages','pay_debt','spend'):return out([36],'Atmanepada')
        if sense=='nonphysical_object_resides_in_agent':return out([37],'Atmanepada')
    if root=='kram' and not prefix and sense in ('unhindered_progress','eagerness','expand'):return out([38],'Atmanepada')
    if root=='jYA' and not prefix and transitive is False:return out([45],'Atmanepada')
    if root=='vad':
        if prefix=='anu' and transitive is False and sense=='joint_speech':return out([49],'Atmanepada')
        if not prefix and sense=='joint_articulate_speech':return out([48],'Atmanepada')
        if not prefix and sense=='cross_purpose_speech':return out([50],'Atmanepada','Parasmaipada')
        if prefix=='apa' and benefit=='agent':return out([73],'Atmanepada')
    if root=='ram' and prefix=='upa' and transitive is True:return out([84],'Parasmaipada')
    if benefit=='explicit_upapada_agent':return out([77],'Atmanepada','Parasmaipada')
    return result('pada',a,None,[])

def vedic_morphology(stem, *, affix, corpus='', sense='', prefix='', negated=False, verse_final=False):
    a=locals().copy()
    def out(r,v):return result('bounded_morphology',a,v,[r])
    if affix=='kyac' and ((stem in ('aSva','vfza') and sense=='sexual_desire') or (stem in ('kzIra','lavaRa') and sense=='yearning')):
        return out('7.1.51',{'intermediate_stem':stem+'s','pending_affix':'kyac'})
    if stem=='go' and affix=='Am' and corpus=='Rgveda' and verse_final is True:
        return out('7.1.57',{'alternatives':['gonAm','gavAm']})
    if stem=='vft' and affix=='Ric+kta' and sense=='study':
        return out('7.2.26',{'attested_branch':'vftta','other_readings_unresolved':True})
    if stem=='hvf' and prefix=='pari' and negated is True and corpus=='Vedic' and affix=='kta+masculine_nominative_plural':
        return out('7.2.32',{'attested_form':'aparihvftAH'})
    if stem in ('yA','sA') and affix=='ka' and corpus=='Vedic':
        return out('7.3.45',{'intermediate_stem':stem,'block_i_substitution':True})
    if stem in ('deva','sumna') and affix=='kyac' and corpus=='Kathaka_Yajus':
        return out('7.4.38',{'intermediate_stem':stem[:-1]+'A','pending_affix':'kyac'})
    return result('bounded_morphology',a,None,[])

def collective_number(category, *, dvandva, repeated=False, never_neuter=False, adjacent_study=False, mixed_gender=False, village=False):
    a=locals().copy()
    if dvandva is True:
        rules={'vedic_school_members':(3,repeated is True),'adhvaryu_sacrifices':(4,never_neuter is True),'text_names':(5,adjacent_study is True),'nonliving_kinds':(6,True),'river_names':(7,mixed_gender is True),'region_names':(7,mixed_gender is True and village is False)}
        if category in rules and rules[category][1]:
            return result('collective_number',a,['Eka'],['2.4.'+str(rules[category][0])])
    return result('collective_number',a,None,[])
