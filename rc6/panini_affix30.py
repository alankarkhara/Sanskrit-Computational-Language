"""Explicit contextual affix choices, lexical attestations, and bounded scopes.
All annotations are caller-supplied; no claim of exhaustive interpretations.
"""
from rc6.panini_taddhita29 import compile_rows
from rc6.panini_clause28 import _licenses
from rc6.panini_recitation29 import _report
from rc6.panini_primitives import VOWELS,CONSONANTS,TIN
from rc6.review import fingerprint

def table(ch,pada,s):
    return [(ch+rid[1:],c,a) for rid,c,a in compile_rows(pada,s)]
K1=table('3','1','''
10; base_kind=sup relation=treat_like comparison_role=karman; affixes=kyac options=apply|omit
23; root_class=motion relation=crooked_motion; affixes=yaN
42; register=Vedic root=sad causative=true lakara=Lun prefix=aByud; affixes=Am surface=aByutsAdayAm auxiliary=akaH
51; register=Vedic root=Una|Dvan|il|ard causative=true lakara=Lun; exclude=caN
62; root_ends_vowel=true relation=karmakartari affix=cli ending=ta; options=ciR|ordinary
63; root=duh relation=karmakartari affix=cli ending=ta; options=ciR|ordinary
64; root=ruD relation=karmakartari affix=cli ending=ta; exclude=ciR
65; root=tap relation=repentance|karmakartari affix=cli ending=ta; exclude=ciR
85; register=Vedic root=Bid relation=attested_class_marker_variation; affixes=Sap surface=Bedati
86; register=Vedic root=sTA|gA|gam|vac|vid|Sak|ruh lakara=ASIrliN relation=blessing; affixes=aN
87; relation=karmakartari agent_action_same_as_object=true; role_treatment=karman
88; root=tap relation=karmakartari object=tapas agent_action_same_as_object=true; role_treatment=karman
89; root=duh|snu|nam relation=karmakartari agent_action_same_as_object=true; exclude_inherited=yak|ciR
90; root=kuz|raj relation=karmakartari school=eastern; affixes=Syan pada=Parasmaipada
101; relation=blame root=vad; affixes=yat surface=avadya
105; root=jF prefix=naY relation=enduring_association; affixes=yat surface=ajarya
114; word=rAjasUya|sUrya|mfzodya|rucya|kupya|kfzwapacya|avyaTya attested=true; affixes=kyap surface=attested_input
115; word=Bidya|udDya relation=river_name; affixes=kyap surface=attested_input
116; word=puzya|sidDya relation=nakshatra; affixes=kyap surface=attested_input
117; word=vipUya relation=munja_grass; affixes=kyap surface=attested_input
117; word=vinIya relation=paste; affixes=kyap surface=attested_input
117; word=jitya relation=plough; affixes=kyap surface=attested_input
118; register=Vedic root=grah prefix=prati|api; affixes=kyap
119; root=grah relation=word|dependent|outsider|partisan; affixes=kyap
121; root=yuj relation=draught_animal; affixes=kyap surface=yugya
122; relation=new_moon_night word=amAvAsyA; variants=amAvasyA|amAvAsyA
123; register=Vedic word=nizwarkya|devahUya|praRIya|unnIya|ucCizya|marya|starya|ADvarya attested=true; surface=attested_input
127; root=nI prefix=A relation=nonpermanent_southern_fire; affixes=Ryat surface=AnAyya
128; root=nI prefix=pra relation=not_esteemed; affixes=Ryat surface=praRAyya
129; word=pAyya relation=measure; affixes=Ryat surface=attested_input
129; word=sAnnAyya relation=oblation; affixes=Ryat surface=attested_input
129; word=nikAyya relation=dwelling; affixes=Ryat surface=attested_input
129; word=DAyyA relation=kindling_verse; affixes=Ryat surface=attested_input
130; root=pA upapada=kuRqa relation=kratu; affixes=yat surface=kuRqapAyya
130; root=ci prefix=sam relation=kratu; affixes=Ryat surface=saMcAyya
131; word=paricAyya|upacAyya|samUhya relation=sacrificial_fire; affixes=Ryat surface=attested_input
132; root=ci relation=fire_to_be_piled; affixes=yat surface=citya
132; root=ci relation=fire_piling_act; affixes=yat surface=agnicityA
147; root=gE relation=professional_artist role=karta; affixes=Ryuw
''')
K2=table('3','2','''
81; root=pA upapada=kzIra relation=repeated_action; affixes=Rini
88; root=han upapada=mAtf|pitf register=Vedic time=past; affixes=kvip
10; root=hf relation=age upapada_present=true; affixes=ac
63; register=Vedic root=sah upapada_present=true; affixes=Rvi
71; register=mantra word=SvetavAh|ukTaSas|puroqAS attested=true; affixes=Rvin surface=attested_input
72; register=mantra root=yaj prefix=ava; affixes=Rvin
73; register=Vedic root=yaj prefix=upa; affixes=vic
79; upapada_role=karta relation=comparison_agent; affixes=Rini
89; root=kf upapada=su|karman|pApa|mantra|puRya time=past; affixes=kvip
92; root=ci upapada_role=karman relation=fire_name time=past; affixes=kvip
105; register=Vedic time=past construction=finite; lakara=Lit
109; word=upeyivAn|anASvAn|anUcAna attested=true; surface=attested_input
130; root=iN|DArya relation=without_difficulty; affixes=Satf
134; relation=habitual_action|characteristic|competence root=ju prefix=pra; affixes=ini semantic_scope=habitual
149; root_initial_class=consonant root_marker=anudatta intransitive=true; affixes=yuc
150; root=caNkram|dandram|sfgfD|jval|Suc|laz|pat|pad relation=habit; affixes=yuc
151; root_class=anger|decoration relation=habit; affixes=yuc
152; root_ends_y=true relation=habit; exclude=yuc
153; root=sUd|dIp|dIkz relation=habit; exclude=yuc
156; root=ju prefix=pra relation=habit; affixes=ini
157; root=ji|df|kzi|viSrI|iR|vam|avyaT|aByam|pariBU|prasU relation=habit; affixes=ini
159; root=dA|Dew|si|Sad|sad relation=habit; affixes=ru
169; root=vid|iz relation=habit word=vindu|icCu; affixes=u
170; register=Vedic denominative_affix=kyac relation=habit; affixes=u
171; register=Vedic root=Adf|gam|han|jan; affixes=ki|kin treatment=Lit
179; root=BU relation=proper_name|different_sense; affixes=kvip
188; root_class=thought|understanding|honour time=present; affixes=kta
''')
K3=table('3','3','''
2; affix_class=unadi time=past; time_licensed=past
3; word=gamin time=future; time_licensed=future
''')
N1=table('4','1','''
30; construction=feminine stem=kevala|mAmaka|BAgaDeya|pApa|apara|samAna|Aryakfta|sumaNgala|Bezaja register=Vedic subordinate=false; affixes=NIp
31; construction=feminine stem=rAtri register=Vedic following_affix_not_jas=true subordinate=false; affixes=NIp
32; construction=feminine stem=antarvat|pativat; affixes=NIp augment=nuk
33; construction=feminine stem=pati relation=sacrifice_association; affixes=NIp augment=nuk
34; construction=feminine ending=pati compound=true; affixes=NIp augment=nuk options=apply|omit
35; construction=feminine stem=sapatni; affixes=NIp augment=nuk
72; construction=feminine stem=Uru proper_name=true; affixes=UN
74; construction=feminine prior_affix=zyaN|yaY subordinate=false; affixes=cAp
114; construction=descent relation=apatya base_class=rsi|andhaka|vrsni|kuru; affixes=aR
150; construction=descent stem=PARwAhfti relation=apatya; affixes=Ra
150; construction=descent stem=mimat relation=apatya; affixes=PiY
151; construction=descent stem=kuru|garga relation=apatya; affixes=Rya
152; construction=descent stem=lakzaRa relation=apatya; affixes=Rya
152; construction=descent ending=senA relation=apatya; affixes=Rya
152; construction=descent base_class=artisan relation=apatya; affixes=Rya
153; construction=descent region=northern stem=lakzaRa relation=apatya; affixes=iY
154; construction=descent stem=tika relation=apatya; affixes=PiY
155; construction=descent stem=kOsalya|kArmArya relation=apatya; affixes=PiY
156; construction=descent base_affix=aR base_two_vowels=true relation=apatya; affixes=PiY
''')
N2=table('4','2','''
34; construction=taddhita relation=deity stem=mAsa base_class=time; affixes=WaY
13; construction=taddhita relation=first_marriage word=kumAra; surface=kOmAra
14; construction=taddhita relation=leftover_in_vessel stem=SarAva base_case=7; affixes=aR
15; construction=taddhita relation=sleeps_on_by_vow stem=sTaRqila base_case=7; affixes=aR
46; construction=taddhita relation=collection base_class=vedic_school stem=kaWa; affixes=vuY
51; construction=taddhita relation=collection stem=Kala; affixes=ini
51; construction=taddhita relation=collection stem=go; affixes=tra
51; construction=taddhita relation=collection stem=raTa; affixes=kawyac
55; construction=taddhita relation=initial_metre target_class=pragatha base_class=metre default_scope_verified=true; affixes=aR
56; construction=taddhita relation=battle_purpose|battle_fighter target_class=battle default_scope_verified=true; affixes=aR
57; construction=taddhita relation=game_weapon target_class=game base_case=1; affixes=Ra
58; construction=taddhita relation=game_action base_affix=GaY target_class=game; affixes=Ya
140; construction=taddhita relation=sesa stem=rAjan; affixes=Ca substitution=k
141; construction=taddhita relation=sesa base_class=place base_vrddha=true ending=aka|ika; affixes=Ca
141; construction=taddhita relation=sesa base_class=place base_vrddha=true penultimate=K; affixes=Ca
142; construction=taddhita relation=sesa compound=true base_vrddha=true ending=kanTA|palada|nagara|grAma|hrada; affixes=Ca
''')
N3=table('4','3','''
80; construction=taddhita relation=originating_from stem=Opagava base_class=gotra; affixes=vuY
35; construction=taddhita relation=born_there ending=sTAna; operation=luk
35; construction=taddhita relation=born_there stem=goSAla|KaraSAla; operation=luk
36; construction=taddhita relation=born_there stem=vatsaSAla|aBijit|aSvayuj|SataBizaj; options=luk|retain
37; construction=taddhita relation=born_there base_class=nakshatra stem=rohiRI|mfgaSiras; options=luk|retain
73; construction=taddhita relation=originating_from stem=fgayana; affixes=aR
75; construction=taddhita relation=originating_from base_class=revenue_place; affixes=Wak
77; construction=taddhita relation=originating_from base_class=educational_relation|kinship; affixes=vuY
156; construction=taddhita relation=made_of stem=nizka base_class=measure; affixes=Wak
163; construction=taddhita relation=fruit_of stem=AmalakI base_affix_sense=product_or_part; operation=luk
''')
N4=table('4','4','''
1; construction=taddhita relation=plays_with stem=akza base_case=3; affixes=Wak
75; construction=taddhita relation=carries stem=raTa base_case=2; affixes=yat
''')
ROWS=K1+K2+K3+N1+N2+N3+N4
def derive(**f):
    r=_licenses('contextual_affixes30',f,ROWS)
    bs=[]
    for x in r['value'] or []:
        v=x['license'].copy()
        if v.get('surface')=='attested_input':v['surface']=f['word']
        if isinstance(v.get('variants'),str):v['variants']=v['variants'].split('|')
        bs.append(dict(rule_id=x['rule_id'],license=v))
    ids={b['rule_id'] for b in bs};blocked=set()
    if ids&{'3.1.64','3.1.65'}:blocked|=ids&{'3.1.62','3.1.63'}
    if ids&{'3.2.152','3.2.153'}:blocked|=ids&{'3.2.149','3.2.150','3.2.151'}
    if '4.1.35' in ids:blocked|=ids&{'4.1.34'}
    if '4.1.153' in ids:blocked|=ids&{'4.1.152'}
    bs=[b for b in bs if b['rule_id'] not in blocked]
    # Execute scope obligations on licenses with actual base+suffix sequence.
    for b in list(bs):
        rid=b['rule_id'];v=b['license'];affixes=v.get('affixes',[])
        base=f.get('root') or f.get('stem')
        if (not isinstance(base,str) or not base or not affixes):continue
        if rid in {'3.1.105','3.1.118','3.1.119','3.1.121','3.1.127','3.1.128','3.1.130','3.1.132','3.1.147','3.2.63','3.2.72','3.2.73','3.2.89','3.2.179','3.2.188'} and f.get('base_kind')=='dhatu':
            bs.extend([dict(rule_id=i,license=dict(base=base,affixes=affixes,designation='pratyaya' if i=='3.1.1' else 'krt',sequence_options=[[base,a] for a in affixes])) for i in ('3.1.1','3.1.2','3.1.91','3.1.93')])
            if rid.startswith('3.1.') and rid!='3.1.147':bs.append(dict(rule_id='3.1.95',license=dict(affixes=affixes,designation='krtya')))
        if rid=='3.2.79' and f.get('upapada') and f.get('base_kind')=='dhatu':
            bs.append(dict(rule_id='3.1.92',license=dict(upapada=f['upapada'],designation='upapada',affixes=affixes)))
        if rid in ('3.2.89','3.2.88','3.2.92','3.2.105') and f.get('time')=='past':
            bs.append(dict(rule_id='3.2.84',license=dict(time='past',affixes=affixes)))
        if rid.startswith('4.') and f.get('base_kind') in ('pratipadika','nyap') and f.get('construction') in ('taddhita','descent','feminine'):
            bs.append(dict(rule_id='4.1.1',license=dict(sequence_options=[[base,a] for a in affixes],base_kind=f['base_kind'])))
            if f['construction']=='feminine' and f.get('gender')=='Stri':
                bs.append(dict(rule_id='4.1.3',license=dict(affixes=affixes,gender='Stri')))
                if f.get('subordinate') is False:bs.append(dict(rule_id='4.1.14',license=dict(affixes=affixes,subordinate=False)))
            elif f['construction']!='feminine':
                bs.append(dict(rule_id='4.1.76',license=dict(affixes=affixes,designation='taddhita')))
                if f.get('connected') is True and f.get('first_semantic_term') is True:
                    bs.append(dict(rule_id='4.1.82',license=dict(sequence_options=[[base,a] for a in affixes],alternative='paraphrase')))
                if affixes==['aR'] and f.get('default_scope_verified') is True:
                    bs.append(dict(rule_id='4.1.83',license=dict(affixes=['aR'],default=True)))
    return _report('contextual_affixes30',f,bs,r['pending'],blocked)
