"""Bounded Chapter 6 morphology. SLP1; annotations must be supplied,
not inferred. Intermediate forms are not full Sanskrit surface derivations.
"""
from rc6.panini_recitation29 import table as _table,_run,_report,_valid_word
from rc6.panini_primitives import VOWELS,CONSONANTS
from rc6.panini_clause28 import _matches

def table(pada,s):
    return [('6'+rid[1:],c,a) for rid,c,a in _table(pada,s)]
SHORT=dict(zip('AIUFX','aiufx'))
LONG={v:k for k,v in SHORT.items()}
C3=table('3','''
75; construction=negative_compound word=na next_word=kula|Ka|pAt|vedas|muci|puMsaka|kzatra|kra; retain
137; word=Sva prior_stem=Svan next_word=danta construction=compound samhitA=true; surface:SvAdanta
32; word=mAtf next_word=pitf region=northern construction=dvandva number=Dvi; surface:mAtarapitarO
33; word=pitf next_word=mAtf register=Vedic construction=dvandva number=Dvi; surface:pitarAmAtarA
34; construction=compound gender=Stri same_referent=true later_gender=Stri homologous_masculine=true ung=false later_ordinal=false later_priyadi=false; masculine
35; construction=suffix gender=Stri homologous_masculine=true following_affix=tasil|tral|ha|atach; masculine
36; construction=suffix gender=Stri homologous_masculine=true following_affix=kyaN|mAnin; masculine
37; construction=compound gender=Stri homologous_masculine=true same_referent=true later_gender=Stri penultimate_k=true; block_masculine
38; construction=compound gender=Stri homologous_masculine=true same_referent=true later_gender=Stri lexical_type=name|ordinal; block_masculine
39; construction=compound gender=Stri homologous_masculine=true same_referent=true later_gender=Stri taddhita_causes_vrddhi=true dyed_or_material=false; block_masculine
40; construction=compound gender=Stri homologous_masculine=true same_referent=true later_gender=Stri body_part_derived=true feminine_I=true next_word_not_manin=true; block_masculine
41; construction=compound gender=Stri homologous_masculine=true same_referent=true later_gender=Stri lexical_type=jati; block_masculine
42; construction=compound gender=Stri homologous_masculine=true compound=karmadharaya; masculine
42; construction=suffix gender=Stri homologous_masculine=true following_affix=jAtIya|deSIya; masculine
44; construction=taddhita first_gender=Stri nadi=true remaining_nadi_class=true following_affix=tarap|tamap; short_optional
45; construction=taddhita first_gender=Stri stem_ugit=true feminine_I=true following_affix=tarap|tamap; short_optional
48; word=tri construction=compound next_word=daSa|viMSati|triMSat numeral=true bahuvrihi=false; replace:trayas
49; word=tri construction=compound next_word=catvAriMSat|paYcASat|zazwi|saptati|navati numeral=true bahuvrihi=false; optional:trayas
51; word=hfdaya next_word=Soka|roga construction=compound; optional:hfd
51; word=hfdaya following_affix=zyaY construction=taddhita; optional:hfd
52; word=pAda next_word=Aji|Ati|ga|upahata construction=compound; replace:pada
54; word=pAda next_word=hima|kAzin|hati construction=compound; replace:pad
55; word=pAda following_affix=Sas relation=verse_foot; replace:pad
56; word=pAda next_word=Goza|miSra|Sabda construction=compound; optional:pad
57; word=udaka construction=compound proper_name=true; replace:uda
58; word=udaka next_word=pezam|vAsa|vAhana|Di construction=compound; replace:uda
59; word=udaka construction=compound second_single_consonant_initial=true relation=to_be_filled; optional:uda
60; word=udaka next_word=manTa|odana|saktu|bindu|vajra|BAra|hAra|vIvaDa|gAha construction=compound; optional:uda
61; construction=compound school=Galava feminine_NI=false; short_ik_optional
62; word=ekA construction=taddhita; short
62; word=ekA construction=compound; short
63; construction=compound proper_name=true feminine_affix=NI|Ap attested=true; short
64; construction=taddhita following_affix=tva feminine_affix=NI|Ap attested=true; short
65; word=izwakA next_word=cita construction=compound; short
65; word=izIkA next_word=tUla construction=compound; short
65; word=mAlA next_word=BArin construction=compound; short
70; word=satya|agada next_word=kAra construction=compound; append:m
71; word=Syena|tila next_word=pAta following_affix=Ya construction=compound; append:m
72; word=rAtri construction=compound later_is_krt=true; append_optional:m
76; construction=negative_numeral word=eka relation=one_less next_word=viMSati|triMSat; append:Ad
77; construction=negative_compound word=na next_word=ga target_class=inanimate; retain_or_an
79; word=saha construction=compound relation=through_text_end|addition; replace:sa
80; word=saha construction=compound relation=second_unseen; replace:sa
81; word=saha construction=avyayibhava next_is_time=false; replace:sa
83; word=saha construction=compound relation=blessing next_word_excluded=false; retain
84; word=samAna construction=compound register=Vedic excluded_member=false; replace:sa
86; word=samAna next_word=brahmacArin relation=same_vedic_school construction=compound; replace:sa
87; word=samAna next_word=tIrTa following_affix=yat construction=compound; replace:sa
88; word=samAna next_word=udara following_affix=yat construction=compound; optional:sa
92; word=vizvak|deva next_root=aYc suffix_elided=true construction=compound; ti_adri
93; word=sam next_root=aYc suffix_elided=true construction=compound; replace:sami
94; word=tiras next_root=aYc a_elided=false suffix_elided=true construction=compound; replace:tiri
95; word=saha next_root=aYc suffix_elided=true construction=compound; replace:saDri
96; word=saha next_word=mAda|sTa register=Vedic construction=compound; replace:saDa
97; word=ap prior_word=dvi|antar|upa construction=compound; replace:I
98; word=ap prior_word=anu construction=compound relation=region; replace:U
99; word=anya construction=compound next_word=ASis|ASA|AsTA|AsTita|utsuka|Uti|kAraka|rAga case_relation=other; append:d
100; word=anya construction=compound next_word=arTa case_relation=other; append_optional:d
103; word=ku construction=compound next_word=tfRa relation=species; replace:kat
105; word=ku construction=compound relation=slight; replace:kA
106; word=ku construction=compound next_word=puruza; optional:kA
107; word=ku construction=compound next_word=uzRa; variants:kava|kA|ku
108; word=ku construction=compound next_word=paTin register=Vedic; optional:kava
110; word=ahna prior_class=numeral|vi|sAya case=Locative number=Eka; optional:ahan
113; word=sah register=Vedic following_affix=lyap attested_context=true; surface:sAQvA
115; construction=compound next_word=karRa relation=ear_mark excluded_member=false samhitA=true; long
117; word=kowara|kiMSulaka construction=compound next_word=vana|giri proper_name=true samhitA=true; long
119; construction=taddhita following_affix=matup many_vowels=true proper_name=true excluded_member=false samhitA=true; long
120; word=Sara construction=taddhita following_affix=matup samhitA=true; long
121; construction=compound next_word=vaha word_not_pilu=true samhitA=true; long_ik
126; word=azwan register=Vedic construction=compound next_word=kapAla samhitA=true; replace:azwA
127; word=citi following_affix=kap samhitA=true; long
128; word=viSva next_word=vasu|rAw construction=compound samhitA=true; long
129; word=viSva next_word=nara proper_name=true construction=compound samhitA=true; long
130; word=viSva next_word=mitra relation=sage construction=compound samhitA=true; long
131; word=soma|aSva|indriya|viSvadevya following_affix=matup register=mantra samhitA=true; long
132; word=ozaDi following_affix=sup case_not_nominative=true register=mantra samhitA=true; long
133; word=tu|nu|Ga|makzu|ta|ku|tra|uruzya register=Rgveda samhitA=true; long
134; next_word=su particle_sun=true register=Rgveda samhitA=true; long_ik
135; category=finite register=Rgveda samhitA=true; long_two_a
136; category=particle register=Rgveda samhitA=true; long_a
139; construction=compound vowel_from_samprasarana=true samhitA=true; long_ik
''')
C4=table('4','''
9; word=vfzan register=Vedic case=Prathama number=Eka; penultimate_long_optional
29; word=und prefix=ava following_affix=GaY; surface:avoda
73; word=yuj register=Vedic lakara=Lan third_person_singular=true; prepend:A
75; word=vf register=Vedic particle=mA lakara=Lun attested=true; prepend:A
86; word=viBU register=Vedic following_affix=am; variants:viBv|viBuv
5; word=tisf|catasf following_affix=nAm register=Vedic; long_optional
45; word=san following_affix=ktic; variants:sA|sa
53; word=jan following_affix=tfc causative=true register=mantra; surface:janitA
54; word=Sam following_affix=tfc causative=true relation=sacrifice; surface:SamitA
57; word=Ap causative=true following_affix=lyap; causative_ay_optional
58; word=yu|plu following_affix=lyap register=Vedic; long
59; word=kzi following_affix=lyap root_sense=decay; long
60; word=kzi following_affix=kta|ktavatu relation_not_nyat=true; long
61; word=kzi following_affix=kta|ktavatu relation=curse|wretchedness; long_optional
76; word=ire register=Vedic category=perfect_middle_3pl; replace:re
95; word=hlAd following_affix=kta|ktavatu; penultimate_short
99; word=tan|pat register=Vedic following_affix_marker=k|N affix_initial_class=vowel; penultimate_delete
102; word=hi prior_root=Sru|SfRu|pF|kf|vf register=Vedic; replace:Di
103; word=hi prior_root_angit=false register=Vedic; replace:Di
127; word=arvan case_not_nom_sg=true negative_compound=false; replace:arvatf
128; word=maGavan register=Vedic attested=true; replace:maGavatf
141; word=Atman following_affix=wA register=mantra; replace:tman
142; word=viMSati following_affix_marker=q; ti_delete
150; affix_type=taddhita following_affix=I consonant_before_y=true; final_ya_delete
151; affix_type=apatya following_affix_type=taddhita following_starts_A=false consonant_before_y=true; final_ya_delete
152; affix_type=apatya following_affix=kyac|cvi consonant_before_y=true; final_ya_delete
153; word=bilvaka following_affix=Ca; elide_affix
162; word=fju following_affix=izWan|imanic|Iyasun register=Vedic; optional:raju
170; word=carman relation=descendant following_affix=aR; ti_delete
171; word=brahman relation_not_jati=true following_affix=aR; surface:brAhma
172; word=karman relation=habitual_conduct following_affix=aR; surface:kArma
173; word=ukzan relation_not_descendant=true following_affix=aR; surface:Okza
175; word=ftvya|vAstavya|vAstava|mADvI|hiraRyaya register=Vedic attested=true; retain
''')
# Same local operation engine for actual SLP1 strings. Guarded lexical outputs
# are intermediate and do not claim other rules or final morphology.
def _morph(action,f):
    if not _valid_word(f):return None
    w=f['word']
    op,_,arg=action.partition(':')
    def forms(*ss,**extra):return dict(forms=list(dict.fromkeys(ss)),intermediate=True,**extra)
    if op=='surface':return dict(surface=arg,attested_only=True)
    if op=='replace':return forms(arg)
    if op=='optional':return forms(w,arg)
    if op=='variants':return forms(*arg.split('|'))
    if op=='append':return forms(w+arg)
    if op=='prepend':return forms(arg+w)
    if op=='append_optional':return forms(w,w+arg)
    if op=='retain':return forms(w,retained=True)
    if op=='retain_or_an':return forms(w,'a',retained=True)
    if op=='masculine':
        m=f.get('masculine_stem')
        if isinstance(m,str) and m!=w and _valid_word(dict(word=m)):return forms(m,masculine_treatment=True)
    if op=='block_masculine':return forms(w,blocked_masculine=True)
    if op.startswith(('short','long')):
        if op=='long_two_a' and (sum(c in VOWELS for c in w)!=2 or not w.endswith('a')):return None
        if op=='long_a' and not w.endswith('a'):return None
        if '_ik' in op and w[-1] not in 'iIuUfFxX':return None
        mp=SHORT if op.startswith('short') else LONG
        if w[-1] not in mp:return None
        v=w[:-1]+mp[w[-1]]
        return forms(w,v) if 'optional' in op else forms(v)
    if op=='ti_adri':
        i=max((i for i,c in enumerate(w) if c in VOWELS),default=-1)
        if i>=0:return forms(w[:i]+'adri')
    if op=='ti_delete':
        i=max((i for i,c in enumerate(w) if c in VOWELS),default=-1)
        if i>=0:return forms(w[:i])
    if op=='final_ya_delete':
        if w.endswith('ya') and len(w)>2 and w[-3] in CONSONANTS:return forms(w[:-2]+'a')
        if w.endswith('y') and len(w)>1 and w[-2] in CONSONANTS:return forms(w[:-1])
    if op=='elide_affix':return forms(w,elided_affix=f['following_affix'])
    if op=='causative_ay_optional':return forms(w+'i',w+'ay')
    if op.startswith('penultimate_') and len(w)>1:
        mp=LONG if 'long' in op else SHORT
        if op=='penultimate_delete' and w[-2] in VOWELS:return forms(w[:-2]+w[-1])
        if w[-2] in mp:
            v=w[:-2]+mp[w[-2]]+w[-1]
            return forms(w,v) if op.endswith('optional') else forms(v)
    return None

