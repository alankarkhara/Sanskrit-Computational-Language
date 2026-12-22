"""Bounded executable saṃjñā and metagrammatical operations, SLP1.
All outputs follow from explicit inputs; no surface morphology is invented.
"""
from rc6.review import fingerprint

VOWELS='aAiIuUfFxXeEoO'
CONSONANTS='kKgGNcCjJYwWqQRtTdDnpPbBmyrlvSzsh'
SOUNDS=VOWELS+CONSONANTS+'MH'
TIN='tip tas Ji sip Tas Ta mip vas mas ta AtAm Ja TAs ATAm Dvam iw vahi mahiN'.split()
SUP='su O jas am Ow Sas wA ByAm Bis Ne ByAm Byas Nasi ByAm Byas Nas os Am Ni os sup'.split()
def result(op,args,value,rules):
    x=dict(operation=op,premises=args,status='licensed' if rules else 'unsupported',
           value=value,trace=[dict(rule_id=r,source='https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/'+r[0]+'/'+r+'.htm') for r in rules],authorized=False,executed=False)
    x['digest']=fingerprint(x)
    return x
def derive(op, **a):
    v=None;r=[]
    # Explicit input domains: one phoneme, phoneme sequence, or indexed affix.
    if op=='grade' and set(a)=={'sound','grade'}:
        s,g=a['sound'],a['grade']
        if s in tuple('iIuUfFxX') and g in ('guna','vrddhi'):
            v=dict(zip('iIuUfFxX',('e','e','o','o','ar','ar','al','al') if g=='guna' else ('E','E','O','O','Ar','Ar','Al','Al')))[s]
            r=['1.1.3','1.1.2' if g=='guna' else '1.1.1']
    elif op=='grade_class' and set(a)=={'sound'}:
        s=a['sound']
        if s in ('A','E','O'):v='vrddhi';r=['1.1.1']
        elif s in ('a','e','o'):v='guna';r=['1.1.2']
    elif op=='cluster' and set(a)=={'sounds'}:
        s=a['sounds']
        if isinstance(s,str) and len(s)>=2 and all(c in CONSONANTS for c in s):v='samyoga';r=['1.1.7']
    elif op=='nasality' and set(a)=={'oral','nasal'}:
        if a['oral'] is True and a['nasal'] is True:v='anunasika';r=['1.1.8']
    elif op=='homorganic' and set(a)=={'first','second','place_equal','effort_equal'}:
        x,y=a['first'],a['second']
        if x in tuple(VOWELS+CONSONANTS) and y in tuple(VOWELS+CONSONANTS) and a['place_equal'] is True and a['effort_equal'] is True:
            v=(x in VOWELS)==(y in VOWELS);r=['1.1.9'] if v else ['1.1.10']
    elif op=='optional' and a=={'operator':'vibhasa'}:
        v=['apply','omit'];r=['1.1.44']
    elif op=='samprasarana' and set(a)=={'semivowel'}:
        if a['semivowel'] in ('y','v','r','l'):v=dict(y='i',v='u',r='f',l='x')[a['semivowel']];r=['1.1.45']
    elif op=='shorten_ec' and set(a)=={'vowel','shortening_licensed'}:
        if a['vowel'] in ('e','E','o','O') and a['shortening_licensed'] is True:v={'e':'i','E':'i','o':'u','O':'u'}[a['vowel']];r=['1.1.48']
    elif op=='augment' and set(a)=={'base','augment','marker'}:
        b,t,m=a['base'],a['augment'],a['marker']
        if isinstance(b,str) and b and all(c in SOUNDS for c in b) and isinstance(t,str) and t and all(c in SOUNDS for c in t):
            if m in ('w','k'):v=t+b if m=='w' else b+t;r=['1.1.46']
            elif m=='m' and any(c in VOWELS for c in b):
                i=max(i for i,c in enumerate(b) if c in VOWELS)+1;v=b[:i]+t+b[i:];r=['1.1.47']
    elif op=='elision' and set(a)=={'prior','visible','affix','marker'}:
        if isinstance(a['prior'],str) and a['prior'] and a['visible']=='':
            v='lopa';r=['1.1.60']
            if a['affix'] is True and a['marker'] in ('luk','Slu','lup'):v=a['marker'];r.append('1.1.61')
    elif op in ('ti','upadha') and set(a)=={'sounds'}:
        s=a['sounds']
        if isinstance(s,str) and s and all(c in SOUNDS for c in s):
            if op=='ti' and any(c in VOWELS for c in s):v=s[max(i for i,c in enumerate(s) if c in VOWELS):];r=['1.1.64']
            elif op=='upadha' and len(s)>=2:v=s[-2];r=['1.1.65']
    elif op=='duration' and set(a)=={'morae'} and type(a['morae']) is int and a['morae'] in (1,2,3):
        v=['hrasva','dirgha','pluta'][a['morae']-1];r=['1.2.27']
    elif op=='aprikta' and set(a)=={'affix'}:
        if a['affix'] in tuple(SOUNDS):v='aprikta';r=['1.2.41']
    elif op=='weight' and set(a)=={'vowel','following'}:
        s,t=a['vowel'],a['following']
        if s in tuple(VOWELS) and isinstance(t,str) and all(c in VOWELS+CONSONANTS for c in t):
            if s in 'AIUFXeEoO':v='guru';r=['1.4.12']
            elif len(t)>=2 and all(c in CONSONANTS for c in t[:2]):v='guru';r=['1.4.11']
            else:v='laghu';r=['1.4.10']
    elif op=='affix_index' and set(a)=={'series','index'}:
        i=a['index']
        if type(i) is int and a['series'] in ('tin','sup') and 0<=i<(18 if a['series']=='tin' else 21):
            n=['Eka','Dvi','Bahu'][i%3]
            if a['series']=='tin':v=dict(affix=TIN[i],person=['Prathama','Madhyama','Uttama'][(i%9)//3],number=n,designation='vibhakti');r=['1.4.101','1.4.102','1.4.104']
            else:v=dict(affix=SUP[i],number=n,designation='vibhakti');r=['1.4.103','1.4.104']
    elif op=='person' and set(a)=={'same_referent','pronoun'} and a['same_referent'] is True:
        if a['pronoun']=='yuzmad':v='Madhyama';r=['1.4.105']
        elif a['pronoun']=='asmad':v='Uttama';r=['1.4.107']
        elif a['pronoun']=='other':v='Prathama';r=['1.4.108']
    elif op=='junction' and set(a)=={'contact','pause'}:
        if a['contact']=='maximal' and a['pause'] is False:v='samhita';r=['1.4.109']
        elif a['contact']=='none' and a['pause'] is True:v='avasana';r=['1.4.110']
    return result(op,a,v,r)
