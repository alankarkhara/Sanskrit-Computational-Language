"""Typed nominal concord, accent description and metagrammatical operators.
Bounded semantics on declared premises; no arbitrary Sanskrit interpretation.
"""
from rc6.panini_primitives import result,VOWELS,SOUNDS
def number(stem, *, count, generic=False, nakshatra=False, vedic=False, pair=None):
    a=dict(stem=stem,count=count,generic=generic,nakshatra=nakshatra,vedic=vedic,pair=pair)
    if type(count) is not int or count<1:return result('number',a,None,[])
    ordinary='Eka' if count==1 else 'Dvi' if count==2 else 'Bahu'
    def out(r,vals):return result('number',a,vals,[r])
    if nakshatra:
        if pair and set(pair)=={'tizya','punarvasu'} and count>2:return out('1.2.63',['Dvi'])
        if stem in ('PalgunI','prozWapadA') and count==2:return out('1.2.60',['Dvi','Bahu'])
        if stem=='punarvasu' and count==2 and vedic:return out('1.2.61',['Eka','Dvi'])
        if stem=='viSAKA' and count==2 and vedic:return out('1.2.62',['Eka','Dvi'])
    if stem=='asmad' and count in (1,2):return out('1.2.59',[ordinary,'Bahu'])
    if generic and count==1:return out('1.2.58',['Eka','Bahu'])
    return result('number',a,[ordinary],[])
def retention(members, *, same_case, only_gender_diff=False, descent_only=False):
    # member pairs: (lemma, gender), or (lemma, elder/junior)
    a=dict(members=[list(m) for m in members],same_case=same_case,only_gender_diff=only_gender_diff,descent_only=descent_only)
    if same_case is not True or len(members)!=2 or any(len(m)!=2 for m in members):return result('retention',a,None,[])
    x,y=members; pair={x[0],y[0]}
    def out(r,stem,g):return result('retention',a,dict(stem=stem,gender=g,number='Dvi'),[r])
    if x==y and x[1] in ('Pum','Stri','Napumsaka'):return out('1.2.64',x[0],x[1])
    for p,r,s in [({'BrAtf','svasf'},'1.2.68','BrAtf'),({'putra','duhitf'},'1.2.68','putra'),({'pitf','mAtf'},'1.2.70','pitf'),({'SvaSura','SvaSrU'},'1.2.71','SvaSura')]:
        if pair==p and {x[1],y[1]}=={'Pum','Stri'}:return out(r,s,'Pum')
    if only_gender_diff and {x[1],y[1]}=={'Pum','Stri'}:
        m=x if x[1]=='Pum' else y;return out('1.2.67',m[0],'Pum')
    if descent_only and {x[1],y[1]}=={'elder','junior'}:
        m=x if x[1]=='elder' else y;return result('retention',a,dict(stem=m[0],number='Dvi'),['1.2.65'])
    return result('retention',a,None,[])
def concord(stem,gender,number, *, elision, adjective=False, denotes_class=False):
    a=dict(stem=stem,gender=gender,number=number,elision=elision,adjective=adjective,denotes_class=denotes_class)
    if elision=='lup' and gender in ('Pum','Stri','Napumsaka') and number in ('Eka','Dvi','Bahu'):
        if not adjective:return result('concord',a,dict(gender=gender,number=number),['1.2.51'])
        if denotes_class is False:return result('concord',a,dict(gender=gender,number=number),['1.2.51','1.2.52'])
    return result('concord',a,None,[])
def accent(*, contour, morae, vedic=False, preceding=None, following=None, continuous=False):
    a=dict(contour=contour,morae=morae,vedic=vedic,preceding=preceding,following=following,continuous=continuous)
    if morae not in (1,2,3) or type(morae)!=int:return result('accent',a,None,[])
    if contour=='high':return result('accent',a,'udatta',['1.2.29'])
    if contour=='low':return result('accent',a,'anudatta',['1.2.30'])
    if contour=='high_then_low':return result('accent',a,dict(label='svarita',initial_high_morae=0.5),['1.2.31','1.2.32'])
    # Context rules pertain to anudāttas in continuous recitation, not arbitrary prosody.
    if contour=='anudatta' and vedic is True and continuous is True:
        if following in ('udatta','svarita'):return result('accent',a,'sannatara',['1.2.40'])
        if preceding=='svarita' and following=='anudatta':return result('accent',a,'ekasruti',['1.2.39'])
    return result('accent',a,None,[])
