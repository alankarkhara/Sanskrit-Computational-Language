"""CERT29 bounded recitation and clausal accent operations.

Accent descriptors are structural (not audio or Vedic recitation authority).
Inputs are explicit SLP1 word and grammatical circumstances; indefinite
contexts preserve unresolved possibilities. No inferential change to facts.
"""
from rc6.panini_primitives import result,VOWELS
from rc6.panini_clause28 import _matches
from rc6.review import fingerprint

def table(pada, text):
    rules=[]
    for line in text.strip().splitlines():
        if not line.strip() or line.strip().startswith('#'):continue
        n,c,o=line.strip().split(';')
        f={}
        for field in c.split():
            k,v=field.split('=')
            def a(x):return {'true':True,'false':False}.get(x,x)
            f[k]=tuple(map(a,v.split('|'))) if '|' in v else a(v)
        rules.append(('8.'+pada+'.'+n,f,o.strip()))
    return rules

# Deaccented or retained original pitch is a typed operation; no synthetic
# udatta is assumed for a retained word. Exceptions override only the bounded
# default of this module, not all classical rules.
DUP=table('1','''
4; relation=constant_repetition|distributive; double
5; word=pari relation=exclusion; double
6; word=pra|sam|upa|ud relation=metrical_completion register=Vedic; double
7; word=upari|aDi|aDas relation=nearness; double
8; category=vocative initial_sentence=true relation=envy|approval|anger|contempt|threat; double
9; word=eka relation=distributive; double_bahuvrihi
10; relation=distress; double_bahuvrihi
12; category=quality relation=kind_or_degree; double_karmadharaya
13; word=priya|suKa relation=without_difficulty; optional_karmadharaya
14; word=yaTA relation=according_to_each; yathayatham
15; word=dvi relation=secret|boundary|exchange_places|paired_ritual_vessels|plain_manifestation; dvandvam
''')
ACC=table('1','''
19; category=vocative after_word=true; low
24; category=pronoun clitic_eligible=true pronoun=yuzmad|asmad particle=ca|vA|ha|aha|eva; block_clitic
25; category=pronoun clitic_eligible=true pronoun=yuzmad|asmad governor_class=seeing literal_sight=false; block_clitic
26; category=pronoun clitic_eligible=true pronoun=yuzmad|asmad preceding_case=Prathama preceding_has_predecessor=true; optional_clitic
27; category=nominal after_finite=true word=gotra relation=contempt|repetition; low
28; category=finite after_nonfinite_word=true; low
29; category=finite lakara=luw; retain
30; category=finite particle=yad|yadi|hanta|kuvid|net|cet|caR|kaccit|yatra; retain
31; category=finite particle=naha relation=restart; retain
32; category=finite particle=satyam relation=question; retain
33; category=finite particle=aNga opposition=false; retain
34; category=finite particle=hi; retain
35; category=finite particle=hi register=Vedic multiple_verbs=true needs_completion=true; retain
36; category=finite particle=yAvat|yaTA; retain
37; category=finite particle=yAvat|yaTA relation=honour adjacent=true; low
38; category=finite particle=yAvat|yaTA relation=honour intervening_prefix_only=true; low
39; category=finite particle=tu|paSya|paSyata|aha relation=honour; retain
40; category=finite particle=aho relation=honour; retain
41; category=finite particle=aho relation=other; optional
42; category=finite particle=purA relation=haste; optional
43; category=finite particle=nanu relation=seek_permission; retain
44; category=finite particle=kim relation=action_question prefixed=false negated=false; retain
45; category=finite particle=kim_omitted relation=action_question prefixed=false negated=false; optional
46; category=finite preceding_phrase=ehi_manye lakara=lfw relation=jest; retain
47; category=finite particle=jAtu particle_initial=true; retain
48; category=finite particle=kim_cit particle_initial=true; retain
49; category=finite particle=Aho|utAho particle_initial=true adjacent=true; retain
50; category=finite particle=Aho|utAho particle_initial=true adjacent=false; optional
51; category=finite lakara=lfw motion_imperative=true all_roles_different=false; retain
52; category=finite lakara=low motion_imperative=true all_roles_different=false prefixed=false; retain
53; category=finite lakara=low motion_imperative=true all_roles_different=false prefixed=true first_person=false; optional
54; category=finite lakara=low particle=hanta prefixed=true first_person=false; optional
55; category=vocative preceding_particle=Ama intervening_one_word=true addressee_near=false; retain
56; category=finite following_particle=yad|hi|tu register=Vedic; retain
57; category=finite following_particle=cana|cid|iva|gotra|taddhita|amredita; retain_with_gati
58; category=finite following_particle=ca; retain
59; category=finite particle=ca|vA first_verb=true; retain
60; category=finite particle=ha relation=breach first_verb=true; retain
61; category=finite particle=aha relation=assignment|breach first_verb=true; retain
62; category=finite particle=eva omitted_particle=ca|aha emphasis=true first_verb=true; retain
63; category=finite omitted_particle=ca first_verb=true; optional
64; category=finite particle=vE|vAva register=Vedic first_verb=true; optional
65; category=finite paired_words=eka_anya connected=true register=Vedic first_verb=true; optional
66; category=finite preceding_relative=yad; retain
67; category=nominal preceding_praise=kAzWa praised=true; low
68; category=finite preceding_praise=kAzWa praised=true; low_with_gati
69; category=finite following_nominal=contempt gotra_list=false; low_with_gati
70; category=gati following_category=gati; low
71; category=gati following_category=finite following_accent=udatta; low
72; category=vocative initial_sentence=true; ignore_for_position
73; category=vocative general_term=true following_vocative_apposition=true; keep_for_position
74; category=vocative number=Bahu following_vocative_apposition=true following_specific=true; optional_position
''')
PLUTA=table('2','''
84; relation=distant_call; last
85; relation=distant_call word=hE|he; first
86; relation=distant_call school=eastern target_heavy=true target_not_r=true; selected
87; relation=recitation_start word=om; first
88; relation=sacrifice word=ye; first
89; relation=sacrifice replace_ti_by_om=true; om
90; relation=sacrifice is_yajya_end=true; last
91; relation=sacrifice word=brUhi|prezya|SrOzaq|vOzaq|Avaha; first
92; relation=instruct_agnidh following_word=true; first
93; relation=answer_question word=hi; optional_last
94; relation=refuting_restatement; optional_last
95; relation=threat category=amredita; last
96; relation=threat category=finite particle=aNga needs_completion=true; last
97; relation=deliberation register=Vedic; last
98; relation=deliberation register=classical first_alternative=true; last
99; relation=assent_to_request; last
100; relation=question_end|honour; low_last
101; relation=comparison particle=cid; low_last
102; relation=vedic_phrase phrase=upari_svid_AsIt; low_last
103; relation=envy|approval|anger|contempt following_amredita=true; svarita_last
104; relation=breach|blessing|command category=finite needs_completion=true; svarita_last
105; relation=question|reply selected_vowel_valid=true; selected
''')
def _report(op, facts, branches, pending=(), blocked=()):
    r=result(op,facts,branches or None,[b['rule_id'] for b in branches])
    r['exhaustive']=False;r['pending']=sorted(set(pending));r['blocked']=sorted(set(blocked))
    r.pop('digest');r['digest']=fingerprint(r);return r

