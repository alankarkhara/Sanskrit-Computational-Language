"""Bounded tense/mood/affix licensing on declared speech-act premises.
Outputs are grammatical licenses, not factual commitments or action authority.
SLP1 lakara names; "ordinary" means ordinary contextual rules still required.
"""
from rc6.panini_primitives import result
def derive(*, sense, particle, time, same_agent, proximity, continuous, limit, unit,
           explicit_hope, speed, capacity, supposition_verb, later_muhurta, optative_basis, action_failed):
    a=locals().copy()
    def out(ids,*values):return result('modality',a,sorted(set(values)),['3.3.'+str(n) for n in ids])
    if any(x is None for x in a.values()):return result('modality',a,None,[])
    if time not in ('past','present','future') or not all(type(a[k]) is bool for k in ('same_agent','proximity','continuous','explicit_hope','speed','capacity','supposition_verb','later_muhurta','optative_basis','action_failed')):
        raise ValueError('closed typed context')
    if sense=='prohibition' and particle in ('mA','mA sma'):
        if particle=='mA sma':return out([175,176],'luN','laN')
        return out([175],'luN')
    if sense=='counterfactual' and optative_basis and action_failed and time=='past':return out([140],'lfN')
    if sense=='hope':
        if speed:return out([133],'lfw')
        if explicit_hope:return out([134],'liN')
        return out([132],'present_time','past_time','ordinary')
    if sense=='ordinary_time':
        if time=='future' and limit=='near' and unit=='other_time_division':return out([137],'exclude_anadyatana')
        if time=='future' and limit=='near':return out([136],'exclude_anadyatana')
        if time=='future' and limit=='far':return out([138],'exclude_anadyatana','ordinary')
        if continuous or proximity:
            if proximity and time!='present':return out([131,135],'present_time','ordinary_non_anadyatana')
            return out([135],'exclude_anadyatana')
    if sense=='censure':
        if particle in ('api','jAtu'):return out([142],'law')
        if particle=='kaTam':return out([143],'law','liN')
        if particle=='kim_form':return out([144],'liN','lfw')
        if particle in ('yacca','yatra'):return out([149],'liN')
    if sense in ('disbelief','intolerance'):
        if particle in ('kiMkila','asti_meaning'):return out([146],'lfw')
        if particle in ('jAtu','yad'):return out([147],'liN')
        if particle in ('yacca','yatra'):return out([148],'liN')
        if particle in ('none','kim_form'):return out([145],'liN','lfw')
    if sense=='wonder':
        if particle in ('yacca','yatra'):return out([150],'liN')
        if particle not in ('yadi','yad'):return out([151],'lfw')
    if sense=='certainty' and particle in ('uta','api'):return out([152],'liN')
    if sense=='stated_wish' and particle!='kaccit':return out([153],'liN')
    if sense=='supposition' and capacity and particle=='none':
        if supposition_verb:return out([155],'liN','ordinary')
        return out([154],'liN')
    if sense=='cause_effect':return out([156],'liN','ordinary')
    if sense=='wish_complement':
        if same_agent:return out([158,159],'tumun','liN')
        return out([157],'liN','low')
    if sense=='wish_verb' and time=='present':return out([160],'liN','law')
    if sense in ('direction','permission','time_has_come'):
        if later_muhurta and particle=='sma':return out([165],'low')
        if later_muhurta:return out([163,164],'low','krtya','liN')
        return out([163],'low','krtya')
    if sense=='respectful_request' and particle=='sma':return out([166],'low')
    if sense=='time_to_act':
        if particle=='yad':return out([168],'liN')
        if particle in ('kAla','samaya','velA'):return out([167],'tumun')
    if sense=='worthiness':return out([169],'krtya','tfc','liN')
    if sense in ('necessity','indebtedness'):return out([170,171],'Rini','krtya')
    if sense=='ability':return out([172],'krtya','liN')
    return result('modality',a,None,[])
