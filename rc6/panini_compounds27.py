"""Typed compound licensing and agreement, CERT27. SLP1.
Only bounded, explicitly established lexical/semantic premises. No unrestricted
compound parser, surface derivation or claim of comprehensive normative scope.
"""
from rc6.panini_primitives import result, VOWELS, SOUNDS

# Each branch: rule, finite preconditions, compound family, optionality.
AB='avyayibhava'
TP='tatpurusha'
BV='bahuvrihi'
D='dvandva'
# Relations are lexical/semantic evidence, NOT sūtra identifiers.
# Frame separation keeps genitive restrictions distinct from unrelated licenses.
R=[]
def add(n,frame,kind=TP,optional=True,**conditions):
    R.append((n,frame,conditions,kind,optional))
add('2.1.12','adverbial',AB,particle=('apa','pari','bahis'),case=5)
add('2.1.16','adverbial',AB,particle='anu',meaning='length_along')
add('2.1.18','adverbial',AB,particle=('pAre','maDye'),case=6)
add('2.1.20','adverbial',AB,left_class='numeral',right_class='river_name')
add('2.1.21','adverbial',AB,right_class='river_name',meaning='external_proper_name')
add('2.1.52','same_reference',left_class='numeral',meaning='collection')
add('2.1.29','case_link',case=2,left_class='time',meaning='continuous_duration')
add('2.1.35','case_link',case=3,meaning='ingredient_mixed_with_food')
add('2.1.43','case_link',case=7,right_affix='krtya',meaning='debt')
add('2.1.45','case_link',case=7,right_affix='kta',left_class='day_night_part')
add('2.1.47','case_link',case=7,right_affix='kta',meaning='contempt')
add('2.1.50','same_reference',left_class=('direction','numeral'),meaning='proper_name')
add('2.1.53','same_reference',left_class='condemned',right_class='condemning_word')
add('2.1.55','same_reference',left_class='comparison_standard',right_class='common_property')
add('2.1.56','same_reference',left_class='compared_entity',right='vyAGra',common_property_explicit=False)
add('2.1.58','same_reference',left=('pUrva','apara','praTama','carama','ajaGanya','samAna','maDya','maDyama','vIra'))
add('2.1.59','same_reference',left='SreRI',right='kfta',meaning='made_into_group')
add('2.1.60','same_reference',left_negated=False,right_negated=True,left_affix='kta',right_affix='kta')
add('2.1.66','same_reference',left_class='class_noun',right_class='commendatory')
add('2.1.69','same_reference',left_class='color',right_class='color')
add('2.1.71','same_reference',left_class='quadruped',right='garBiRI')
add('2.2.2','part_whole',left='arDa',left_gender='Napumsaka')
add('2.2.3','part_whole',left=('dvitIya','tftIya','caturTa','turya'))
add('2.2.4','part_whole',left=('prApta','Apanna'),case=2)
add('2.2.5','measure',left_class='time',meaning='measured_by_time')
add('2.2.17','genitive',optional=False,case=6,right_affix='aka',meaning=('game','livelihood'))
add('2.2.20','upapada',optional=False,right_class='indeclinable',right_affix='Ramul',case=2)
add('2.2.21','upapada',right_class='indeclinable',right_affix='Ramul',case=(3,4,5,6,7))
add('2.2.22','upapada',right_class='indeclinable',right_affix='ktvA',case=(3,4,5,6,7))
add('2.2.25','external',BV,left_class=('indeclinable','near','far','excess','numeral'),right_class='numeral',meaning='approximate_count')
add('2.2.26','external',BV,left_class='direction',right_class='direction',meaning='intermediate_direction')
add('2.2.27','external',BV,identical=True,case=(3,7),meaning='reciprocal_action')
# Established positive baseline and prohibition: no guessing source applicability.
add('2.2.8','genitive',case=6)
BLOCK=[
 ('2.2.10',dict(meaning='selection_from_group')),
 ('2.2.11',dict(right_class=('ordinal','quality','satiated','present_participle','indeclinable','tavya','same_referent'))),
 ('2.2.12',dict(right_affix='kta',meaning='respect')),
 ('2.2.13',dict(right_affix='kta',meaning='place')),
 ('2.2.14',dict(meaning='object_under_2_3_66')),
 ('2.2.15',dict(right_affix=('tfc','aka'),meaning='genitive_agent')),
 ('2.2.16',dict(right_affix=('tfc','aka'),meaning='agent_derivative'))]
# All facts used by the specific grammar frame must be supplied or explicitly None.
def match(conds,f):
    missing=[]
    for k,v in conds.items():
        a=f.get(k)
        if a is None:missing.append(k)
        elif not any(type(a) is type(x) and a==x for x in (v if isinstance(v,tuple) else (v,))):return False,[]
    return not missing,missing