def morph(**f):
    rows={'compound':C3,'anga':C4}.get(f.get('domain'),[])
    def interaction(bs,f):
        ids={b['rule_id'] for b in bs};blocked=set()
        if ids&{'6.3.37','6.3.38','6.3.39','6.3.40','6.3.41'}:blocked|=ids&{'6.3.34'}
        if '6.4.61' in ids:blocked|=ids&{'6.4.60'}
        active=[b for b in bs if b['rule_id'] not in blocked]
        if f.get('samhitA') is True and any(b['rule_id'] in {'6.3.'+str(n) for n in range(115,140)} for b in active):
            active.append(dict(rule_id='6.3.114',license=dict(junction='samhita',no_pause=True)))
        if f.get('domain')=='anga' and f.get('base_kind')=='anga' and active:
            active.append(dict(rule_id='6.4.1',license=dict(anga=f['word'],following_affix=f.get('following_affix'))))
            if f.get('following_affix_class')=='ardhadhatuka' and ids&{'6.4.53','6.4.54','6.4.57','6.4.58','6.4.59','6.4.60','6.4.61','6.4.95','6.4.99'}:
                active.append(dict(rule_id='6.4.46',license=dict(anga=f['word'],suffix_class='ardhadhatuka')))
            if f.get('bha') is True and f.get('following_affix_initial_class') in ('vowel','y') and f.get('strong_case') is False and ids&{'6.4.141','6.4.142','6.4.150','6.4.151','6.4.152','6.4.153','6.4.162','6.4.170','6.4.171','6.4.172','6.4.173'}:
                active.append(dict(rule_id='6.4.129',license=dict(anga=f['word'],designation='bha')))
        return active,blocked
    return _run('chapter6_morphology',f,rows,_morph,interaction)