def _run(op,facts,rows,realize,extra=None):
    bs=[];pending=[]
    for rid,c,action in rows:
        if _matches(facts,c):
            v=realize(action,facts)
            if v is not None:bs.append(dict(rule_id=rid,license=v))
        elif _matches(facts,{k:v for k,v in c.items() if facts.get(k) is not None}):
            pending.append(rid)
    blocked=[]
    if extra:bs,blocked=extra(bs,facts)
    return _report(op,facts,bs,pending,blocked)

def _valid_word(f):
    w=f.get('word')
    return isinstance(w,str) and bool(w) and all(c in VOWELS+'kKgGNcCjJYwWqQRtTdDnpPbBmyrlvSzshMH' for c in w)
def duplicate(**f):
    def realize(a,f):
        if not _valid_word(f):return None
        w=f['word']
        if a=='yathayatham':return dict(surface='yaTAyaTam')
        if a=='dvandvam':return dict(surface='dvandvam')
        d=dict(tokens=[w,w],second_designation='amredita',second_accent='anudatta')
        if a.endswith('bahuvrihi'):d['compound_treatment']='bahuvrihi'
        if a.endswith('karmadharaya'):d['compound_treatment']='karmadharaya'
        if a.startswith('optional'):d['alternatives']=[[w],[w,w]]
        return d
    def extra(bs,f):
        extra=[]
        # These rules actually contribute the second-word accent and whole
        # word duplication; no standalone heading-only witness.
        if any('tokens' in b['license'] for b in bs):
            v=next(b['license'] for b in bs if 'tokens' in b['license'])
            extra=[dict(rule_id='8.1.1',license=dict(tokens=v['tokens'])),dict(rule_id='8.1.3',license=dict(second_accent='anudatta'))]
            if any(b['license'].get('compound_treatment')=='karmadharaya' for b in bs):extra.append(dict(rule_id='8.1.11',license=dict(compound_treatment='karmadharaya')))
        return bs+extra,[]
    return _run('duplication',f,DUP,realize,extra)