def metagrammar(op, **a):
    v=None;ids=[]
    if op=='genitive_target' and set(a)=={'case','explicit_relation','term'} and a['case']==6 and a['explicit_relation'] is False:
        v=dict(substitute_for=a['term']);ids=['1.1.49']
    elif op=='first_of_following' and set(a)=={'following','replacement'}:
        s,t=a['following'],a['replacement']
        if isinstance(s,str) and isinstance(t,str) and s and len(t)==1 and all(c in SOUNDS for c in s+t):v=t+s[1:];ids=['1.1.54']
    elif op=='context_target' and set(a)=={'words','index','case'}:
        w,i,c=a['words'],a['index'],a['case']
        if isinstance(w,list) and all(isinstance(x,str) for x in w) and type(i)==int and 0<=i<len(w):
            if c==7 and i>0:v=dict(index=i-1,target=w[i-1]);ids=['1.1.66']
            if c==5 and i<len(w)-1:v=dict(index=i+1,target=w[i+1]);ids=['1.1.67']
    elif op=='substitution_inheritance' and set(a)=={'original_features','phoneme_specific','exception'}:
        if isinstance(a['original_features'],list) and a['phoneme_specific'] is False and a['exception'] is False:v=list(a['original_features']);ids=['1.1.56']
    elif op=='affix_inheritance' and set(a)=={'features','elision','anga_operation'}:
        if isinstance(a['features'],list) and a['elision'] in ('lopa','luk','Slu','lup'):
            if a['elision'] in ('luk','Slu','lup') and a['anga_operation'] is True:v=[];ids=['1.1.63']
            elif a['elision']=='lopa':v=list(a['features']);ids=['1.1.62']
    elif op=='literal_or_designation' and set(a)=={'word','technical_designation'} and a['technical_designation'] is False:
        v=a['word'];ids=['1.1.68']
    elif op=='ending_scope' and set(a)=={'word','ending'} and isinstance(a['word'],str) and isinstance(a['ending'],str) and a['ending'] and a['word'].endswith(a['ending']):
        v=True;ids=['1.1.72']
    elif op=='ordered_correspondence' and set(a)=={'left','right'} and isinstance(a['left'],list) and isinstance(a['right'],list) and len(a['left'])==len(a['right']) and len(a['left'])>0:
        v=[list(t) for t in zip(a['left'],a['right'])];ids=['1.3.10']
    elif op=='conflict' and set(a)=={'rule_a','rule_b','equal_strength','simultaneous','other_priority'}:
        if a['equal_strength'] is True and a['simultaneous'] is True and a['other_priority'] is False:
            try:
                rs=[a['rule_a'],a['rule_b']];keys=[tuple(map(int,r.split('.'))) for r in rs]
                if all(len(k)==3 and all(i>0 for i in k) for k in keys) and keys[0]!=keys[1]:v=rs[int(keys[1]>keys[0])];ids=['1.4.2']
            except (TypeError,ValueError,AttributeError):pass
    elif op=='upasarjana' and set(a)=={'compound','case_in_rule','fixed_case','order_only'} and a['compound'] is True:
        if a['case_in_rule']==1:v=dict(upasarjana=True,first_position_licensed=True);ids=['1.2.43']
        elif a['fixed_case'] is True and a['order_only'] is False:v=dict(upasarjana=True,first_position_licensed=False);ids=['1.2.44']
    elif op=='feminine_luk' and set(a)=={'base','feminine_affix','subordinate','taddhita_elision'} and a['subordinate'] is True and a['taddhita_elision']=='luk':
        if a['base']=='goRI':v='goRi';ids=['1.2.50']
        elif isinstance(a['base'],str) and a['feminine_affix'] in ('A','I') and a['base'].endswith(a['feminine_affix']):v=a['base'][:-1];ids=['1.2.49']
    elif op=='vowel_duration_scope' and set(a)=={'form','vowel','tapar'} and a['tapar'] is True:
        if a['vowel'] in tuple(VOWELS) and a['form'] in tuple(VOWELS):v=a['form']==a['vowel'];ids=['1.1.70']
    elif op=='vrddha_eastern' and set(a)=={'stem','place_name','eastern_school'} and a['place_name'] is True and a['eastern_school'] is True:
        s=a['stem']
        if isinstance(s,str) and next((x for x in s if x in VOWELS),None) in ('e','o'):v='vrddha';ids=['1.1.75']
    return result(op,a,v,ids)

def recitation(*, setting, utterance, original_accent, distant=False, excluded=False, vedic=False):
    a=dict(setting=setting,utterance=utterance,original_accent=original_accent,distant=distant,excluded=excluded,vedic=vedic)
    if original_accent not in ('udatta','anudatta','svarita'):return result('recitation',a,None,[])
    if setting=='subrahmanya' and vedic is True:
        if original_accent=='svarita' and utterance in ('deva','brahman'):return result('recitation',a,['anudatta'],['1.2.38'])
        if original_accent=='svarita':return result('recitation',a,['udatta'],['1.2.37'])
        return result('recitation',a,[original_accent],['1.2.37'])
    if setting=='address' and distant is True:return result('recitation',a,['ekasruti'],['1.2.33'])
    if setting=='sacrifice' and excluded is False:
        if utterance=='vazaw':return result('recitation',a,['ekasruti','higher'],['1.2.35'])
        return result('recitation',a,['ekasruti'],['1.2.34'])
    if setting=='ordinary_vedic' and vedic is True:return result('recitation',a,['ekasruti',original_accent],['1.2.36'])
    return result('recitation',a,None,[])