C1=table('1','''
34; word=hve register=Vedic lakara=Lat pada=Atmanepada person=Uttama number=Eka; surface:huve
98; word=pawat relation=indistinct_sound next_word=iti samhitA=true repeated_second=false; surface:pawiti
99; word=pawatpawat relation=indistinct_sound next_word=iti samhitA=true repeated_second=true; variants:pawatpawaditi|pawatpaweti
121; register=Yajurveda word=rudreByo next_word=avapaTAH next_accent=anudatta samhitA=true; retain_ec
7; word=tuj segment=tu reduplication=true; segment_long
13; word=kArIzaganDya feminine_affix=zyaN construction=tatpurusha next_word=putra|pati; replace:kArIzaganDi
14; word=kArIzaganDya feminine_affix=zyaN construction=bahuvrihi next_word=banDu; replace:kArIzaganDi
24; word=SyE following_affix=kta|ktavatu relation=liquid_solidification|touch; replace:SI
25; word=SyE following_affix=kta|ktavatu prefix=prati; replace:SI
26; word=SyE following_affix=kta|ktavatu prefix=aBi|ava; optional:SI
27; word=SrA following_affix=kta relation=cooked patient=milk|oblation; surface:Sfta
35; word=cAy register=Vedic attested=true; replace:kI
36; word=apaspfDeTAm|AnfcuH|AnfhuH|cicyuze|tityAja|SrAtAH|Sritam|ASIH|ASIrttAH register=Vedic attested=true; retain
37; word=vyaD following_semivowel_samprasarana=true construction=samprasarana; retain_first_semivowel
38; word=vay root=ve lakara=Lit construction=samprasarana; retain_y
52; word=Kid register=Vedic following_affix=kta; optional:KAd
53; word=gur prefix=apa following_affix=Ramul; optional:gAr
60; word=Siras register=Vedic; replace:SIrzan
61; word=Siras following_affix_type=taddhita following_initial=y; replace:SIrzan
62; word=Siras following_affix_type=taddhita following_initial_class=vowel; replace:SIrza
70; word=Si affix_type=neuter_plural register=Vedic attested=true; elide_word
74; word=A|mA particle=AN|mAN samhitA=true following_initial=C; append:t
76; samhitA=true word_final=true following_initial=C; append_t_long_optional
81; word=kzayya|jayya relation=possible register=classical; retain
82; word=krayya relation=for_sale; retain
83; word=Bayya|pravayyA register=Vedic; retain
92; word=a|A next_root_initial=f next_is_denominative=true school=Apisali samhitA=true; vrddhi_optional
95; word=a|A next_word=om|AN samhitA=true; merge_following
106; word=mArutI following_affix=jas register=Vedic samhitA=true; vedic_plural_optional
115; register=Vedic same_foot=true samhitA=true next_initial=a next_following_not_v_y=true; retain_ec
116; register=Vedic samhitA=true next_word=avyAt|avadyAt|avakramuH|avrata|ayam|avantu|avasyu; retain_ec
117; register=Yajurveda word=uro samhitA=true next_initial=a; retain_ec
118; register=Yajurveda word=Apo|juzARo|vfzRo|varzizWe|ambe|ambAle|ambike samhitA=true next_initial=a; retain_ec
119; register=Yajurveda next_word=aNga samhitA=true; retain_ec
120; register=Yajurveda next_initial=a next_accent=anudatta next_following=k|D samhitA=true; retain_ec
126; register=Vedic word=A particle=AN samhitA=true following_initial_class=vowel; nasal_retain
127; school=Sakalya samhitA=true following_initial_class=dissimilar_vowel; retain_ik_short
128; school=Sakalya samhitA=true following_initial=f; retain_ak_short
129; word=I pluta=true next_word=iti upasthita=true; ordinary_duration
130; word=I pluta=true school=Cakravarmana following_initial_class=vowel; ordinary_duration_optional
132; word=ezas|sas stem=etad|tad construction=nom_sg no_k=true negative_compound=false samhitA=true following_initial_class=consonant; final_s_elide
133; word=syas register=Vedic following_initial_class=consonant samhitA=true attested=true; final_s_elide
134; word=sas register=Vedic following_initial_class=vowel samhitA=true metre_needs_elision=true; final_s_elide
138; word=kf prefix=sam relation=coming_together; prepend_s
139; word=kf prefix=upa relation=improve|alter|supply_ellipsis; prepend_s
143; word=kutumburu relation=plant_species; surface:kustumburu
144; word=aparapara relation=continuous_action; surface:aparaspara
145; word=gopada relation=cattle_visited|cattle_unvisited|hoof_measure; surface:gozpada
146; word=Apada relation=basis; surface:Aspada
147; word=Acarya relation=unusual; surface:AScarya
148; word=avakara relation=excrement; surface:avaskara
149; word=apakara relation=chariot_part; surface:apaskara
150; word=vikira relation=bird; optional:vizkira
151; next_word=candra construction=compound register=mantra; short_vowel_s
152; word=pratikaSa root=kaS; surface:pratizkaSa
153; word=prakaRva relation=sage; surface:praskaRva
153; word=haricandra relation=sage; surface:hariScandra
154; word=makara relation=bamboo; surface:maskara
154; word=makarin relation=ascetic; surface:maskarin
155; word=kAtIra relation=town; surface:kAstIra
155; word=ajatunda relation=town; surface:ajastunda
''')
def sound_change(**f):
    def op(a,f):
        if not _valid_word(f):return None
        w=f['word']
        def forms(*s,**extra):return dict(forms=list(s),intermediate=True,**extra)
        if a=='segment_long':
            seg=f['segment'];return forms(seg[:-1]+LONG[seg[-1]]) if seg[-1] in LONG else None
        if a=='retain_first_semivowel':return dict(retain_sound='v',blocked_samprasarana=True)
        if a=='retain_y':return dict(retain_sound='y',blocked_samprasarana=True)
        if a=='elide_word':return forms('',elision=True)
        if a=='append_t_long_optional' and w[-1] in 'AIUFXeEoO':return forms(w,w+'t')
        if a=='vrddhi_optional':return dict(junction_options=['Ar','ordinary'],intermediate=True)
        if a.startswith('merge_following'):
            v='om' if f.get('next_word')=='om' else 'A'
            return forms(w,v) if a.endswith('optional') else forms(v)
        if a=='vedic_plural_optional':return forms(w+'s',w[:-1]+'yas')
        if a=='merge_sound':return forms('iti')
        if a=='merge_t_optional':return forms('aw iti','a iti')
        if a=='retain_ec' and w[-1] in 'eo':return forms(w,retain_junction=True)
        if a=='nasal_retain':return forms(w,nasalized_final=True)
        if a.startswith('retain_') and a.endswith('_short'):
            vs='iIuUfFxX' if a=='retain_ik_short' else 'aAiIuUfFxX'
            if w[-1] in vs:return forms(w[:-1]+SHORT.get(w[-1],w[-1]),retain_junction=True)
        if a.startswith('ordinary_duration'):return dict(morae_options=[2,3] if a.endswith('optional') else [2],treated_as_nonpluta=True)
        if a=='final_s_elide' and w.endswith('s'):return forms(w[:-1])
        if a=='prepend_s' and w.startswith('k'):return forms('s'+w)
        if a=='short_vowel_s' and w[-1] in 'aiufx':return forms(w+'s')
        return _morph(a,f)
    def extra(bs,f):
        ids={b['rule_id'] for b in bs};blocked=set()
        if ids&{'6.1.74'}:blocked|=ids&{'6.1.76'}
        if '6.1.25' in ids:blocked|=ids&{'6.1.26'}
        active=[b for b in bs if b['rule_id'] not in blocked]
        if any(b['rule_id'] in {'6.1.'+str(i) for i in (74,76,95,98,99,115,116,117,118,119,120,126,127,128,132,133,134)} for b in active):
            if f.get('samhitA') is True:
                active.append(dict(rule_id='6.1.72',license=dict(junction='samhita',no_pause=True)))
        if any(b['rule_id'] in ('6.1.138','6.1.139') for b in active):
            active.append(dict(rule_id='6.1.135',license=dict(intermediate=f['word'].replace('k','sk',1),augment='suw',position='before_k')))
            if f.get('intervening') in ('aw','abhyasa'):active.append(dict(rule_id='6.1.136',license=dict(intermediate=f['word'].replace('k','sk',1),intervening=f['intervening'])))
        return active,blocked
    return _run('chapter6_sound',f,C1,op,extra)