def compound(frame, facts):
    if not isinstance(facts,dict) or frame not in {r[1] for r in R}:raise ValueError('unknown frame')
    allowed={'connected','left','right'}
    for _,fr,c,_,_ in R:
        if fr==frame:allowed.update(c)
    if frame=='genitive':
        for _,c in BLOCK:allowed.update(c)
    if set(facts)-allowed:raise ValueError('undeclared premise')
    if facts.get('connected') is not True:
        return result('compound',dict(frame=frame,**facts),None,[])
    f=dict(facts); hits=[]; missing=[]
    for rid,fr,c,kind,opt in R:
        if fr!=frame:continue
        yes,maybe=match(c,f)
        if yes:hits.append((rid,kind,opt))
        elif maybe:missing+=maybe
    if frame=='genitive':
        if f.get('case')!=6:return result('compound',dict(frame=frame,**facts),None,[])
        # Specific game/livelihood exception overrides ordinary genitive and
        # prohibitions only in its admitted lexical construction.
        if ('2.2.17',TP,False) in hits:
            hits=[('2.2.17',TP,False)];missing=[]
        else:
            for rid,c in BLOCK:
                yes,maybe=match(c,f)
                if yes:return result('compound',dict(frame=frame,**facts),['uncompounded'],[rid])
                missing+=maybe
    if missing or not hits:return result('compound',dict(frame=frame,**facts),None,[])
    vals=sorted({k for _,k,_ in hits}|({'uncompounded'} if any(o for _,_,o in hits) else set()))
    ids=['2.1.1','2.1.3']+[rid for rid,_,_ in hits]
    for k in set(vals):
        if k in (AB,TP,BV):ids.append({AB:'2.1.5',TP:'2.1.22',BV:'2.2.23'}[k])
    if any(rid=='2.1.52' for rid,_,_ in hits):
        vals=sorted((set(vals)-{TP})|{'dvigu_tatpurusha'});ids.append('2.1.23')
    if 'uncompounded' in vals:ids.append('2.1.11')
    return result('compound',dict(frame=frame,**facts),vals,sorted(set(ids)))

def order(kind, words, *, upasarjana=None, exception=None, ghi=None, locative=None, adjective=None, nistha=None):
    if not isinstance(words,(tuple,list)) or len(words)!=2 or any(not isinstance(w,str) or not w or any(c not in SOUNDS for c in w) for w in words):
        raise ValueError('two SLP1 stems required')
    a,b=words; args=dict(kind=kind,words=list(words),upasarjana=upasarjana,exception=exception,ghi=ghi,locative=locative,adjective=adjective,nistha=nistha)
    def emit(i,r,optional=False):
        return result('compound_order',args,[list(words),list(words[::-1])] if optional else [[words[i],words[1-i]]],[r])
    if kind==TP and exception=='rAjadanta' and set(words)=={'rAjan','danta'}:return emit(words.index('rAjan'),'2.2.31')
    if kind=='karmadharaya' and 'kaqAra' in words:return emit(0,'2.2.38',True)
    if kind==BV:
        if exception=='AhitAgni' and set(words)=={'Ahita','agni'}:return emit(0,'2.2.37',True)
        if nistha in (0,1) and not any(x in (0,1) and x!=nistha for x in (locative,adjective)):return emit(nistha,'2.2.36')
        candidates={x for x in (locative,adjective) if x in (0,1)}
        if len(candidates)==1:return emit(candidates.pop(),'2.2.35')
        if len(candidates)>1:return result('compound_order',args,None,[])
    if kind==D:
        if ghi not in (0,1,'neither','both'):return result('compound_order',args,None,[])
        # When multiple ordering criteria disagree, abstain instead of inventing precedence.
        choices=[]
        if ghi in (0,1):choices.append((ghi,'2.2.32'))
        start=[i for i,w in enumerate(words) if w[0] in VOWELS and w[-1]=='a']
        if len(start)==1:choices.append((start[0],'2.2.33'))
        v=[sum(c in VOWELS for c in w) for w in words]
        if v[0]!=v[1]:choices.append((int(v[1]<v[0]),'2.2.34'))
        if choices and len({i for i,_ in choices})==1:return result('compound_order',args,[[words[choices[0][0]],words[1-choices[0][0]]]],[r for _,r in choices])
        return result('compound_order',args,None,[])
    if kind in (TP,AB) and exception is False and upasarjana in (0,1):return emit(upasarjana,'2.2.30')
    return result('compound_order',args,None,[])

def compound_gender(kind, second, second_gender, *, sense=None, exception=None, register=None):
    a=dict(kind=kind,second=second,second_gender=second_gender,sense=sense,exception=exception,register=register)
    if second_gender not in ('Pum','Stri','Napumsaka'):raise ValueError('gender')
    if kind==AB:return result('compound_gender',a,['Napumsaka'],['2.4.18'])
    if kind==TP and second in ('upajYA','upakrama') and sense=='first_initiator':return result('compound_gender',a,['Napumsaka'],['2.4.19','2.4.21'])
    if kind==TP and second=='CAyA' and sense=='mass_of_shade':return result('compound_gender',a,['Napumsaka'],['2.4.19','2.4.22'])
    if kind in (TP,D) and exception is False:return result('compound_gender',a,[second_gender],['2.4.26'])
    return result('compound_gender',a,None,[])

def collective(words, *, category, exact_count=False, approximate=False, opposed=False, substance=True):
    a=dict(words=list(words),category=category,exact_count=exact_count,approximate=approximate,opposed=opposed,substance=substance)
    if len(words)!=2 or not all(isinstance(x,str) and x for x in words) or (exact_count and approximate):return result('collective_number',a,None,[])
    def out(r,vals):return result('collective_number',a,vals,[r])
    pair=set(words)
    if pair=={'daDi','payas'}:return out('2.4.14',['Dvi'])
    if exact_count:return out('2.4.15',['Dvi'])
    if approximate:return out('2.4.16',['Eka','Dvi'])
    if pair=={'go','aSva'}:return out('2.4.11',['Eka'])
    if category in ('body_parts','orchestra_parts','army_parts'):return out('2.4.2',['Eka'])
    if category=='small_creatures':return out('2.4.8',['Eka'])
    if category=='permanent_enemies':return out('2.4.9',['Eka'])
    if category in ('trees','wild_animals','grasses','grain','condiments','domestic_animals','birds'):return out('2.4.12',['Eka','Dvi'])
    if opposed and substance is False:return out('2.4.13',['Eka','Dvi'])
    return result('collective_number',a,None,[])
