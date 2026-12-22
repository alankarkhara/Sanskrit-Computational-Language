"""Typed phonological and grammatical operations, with bounded scope."""
from rc6.panini_recitation29 import _report,_valid_word
from rc6.panini_primitives import VOWELS,CONSONANTS

def derive(**f):
    w=f.get('word',''); op=f.get('operation'); items=[]; blocked=[]
    def add(r,**v):items.append(dict(rule_id=r,license=v))
    if op=='syllable_weight' and _valid_word(f) and len(w)>=3 and w[0] in 'aiufx' and w[1] in CONSONANTS and w[2] in CONSONANTS:
        add('1.4.1',designation='guru',overrides='laghu',segment=w[:3])
    if op=='particle' and w in ('ca','vA','ha') and f.get('substance') is False:
        add('1.4.56',designation='nipata',word=w)
    if op=='vedic_case' and f.get('register')=='Vedic' and f.get('role')=='sampradana':
        add('2.3.62',case_options=['Caturthi','Sasthi'],nonexhaustive=True)
    if op=='root_replacement' and w=='han' and f.get('suffix_class')=='ardhadhatuka' and f.get('lakara')=='Lin' and f.get('meaning')=='benedictive':
        add('2.4.35',forms=['vaD'],intermediate=True,dependent_rule='2.4.42')
    if op=='unadi_role' and f.get('suffix')=='unadi' and w=='kfzi' and f.get('role')=='karman':
        add('3.4.75',role='karman',excluded=['sampradana','apadana'])
    if op=='finite_ending' and w=='pac' and f.get('lakara')=='Lat' and f.get('pada')=='Parasmaipada' and f.get('person')=='Prathama' and f.get('number')=='Eka':
        add('3.4.77',base=w,replaces='l',ending='tip',intermediate='pac+tip')
    if op=='ekadesha' and f.get('left')=='a' and f.get('right')=='i' and f.get('samhitA') is True:
        add('6.1.84',forms=['e'],replaces=['a','i'],dependent_rule='6.1.87')
        add('6.1.85',prior_end='e',next_start='e',merged='e')
        if f.get('subsequent_operation') in ('satva','tuk'):
            add('6.1.86',visible_segments=['a','i'],hidden_replacement='e',scope=f['subsequent_operation'])
    if op=='aluk' and w=='stokAt' and f.get('next_word')=='mukta' and f.get('compound')=='tatpurusha' and f.get('case')=='Pancami':
        add('6.3.1',forms=['stokAt','mukta'],retained_ending='At',dependent_rule='6.3.2')
    if op=='vocative_accent' and _valid_word(f) and f.get('word_is_pada') is True and f.get('prior_is_pada') is True and _valid_word(dict(word=f.get('prior_word'))) and f.get('initial_foot') is False and f.get('category')=='vocative':
        from rc6.panini_recitation29 import accent
        result=accent(word=w,category='vocative',after_word=True,initial_foot=False)
        if any(x['rule_id']=='8.1.19' for x in result['trace']):
            value=next(x['license'] for x in result['value'] if x['rule_id']=='8.1.19')
            add('8.1.16',word=w,**value)
            add('8.1.17',prior_word=f['prior_word'],word=w,**value)
    if op=='pluta' and w in ('E','O') and f.get('duration')==3 and f.get('distance_call') is True:
        add('8.2.106',segments=[['a',1],[{'E':'i','O':'u'}[w],2]],total_morae=3)
    if op=='pluta' and w in ('e','o','E','O') and f.get('duration')==3 and f.get('distance_call') is False and f.get('pragrhya') is False:
        add('8.2.107',segments=[['a',3],['i' if w in 'eE' else 'u',1]],accent='udatta')
    if op=='pluta_junction' and w in ('i','u') and f.get('from_pluta') is True and f.get('samhitA') is True and f.get('next_initial') in tuple(VOWELS):
        add('8.2.108',forms=[{'i':'y','u':'v'}[w]],intermediate=True)
    if op=='ru_nasalization' and _valid_word(f) and w.endswith('A') and f.get('ru_follows') is True and f.get('next_initial') in tuple(VOWELS+'hyvr'):
        add('8.3.3',word=w,nasalized_indices=[len(w)-1],mandatory=True)
    if op=='ru_option' and _valid_word(f) and w.endswith('n') and f.get('register')=='Rgveda' and f.get('next_initial') in tuple('cCwWtT') and f.get('am_follows') is True:
        add('8.3.8',forms=[w,w[:-1]+'r~'],intermediate=True)
    if op=='visarga' and _valid_word(f) and w.endswith('H') and f.get('register')=='Vedic' and f.get('case')=='Pancami':
        if f.get('next_word')=='pari' and f.get('relation')=='over':add('8.3.51',forms=[w[:-1]+'s'],intermediate=True)
        if f.get('next_root')=='pA' and f.get('relation')=='protect':add('8.3.52',forms=[w,w[:-1]+'s'],intermediate=True)
    if op=='satva' and w=='agnisu' and f.get('samhitA') is True and f.get('locative_plural') is True:
        add('8.3.55',forms=['agnizu'],locus=4,dependent_rule='8.3.59')
        add('8.3.57',forms=['agnizu'],trigger='i',locus=4,dependent_rule='8.3.59')
    if op=='satva_augment' and w=='sunoti' and f.get('prefix')=='aBi' and f.get('augment')=='aw' and f.get('samhitA') is True:
        add('8.3.63',forms=['aBi','a','zunoti'],intermediate=True)
    i=f.get('target_index')
    if op=='doubling' and _valid_word(f) and isinstance(i,int) and not isinstance(i,bool) and 0<i<len(w) and w[i] in CONSONANTS:
        v=[w,w[:i]+w[i]+w[i:]]
        if i>=2 and w[i-2] in VOWELS and w[i-1] in 'rh':add('8.4.46',forms=v)
        if w[i-1] in VOWELS and (i==len(w)-1 or w[i+1] in CONSONANTS):add('8.4.47',forms=v)
    a=f.get('accents')
    if op=='accent_sequence' and isinstance(a,list) and len(a)>=2 and all(x in ('udatta','anudatta','svarita') for x in a) and a[:2]==['udatta','anudatta']:
        if len(a)>2 and a[2] in ('udatta','svarita') and f.get('school') not in ('Gargya','Kasyapa','Galava',None):
            blocked.append('8.4.66');add('8.4.67',accents=a,blocked='8.4.66')
        elif len(a)==2 or a[2]=='anudatta' or f.get('school') in ('Gargya','Kasyapa','Galava'):
            add('8.4.66',accents=[a[0],'svarita']+a[2:])
    return _report('residual_typed30',f,items,blocked=blocked)