ACC=table('1','''
160; word=uYCa category=nominal; last
161; prior_udatta_deleted=true following_vowel_anudatta=true; selected
162; category=root; last
168; locative_plural_monosyllabic=true case=Instrumental|Dative|Ablative|Genitive|Locative affix_type=sup; suffix
169; compound=true obligatory_compound=false last_member_monosyllabic=true last_member_final_udatta=true case=Instrumental|Dative|Ablative|Genitive|Locative affix_type=sup; optional_suffix
170; root=aYc register=Vedic strong_case=false affix_type=sup; suffix
171; base=ap|pums|rE|div|idam|pad strong_case=false affix_type=sup; suffix
172; base=azwA strong_case=false affix_type=sup; suffix
173; base_affix=Satf num=false affix_initial_class=vowel strong_case=false; suffix
174; prior_udatta_yan=true consonant_before_yan=true affix_initial_class=vowel strong_case=false not_ung=true not_root=true; suffix
175; prior_udatta_yan=true consonant_before_yan=true affix_initial_class=vowel strong_case=false source_ung_or_root=true; block_suffix
176; base_final_udatta=true short_final_or_nut=true following_affix=matup; suffix
177; base_final_udatta=true short_final_or_nut=true following_affix=nAm; optional_suffix
178; register=Vedic base_affix=NI following_affix=nAm attested=true; optional_suffix
181; register=classical base=tri|catur|zaz affix_type=sup affix_initial_class=jhal; optional_penultimate
182; base=go|Svan|rAw|aYc|kruYc affix_type=sup; block_suffix
185; affix_marker=t; suffix_svarita
186; lakara_ending=true sarvadhatuka=true root_not_hnu_ing=true prior_tas_or_anudatta_or_ngit=true; suffix_low
187; following_affix=sic; optional_first
188; root=svap|hiMs sarvadhatuka=true affix_initial_class=vowel it_augment=false; optional_first
189; abhyasta=true sarvadhatuka=true affix_initial_class=vowel it_augment=false; first
190; abhyasta=true sarvadhatuka=true affix_anudatta=true; first
192; root=BI|hrI|Bf|hu|mad|jan|Dan|daridrA|jAgf abhyasta=true sarvadhatuka=true affix_marker=p; prior_suffix
194; following_affix=Ramul; optional_first
195; root_ends_vowel=true following_affix=yak role=karta; optional_first
196; following_affix=Tal it_augment=true; first_last_it
198; category=vocative; first
200; following_affix=tavE; both
201; word=kzaya relation=dwelling; first
202; word=jaya relation=instrument_of_conquest; first
203; word=vfza category=nominal; first
204; relation=comparison proper_name=true; first
205; base_affix=kta proper_name=true vowel_A=false two_vowels=true; first
206; word=Suzka|Dfzwa; first
207; word=ASita role=karta; first
208; word=rikta; optional_first
209; word=juzwa|arpita register=Vedic; optional_first
210; word=juzwa|arpita register=mantra; first
211; base=yuzmad|asmad following_affix=Nasi; first
213; following_affix=yat two_vowels=true base_not_nau=true; first
214; root=Iq|vand|vf|SaMs|duh following_affix=Ryat; first
215; word=veRu|inDAna; optional_first
216; word=tyAga|rAga|hAsa|kuha|SvaWa|kraTa; first
218; following_affix=caN; optional_penultimate
219; following_affix=matup proper_name=true gender=Stri base_final_A=true; prior_suffix
220; proper_name=true gender=Stri word_ending=avatI; last
221; proper_name=true gender=Stri word_ending=IvatI; last
222; following_root=aYc a_elided=true; last
''')
def accent(**f):
    def op(a,f):
        if not _valid_word(f):return None
        w=f['word'];v=[i for i,c in enumerate(w) if c in VOWELS]
        if not v:return None
        def location(k):
            i=f.get(k)
            return i if type(i) is int and i in v else None
        if a=='block_suffix':return dict(block='suffix_udatta')
        if a=='both':indices=[v[0],v[-1]]
        elif a=='first_last_it':
            it=location('it_index')
            if it is None:return None
            return dict(udatta_alternatives=[[v[0]],[v[-1]],[it]])
        elif a.endswith('suffix') or a.startswith('suffix_'):
            i=location('suffix_vowel_index')
            if i is None:return None
            if a=='prior_suffix':
                prior=[x for x in v if x<i]
                if not prior:return None
                i=prior[-1]
            indices=[i]
        elif a=='selected':
            i=location('target_index')
            if i is None:return None
            indices=[i]
        elif a.endswith('penultimate'):
            if len(v)<2:return None
            indices=[v[-2]]
        elif a.endswith('first'):indices=[v[0]]
        else:indices=[v[-1]]
        if a=='suffix_svarita':return dict(svarita_indices=indices)
        if a=='suffix_low':return dict(anudatta_indices=indices)
        if a.startswith('optional'):return dict(udatta_alternatives=[indices,'retain_input'])
        return dict(udatta_indices=indices)
    def interaction(bs,f):
        ids={b['rule_id'] for b in bs};blocked=set()
        if '6.1.175' in ids:blocked|=ids&{'6.1.174'}
        if '6.1.182' in ids:blocked|=ids&{'6.1.'+str(i) for i in range(168,182)}
        if '6.1.192' in ids:blocked|=ids&{'6.1.189','6.1.190'}
        return [b for b in bs if b['rule_id'] not in blocked],blocked
    return _run('chapter6_accent',f,ACC,op,interaction)

def reduplicate(**f):
    """First duplication before abhyasa changes; actual portion and exclusion."""
    if not _valid_word(f) or f.get('trigger') not in ('Lit','san','yaN','Slu') or f.get('already_reduplicated') is not False:return _report('reduplication_scope',f,[])
    w=f['word'];vi=[i for i,c in enumerate(w) if c in VOWELS]
    if not vi:return _report('reduplication_scope',f,[])
    start=0;end=len(w);ids=[]
    if vi[0]==0 and len(vi)>1:
        start=1;end=vi[2] if len(vi)>2 else len(w)
        ids.append('6.1.2')
        if vi[1]-start>=2 and w[start] in 'ndr':
            start+=1;ids.append('6.1.3')
    else:
        end=vi[1] if len(vi)>1 else len(w)
        ids.append('6.1.1')
    seg=w[start:end]
    if sum(c in VOWELS for c in seg)!=1:return _report('reduplication_scope',f,[])
    b=dict(duplicated_segment=seg,intermediate=w[:start]+seg+seg+w[end:])
    return _report('reduplication_scope',f,[dict(rule_id=i,license=b) for i in ids])
