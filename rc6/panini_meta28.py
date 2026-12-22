"""Typed rule-scope, phonological and nominal exceptions."""
from rc6.panini_primitives import result,VOWELS,CONSONANTS
# Shiva sutras: marker separated from sounds to avoid confusing e.g. R in a i u R.
SHIVA=(('aiu','R'),('fx','k'),('eo','N'),('EO','c'),('hyvr','w'),('l','R'),('YmNRn','m'),('JB','Y'),('GQD','z'),('jbgqd','S'),('KPCWTcwtkp','y'),('Szs','r'),('h','l'))
def pratyahara(start,marker,*,occurrence=1):
    a=dict(start=start,marker=marker,occurrence=occurrence);items=[];active=False;seen=0
    if type(occurrence) is int and occurrence>0:
        for sounds,it in SHIVA:
            for s in sounds:
                if s==start:seen+=1
                if seen==occurrence and s==start:active=True
                if active:items.append(s)
            if active and it==marker:return result('pratyahara',a,list(dict.fromkeys(items)),['1.1.71'])
    return result('pratyahara',a,None,[])
def phonology(op,**a):
    v=None;r=None
    if op=='pragrhya':
        if a.get('form') and a.get('form').endswith('o') and a.get('vocative_singular') is True and a.get('next')=='iti' and a.get('vedic') is False and a.get('school')=='Sakalya':v=['pragrhya','ordinary'];r='1.1.16'
        elif a.get('form') and a.get('form').endswith(('I','U')) and a.get('case_sense')==7 and a.get('vedic') is True:v=['pragrhya'];r='1.1.19'
    elif op=='edge':
        if isinstance(a.get('items'),list) and len(a['items'])==1:v={'first':a['items'][0],'last':a['items'][0]};r='1.1.21'
    elif op=='substitution_memory' and a.get('original') in tuple(VOWELS) and a.get('following_trigger') is True and a.get('prior_operation') is True:
        exc=('word_end','doubling','varac','y_elision','accent','savarna','anusvara','length','jas','car')
        operation=a.get('operation')
        if operation=='doubling' and a.get('following_vowel') is True:v={'use_original':True};r='1.1.59'
        elif operation in exc:v={'use_original':False};r='1.1.58'
        elif operation=='other_verified':v={'use_original':True};r='1.1.57'
    elif op=='savarna_scope' and a.get('suffix_part') is False and a.get('sound') in tuple('aAiIuUfFxX') and a.get('designation')=='an':
        fam=next(f for f in ('aA','iI','uU','fF','xX') if a['sound'] in f)
        v={'simple_vowels':list(fam),'accent_nasality_not_enumerated':True};r='1.1.69'
    elif op=='duration_target' and a.get('explicit_target') is False and a.get('duration') in ('hrasva','dirgha','pluta') and isinstance(a.get('sounds'),str):
        v=[i for i,s in enumerate(a['sounds']) if s in VOWELS];r='1.2.28'
    # A bounded known vowel family, select candidate with matching place and effort.
    elif op=='closest' and a.get('original') in tuple('aAiIuUfFxX') and isinstance(a.get('candidates'),list) and all(x in tuple('aAiIuUfFxX') for x in a['candidates']):
        fam=next(f for f in ('aA','iI','uU','fF','xX') if a['original'] in f)
        candidates=[x for x in a['candidates'] if x in fam]
        if len(candidates)==1:v=candidates;r='1.1.50'
    return result(op,a,v,[r] if r else [])
def designation(op,**a):
    v=None;r=None
    if op=='numeral' and a.get('affix')=='qati' and a.get('numeral') is True:v='zat';r='1.1.25'
    elif op=='pronoun':
        if a.get('sarva_list') is True and a.get('compound')=='bahuvrihi' and a.get('direction') is True:v=['sarvanaman','ordinary'];r='1.1.28'
        elif a.get('sarva_list') is True and a.get('compound')=='dvandva' and a.get('affix')=='jas':v=['sarvanaman','ordinary'];r='1.1.32'
        elif a.get('affix')=='jas' and a.get('stem')=='sva' and a.get('sense')=='own':v=['sarvanaman','ordinary'];r='1.1.35'
        elif a.get('affix')=='jas' and a.get('stem')=='antara' and a.get('sense') in ('outside','undergarment'):v=['sarvanaman','ordinary'];r='1.1.36'
    elif op=='kit':
        if a.get('root') in ('inD','BU') and a.get('affix')=='liw' and a.get('pit') is False:v=['kit'];r='1.2.6'
        elif a.get('root')=='yam' and a.get('sense')=='marry' and a.get('affix')=='sic' and a.get('pada')=='Atmanepada':v=['kit','ordinary'];r='1.2.16'
        elif a.get('affix') in ('kta','ktavatu') and a.get('it') is True and isinstance(a.get('root'),str) and len(a['root'])>=2 and a['root'][-2]=='u' and a.get('sense') in ('bhava','beginning'):v=['kit','akit'];r='1.2.21'
    elif op=='heading' and a.get('teaching_accent')=='svarita' and a.get('term'):v={'governing_heading':a['term'],'scope_end_unresolved':True};r='1.3.11'
    elif op=='ghi' and a.get('stem')=='pati' and a.get('governed_case')==6 and a.get('vedic') is True:v=['ghi','ordinary'];r='1.4.9'
    elif op=='bha' and a.get('word')=='ayasmaya' and a.get('vedic') is True:v='bha';r='1.4.20'
    elif op=='gati' and a.get('verb_link') is True:
        if a.get('imitative') is True and a.get('followed_iti') is False:v='gati';r='1.4.62'
        elif a.get('word')=='puras' and a.get('indeclinable') is True:v='gati';r='1.4.67'
        elif a.get('word')=='astam' and a.get('indeclinable') is True:v='gati';r='1.4.68'
        elif a.get('word')=='acCa' and a.get('verb_sense') in ('motion','speech'):v='gati';r='1.4.69'
    elif op=='prefix_order' and a.get('designation') in ('gati','upasarga') and a.get('vedic') is True:
        if a.get('position')=='after' and a.get('interposed') is False:v='allowed';r='1.4.81'
        elif a.get('interposed') is True:v='allowed';r='1.4.82'
    elif op=='jest' and a.get('root')=='man' and a.get('sense')=='jest' and a.get('other_person')=='Madhyama':v={'man_person':'Uttama','man_number':'Eka','other_person':'Madhyama'};r='1.4.106'
    return result(op,a,v,[r] if r else [])
def nominal_retention(**a):
    v=None;r=None
    if a.get('same_case') is True:
        if a.get('elder_feminine') and a.get('junior') and a.get('descent_only_difference') is True:v={'retained':a['elder_feminine'],'masculine_treatment':True};r='1.2.66'
        elif a.get('neuter') and a.get('nonneuter') and a.get('gender_only_difference') is True:v={'retained':a['neuter'],'gender':'Napumsaka','number':['Eka','Dvi']};r='1.2.69'
        elif a.get('pronoun') in ('tyad','tad','yad','etad','idam','adas') and a.get('other_nonpronoun'):v={'retained':a['pronoun'],'number':'Dvi'};r='1.2.72'
        elif a.get('female_term') and a.get('male_term') and a.get('domestic_animal_group') is True and a.get('young') is False:v={'retained':a['female_term'],'gender':'Stri','number':'Bahu'};r='1.2.73'
    return result('nominal_retention',a,v,[r] if r else [])