def accent(**f):
    def realize(a,f):
        if not _valid_word(f):return None
        w=f['word']
        if a in ('block_clitic','optional_clitic','ignore_for_position','keep_for_position','optional_position'):return dict(operation=a)
        if f.get('initial_foot') is not False:return None
        if a.startswith('low'):return dict(accent_by_vowel=['anudatta' for c in w if c in VOWELS],gati_included=a.endswith('gati'))
        if a.startswith('retain'):return dict(accent='retain_input',gati_included=a.endswith('gati'))
        return dict(alternatives=['retain_input','all_anudatta'])
    def extra(bs,f):
        ids={b['rule_id'] for b in bs};blocked=set()
        if ids&{'8.1.'+str(i) for i in range(29,71)}:blocked.add('8.1.28')
        if ids&{'8.1.37','8.1.38'}:blocked.add('8.1.36')
        if '8.1.55' in ids:blocked.add('8.1.19')
        if ids&{'8.1.73','8.1.74'}:blocked.add('8.1.72')
        selected=[b for b in bs if b['rule_id'] not in blocked]
        if any('accent_by_vowel' in b['license'] for b in selected):
            selected.append(dict(rule_id='8.1.18',license=dict(accent_by_vowel=['anudatta' for c in f['word'] if c in VOWELS])))
        return selected,blocked&ids
    return _run('clausal_accent',f,ACC,realize,extra)
def pluta(**f):
    def realize(a,f):
        if not _valid_word(f):return None
        w=f['word'];positions=[i for i,c in enumerate(w) if c in VOWELS]
        if not positions:return None
        i=positions[0] if a=='first' else positions[-1]
        if a=='selected':
            i=f.get('target_index')
            if type(i) is not int or i not in positions:return None
            if f.get('target_not_r') is True and w[i] in 'fF':return None
            if f.get('target_heavy') is True and w[i] not in 'AIUFXeEoO' and not (i+2<len(w) and w[i+1] not in VOWELS and w[i+2] not in VOWELS):return None
        if a=='om':return dict(surface=w[:i]+'om',operation='replace_ti')
        d=dict(vowel_index=i,morae=3,accent='anudatta' if a.startswith('low') else 'svarita' if a.startswith('svarita') else 'udatta')
        if a.startswith('optional'):d['options']=['ordinary','pluta']
        return d
    def extra(bs,f):
        if any('vowel_index' in b['license'] and b['license']['accent']=='udatta' for b in bs):
            if f.get('sentence_final') is True and any(b['license']['vowel_index']==max(i for i,c in enumerate(f['word']) if c in VOWELS) for b in bs if 'vowel_index' in b['license']):
                bs.append(dict(rule_id='8.2.82',license=dict(ti_start=max(i for i,c in enumerate(f['word']) if c in VOWELS),morae=3,accent='udatta')))
        return bs,[]
    return _run('pluta',f,PLUTA,realize,extra)
