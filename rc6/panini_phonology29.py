"""CERT29 bounded tripadi operations, SLP1 strings with explicit annotations."""
from rc6.panini_primitives import result,VOWELS,CONSONANTS
from rc6.panini_recitation29 import table,_run,_valid_word

PHON3=table('3','''
1; register=Vedic case=Vocative number=Eka base_affix=vas; ru_end
5; word=sam following_augment=suw; ru_end
6; word=pum next_class=khay_followed_by_am; ru_end
9; register=Rgveda same_foot=true next_class=at long_before_final_n=true; ru_end_n
10; word=nFn next_initial=p; ru_end_n
11; word=svatavAn next_word=pAyu; ru_end_n
12; word=kAn next_word=kAn next_is_amredita=true; ru_end_n
18; previous_ru=true sound=y|v school=Sakatayana; light_effort
20; previous_ru=true sound=y|v preceding=o school=Gargya; elide_sound
21; previous_ru=true sound=y|v next_word=u next_is_particle=true; elide_sound
25; word=sam next_root=rAj next_affix=kvip; retain_end
26; next_prefix=hm word_final_m=true; same_or_anusvara
27; next_prefix=hn word_final_m=true; n_or_anusvara
33; word=u particle=true preceding_class=may next_class=vowel; v_or_u
43; word=dviH|triH relation=frequency next_class=velar_or_labial; optional_visarga_z
44; affix=is|us connected=true compound=false next_class=velar_or_labial; optional_visarga_z
45; affix=is|us compound=true first_member=true next_class=velar_or_labial; visarga_z
47; word=aDaH|SiraH next_word=pada; visarga_s
49; register=Vedic next_class=velar_or_labial next_word_not_pra=true next_is_amredita=false; optional_visarga_s
50; register=Vedic next_word=kaH|karat|karati|kfDi|kfta stem_not_aditi=true; visarga_s
53; register=Vedic case=Genitive next_word=pati|putra|pfzWa|pAra|pada|payas|poza; visarga_s
54; register=Vedic word=iqAyAH case=Genitive next_word=pati|putra|pfzWa|pAra|pada|payas|poza; optional_visarga_s
75; word=pariskanda region=eastern|bharata; retain_s
83; compound=true first=jyotis|Ayus word=stoma; initial_z
86; prefix=aBi|nis root=stan relation=sound_name; optional_initial_z
89; first=ni|nadI root=snA relation=skill; initial_z
90; word=pratisnAta relation=thread; first_s_to_z
91; word=kapisTala relation=gotra; first_s_to_z
92; word=prasWa relation=leader; first_s_to_z
93; word=vistara relation=tree|seat; first_s_to_z
94; word=vistara relation=metre_name; first_s_to_z
95; first=gavi|yuDi word=sTira; initial_z
100; first_class=nakshatra relation=proper_name target_sound=s following=e; optional_s_to_z
102; word=nis next_root=tap repeated_action=false; final_s_to_z
103; register=Vedic same_foot=true target_sound=s next_word=tad|tatakzus|tvam; final_s_to_z
104; register=Yajurveda same_foot=true target_sound=s next_word=tad|tatakzus|tvam teacher_variant=true; optional_final_s_to_z
105; register=Vedic teacher_variant=true first_class=valid_retroflex_trigger word=stuta|stoma; initial_z
106; register=Vedic teacher_variant=true first_class=valid_retroflex_trigger compound=true target_sound=s; first_s_to_z
107; register=Vedic compound=true first_class=valid_retroflex_trigger word=su particle=true; initial_z
108; register=Vedic compound=true first_class=valid_retroflex_trigger root=san n_elided=true word=sa; initial_z
109; register=Vedic first=pftanA|fta root=sah; initial_z
114; word=pratistabDa|nistabDa; retain_s
116; root=stamB|siv|sah affix=caN; retain_s
119; register=Vedic prefix=ni|vi|aBi intervening_at=true target_sound=s; optional_s_to_z
''')
PHON4=table('4','''
3; compound=true relation=proper_name first_has_retroflex_trigger=true first_ends_g=false; first_n_to_R
4; compound=true relation=proper_name first=purA|miSrakA|siDrakA|SArikA|kowarA|agre word=vana; first_n_to_R
5; compound=true first=pra|nir|antar|Sara|ikzu|plakza|Amra|kArzya|Kadira|pIyUkza word=vana; first_n_to_R
6; compound=true first_class=herb|tree word=vana; optional_n_to_R
7; compound=true first_ends_a=true first_has_retroflex_trigger=true word=ahna; first_n_to_R
9; compound=true first_has_retroflex_trigger=true word=pAna relation=region; first_n_to_R
10; compound=true first_has_retroflex_trigger=true word=pAna relation=drinking|instrument; optional_n_to_R
13; compound=true first_has_retroflex_trigger=true second_has_velar=true target_n_class=stem_end|num|case_suffix; first_n_to_R
20; root=an prefix=pra|parA word_final_n=true; final_n_to_R
26; register=Vedic compound=true first_ends_r_vowel=true avagraha=true; first_n_to_R
27; register=Vedic word=nas first_class=root_retroflex|uru|zu; first_n_to_R
38; intervening_word=true candidate_retroflex=true target_sound=n; retain_n
48; word=putrAdinI relation=abuse; block_doubling
49; target_class=sibilant following_class=vowel; block_doubling
50; school=Sakatayana cluster_three_or_more=true; block_doubling
51; school=Sakalya; block_doubling
52; school=teachers previous_vowel_long=true; block_doubling
57; pause=true pragrhya=false; nasalize_final
''')
PHON2=table('2','''
11; base_affix=matup relation=proper_name; matup_m_to_v
12; base_affix=matup relation=proper_name word=AsandImat|azWImat|cakrImat|kakzImat|rumaRmat|carmaRmatI; matup_m_to_v
13; word=udanmat relation=ocean; matup_m_to_v
14; word=rAjanmat relation=good_king; matup_m_to_v
15; register=Vedic base_affix=matup base_ends_ir=true; matup_m_to_v
16; register=Vedic base_affix=matup base_ends_an=true; nut_before_affix
17; register=Vedic base_affix=tara|tama base_ends_n=true; nut_before_affix
22; word=pari next_affix=GaY|aNka; r_to_l_optional
47; root=SyE affix=kta relation=non_touch; t_to_n
58; word=vitta relation=wealth|well_known; retain_t
59; word=Bitta relation=fragment; retain_t
60; word=fRa relation=debt; retain_n
61; register=Vedic word=nasatta|nizatta|anutta|pratUrta|sUrta|gUrta; retain_t
67; word=avayAH|SvetavAH|puroqAH; ru_end
70; register=Vedic word=amnas|UDas|avas; ru_or_r
71; register=Vedic word=Buvas sacred_utterance=true; ru_or_r
''')
def derive(**f):
    domain=f.get('domain')
    rows={'pada83':PHON3,'pada84':PHON4,'pada82':PHON2}.get(domain,[])
    a=f.copy()
    def op(action,f):
        if not _valid_word(f):return None
        w=f['word'];nextword=f.get('next_word','')
        def replace(old,new,where='first',optional=False):
            if where=='end':
                if not w.endswith(old):return None
                x=w[:-len(old)]+new
            elif where=='start':
                if not w.startswith(old):return None
                x=new+w[len(old):]
            else:
                if old not in w:return None
                x=w.replace(old,new,1)
            return dict(forms=[w,x] if optional else [x],intermediate=True)
        if action=='ru_end':
            if w[-1] not in 'smH':return None
            return dict(intermediates=[w[:-1]+'r'],marker='u')
        if action=='ru_end_n' and w.endswith('n'):return dict(intermediates=[w[:-1]+'r'],marker='u')
        if action=='ru_or_r':
            if not w.endswith('s'):return None
            return dict(intermediates=[w[:-1]+'r'],marker_options=['u','none'])
        if action=='retain_end':return dict(forms=[w],retain_final=True)
        if action=='retain_s' and 's' in w:return dict(forms=[w],block_retroflex=True)
        if action=='retain_n' and ('n' in w or 'R' in w):return dict(forms=[w],block_retroflex=True)
        if action=='retain_t' and 't' in w:return dict(forms=[w],retain_t=True)
        if action=='light_effort' and f.get('sound') in w:return dict(sound=f['sound'],effort='lighter')
        if action=='elide_sound':return replace(f['sound'],'')
        if action=='same_or_anusvara':return replace('m','M','end',True)
        if action=='n_or_anusvara' and w.endswith('m'):return dict(forms=[w[:-1]+'n',w[:-1]+'M'],intermediate=True)
        if action=='v_or_u':return dict(forms=['u','v'],intermediate=True)
        if action.endswith('visarga_z'):
            if nextword and nextword[0] not in 'kKgGNpPbBm':return None
            return replace('H','z','end',action.startswith('optional'))
        if action.endswith('visarga_s'):return replace('H','s','end',action.startswith('optional'))
        if action=='initial_z':return replace('s','z','start')
        if action=='optional_initial_z':return replace('s','z','start',True)
        if action=='first_s_to_z':return replace('s','z')
        if action=='optional_s_to_z':return replace('s','z',optional=True)
        if action=='final_s_to_z':return replace('s','z','end')
        if action=='optional_final_s_to_z':return replace('s','z','end',True)
        if action=='first_n_to_R':return replace('n','R')
        if action=='optional_n_to_R':return replace('n','R',optional=True)
        if action=='final_n_to_R':return replace('n','R','end')
        if action=='block_doubling':return dict(forms=[w],block_doubling=True)
        if action=='nasalize_final' and w[-1] in 'aAiIuU':return dict(forms=[w],nasal_final_options=[True,False])
        if action=='matup_m_to_v':
            if w.endswith('mat'):return replace('mat','vat','end')
            if w.endswith('matI'):return replace('matI','vatI','end')
            return None
        if action=='nut_before_affix':
            suffix=f.get('base_affix')
            if suffix=='matup':suffix='mat'
            if not isinstance(suffix,str) or not w.endswith(suffix):return None
            return dict(intermediates=[w[:-len(suffix)]+'n'+suffix],augment='nuw')
        if action=='r_to_l_optional':return replace('r','l',optional=True)
        if action=='t_to_n':
            return replace('ta','na','end')
        return None
    def extra(bs,f):
        ids={b['rule_id'] for b in bs};blocked=set()
        if '8.3.45' in ids:blocked.add('8.3.44')
        if '8.3.54' in ids:blocked.add('8.3.53')
        return [b for b in bs if b['rule_id'] not in blocked],blocked&ids
    return _run('tripadi_operation',a,rows,op,extra)
