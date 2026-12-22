"""CERT29 nominal derivation: guarded, nonexhaustive rule licenses.

SLP1, explicit lexical and semantic annotations. The domain is a linguistic
construction, never a supplied rule identifier. A license is not a surface
form or a claim that every applicable exception has been enumerated.
"""
from rc6.panini_clause28 import _licenses
from rc6.review import fingerprint

def compile_rows(pada, text):
    rows=[]
    for line in text.strip().splitlines():
        line=line.strip()
        if not line or line.startswith('#'):continue
        n,conditions,effect=line.split(';')
        f={}
        for field in conditions.split():
            k,v=field.split('=')
            def atom(x):return {'true':True,'false':False}.get(x,x)
            f[k]=tuple(map(atom,v.split('|'))) if '|' in v else atom(v)
        result={}
        for field in effect.split():
            k,v=field.split('=')
            result[k]=v.split('|') if k in ('affixes','exclude','options','designations') else v
        rows.append(('4.'+pada+'.'+n,f,result))
    return rows

# 4.1: female-stem and lineage morphology, including narrow exceptions.
FEM=compile_rows('1', '''
12; construction=feminine compound=bahuvrihi ending=an penultimate_a_elided=false; exclude=NIp
16; construction=feminine affix=yaY subordinate=false; affixes=NIp
17; construction=feminine affix=yaY subordinate=false school=eastern; affixes=zPa augment_before=NIp
18; construction=feminine stem=lohita subordinate=false affix=yaY; affixes=zPa
19; construction=feminine stem=kOravya|mARqUka subordinate=false; affixes=zPa
22; construction=feminine compound=dvigu taddhita_elided=true ending=bista|Acita|kambalya; exclude=NIp
23; construction=feminine compound=dvigu taddhita_elided=true ending=kARqa sense=field_measure; exclude=NIp
24; construction=feminine compound=dvigu taddhita_elided=true ending=puruza sense=measure; affixes=NIp options=apply|omit
25; construction=feminine compound=bahuvrihi ending=UDas first_class=other; affixes=NIz
26; construction=feminine compound=bahuvrihi first_class=numeral|indeclinable ending=UDas; affixes=NIp
27; construction=feminine compound=bahuvrihi ending=dAman|hAyana; affixes=NIp
28; construction=feminine compound=bahuvrihi ending=an penultimate_a_elided=true; affixes=NIp options=apply|omit
29; construction=feminine compound=bahuvrihi ending=an penultimate_a_elided=true register=Vedic; affixes=NIp options=apply
36; construction=feminine stem=pUtakratu relation=male_association subordinate=false; affixes=NIp substitution=E
37; construction=feminine stem=vfzAkapi|agni|kusita|kusida relation=male_association subordinate=false; affixes=NIp substitution=E accent=udatta
38; construction=feminine stem=manu relation=male_association subordinate=false; affixes=NIp options=O|E accent=udatta
39; construction=feminine semantic_class=colour final_accent=anudatta penultimate=t subordinate=false; affixes=NIp substitution=n options=apply|omit
40; construction=feminine semantic_class=colour exception_39=false subordinate=false; affixes=NIz
42; construction=feminine stem=nIla sense=not_cloth subordinate=false; affixes=NIz
43; construction=feminine stem=SoRa school=eastern subordinate=false; affixes=NIz
44; construction=feminine semantic_class=quality ending=u register=classical subordinate=false; affixes=NIz options=apply|omit
46; construction=feminine semantic_class=quality ending=u register=Vedic subordinate=false; affixes=NIz
47; construction=feminine stem=BU register=Vedic subordinate=false; affixes=NIz
48; construction=feminine name_by_male_relation=true subordinate=false; affixes=NIz
50; construction=feminine ending=krIta first_role=karana subordinate=false; affixes=NIz
51; construction=feminine affix=kta first_role=karana sense=smallness subordinate=false; affixes=NIz
52; construction=feminine compound=bahuvrihi affix=kta final_accent=udatta subordinate=false; affixes=NIz
53; construction=feminine compound=bahuvrihi affix=kta final_accent=udatta first_body_part=false subordinate=false; affixes=NIz options=apply|omit
54; construction=feminine final_own_body_part=true final_subordinate=true penultimate_cluster=false; affixes=NIz options=apply|omit
55; construction=feminine compound=bahuvrihi ending=nAsikA|udara|ozWa|jaNGA|danta|karRa|SfNga own_body_part=true; affixes=NIz options=apply|omit
56; construction=feminine compound=bahuvrihi ending=kroqa final_own_body_part=true; exclude=NIz
57; construction=feminine compound=bahuvrihi first=saha|naY|vidyamAna final_own_body_part=true; exclude=NIz
58; construction=feminine compound=bahuvrihi ending=naKa|muKa sense=proper_name; exclude=NIz
59; construction=feminine stem=dIrGajihva register=Vedic; surface=dIrGajihvI
60; construction=feminine compound=bahuvrihi first_class=direction final_own_body_part=true; affixes=NIp
61; construction=feminine ending=vAh subordinate=false; affixes=NIz
63; construction=feminine semantic_class=jati female_only=false penultimate_not_y=true subordinate=false; affixes=NIz
64; construction=feminine semantic_class=jati ending=pAka|karRa|parRa|puzpa|Pala|mUla|vAla subordinate=false; affixes=NIz
65; construction=feminine semantic_class=human_jati ending=i subordinate=false; affixes=NIz
66; construction=feminine semantic_class=human_jati ending=u subordinate=false; affixes=UN
67; construction=feminine ending=bAhu sense=proper_name subordinate=false; affixes=UN
69; construction=feminine compound=bahuvrihi ending=Uru sense=comparison; affixes=UN
70; construction=feminine compound=bahuvrihi ending=Uru first=saMhita|SaPa|lakzaRa|vAma; affixes=UN
77; construction=feminine relation=yuvan; affixes=ti
78; construction=feminine relation=gotra affix=aR|iY sage_name=false heavy_penultimate=true; affixes=zyaN
79; construction=feminine relation=gotra clan_member=true; affixes=zyaN
80; construction=feminine relation=gotra stem=krOqi; affixes=zyaN
81; construction=feminine relation=gotra stem=dEvayajYi|SOcivfkzi|sAtyamugri|kARWevidDi; affixes=zyaN options=apply|omit
''')
LINEAGE=compile_rows('1','''
88; construction=taddhita compound=dvigu relation=non_descendant; operation=luk
89; construction=taddhita first_affix_type=gotra plural_luk_licensed=true following_vowel_initial=true; operation=retain
90; construction=taddhita first_affix_type=yuvan following_vowel_initial=true; operation=luk
91; construction=taddhita first_affix_type=yuvan first_affix=Pak|PiY following_vowel_initial=true; options=luk|retain
93; construction=descent relation=gotra; suffix_count=one
94; construction=descent relation=yuvan gender=Pum base_type=gotra; operation=attach_to_gotra
100; construction=descent relation=yuvan stem=harita base_affix=aY; affixes=Pak
101; construction=descent relation=yuvan base_affix=yaY|iY; affixes=Pak
108; construction=descent stem=vataRqa relation=gotra; affixes=yaY
109; construction=descent stem=vataRqa relation=gotra gender=Stri affix=yaY; operation=luk
131; construction=descent feminine_base=true base_class=ksudra; affixes=Qrak options=apply|omit
147; construction=descent base_type=gotra gender=Stri sense=contempt; affixes=Ra|Wak
148; construction=descent base_vrddha=true region=sauvira sense=contempt attested_lexical_class=true; affixes=Wak options=bounded
149; construction=descent base_affix=PiY sense=contempt; affixes=Ca|Wak
160; construction=descent region=eastern base_vrddha=false relation=apatya stem=glucuka; affixes=Pin options=bounded
162; construction=descent generation_class=grandson_or_later; designations=gotra
163; construction=descent generation_class=later_descendant elder_lineal_alive=true; designations=yuvan
164; construction=descent generation_class=later_descendant elder_brother_alive=true; designations=yuvan
165; construction=descent generation_class=later_descendant older_sapinda_alive=true; designations=yuvan|gotra
166; construction=descent relation=gotra sense=respect; designations=yuvan|gotra
167; construction=descent relation=yuvan sense=contempt; designations=yuvan|gotra
# 174 deferred until the preceding affix-derivation provenance is validated.
176; construction=descent gender=Stri stem=avanti|kunti|kuru affix_class=tadraja; operation=luk
177; construction=descent gender=Stri affix_class=tadraja affix=a; operation=luk
178; construction=descent gender=Stri affix_class=tadraja region=eastern; operation=retain
''')
# Semantic relation names are intentionally domain-specific, not English
# surface fragments. A default base aR is not asserted unless the condition
# supplies a verified default scope without lexical exceptions.
T42=compile_rows('2','''
3; construction=taddhita relation=nakshatra_time base_class=nakshatra base_case=3 default_scope_verified=true; affixes=aR options=default_if_no_exception
4; construction=taddhita relation=nakshatra_time time_specific=false; operation=lup
5; construction=taddhita relation=nakshatra_time stem=SravaRa|aSvatTa proper_name=true; operation=lup
6; construction=taddhita relation=nakshatra_time compound=dvandva; affixes=Ca
7; construction=taddhita relation=seen_saman base_case=3 default_scope_verified=true; affixes=aR options=default_if_no_exception
8; construction=taddhita relation=seen_saman stem=kali; affixes=Qak
9; construction=taddhita relation=seen_saman stem=vAmadeva; affixes=qyat|qya
10; construction=taddhita relation=chariot_cover base_case=3 default_scope_verified=true; affixes=aR options=default_if_no_exception
11; construction=taddhita relation=chariot_cover stem=pARqukambala; affixes=ini
12; construction=taddhita relation=chariot_cover stem=dvEpa|vEyAGra; affixes=aY
21; construction=taddhita relation=full_moon_period base_case=1 proper_name=true default_scope_verified=true; affixes=aR options=default_if_no_exception
22; construction=taddhita relation=full_moon_period stem=AgrahAyaRI|aSvatTa proper_name=true; affixes=Wak
23; construction=taddhita relation=full_moon_period stem=PAlgunI|SravaRA|kArttikI|cEtrI proper_name=true; affixes=Wak options=apply|omit
34; construction=taddhita relation=deity base_class=time; inherit=being_at_time
36; construction=taddhita relation=fathers_brother stem=pitf; surface=pitfvya
46; construction=taddhita relation=collection base_class=vedic_school; inherit=school_practice
60; construction=taddhita relation=studies_or_knows base_class=kratu; affixes=Wak
62; construction=taddhita relation=studies_or_knows stem=anubrAhmaRa; affixes=ini
63; construction=taddhita relation=studies_or_knows stem=vasanta; affixes=Wak
64; construction=taddhita relation=studies_or_knows base_affix_sense=taught_by; operation=luk
65; construction=taddhita relation=studies_or_knows base_class=sutra_text penultimate=k; operation=luk
66; construction=taddhita relation=taught_by base_class=brahmana_text; denotation=students_or_knowers
68; construction=taddhita relation=place_founded_by name_place=true default_scope_verified=true; affixes=aR options=default_if_no_exception
69; construction=taddhita relation=place_dwelling_of name_place=true default_scope_verified=true; affixes=aR options=default_if_no_exception
70; construction=taddhita relation=place_near name_place=true default_scope_verified=true; affixes=aR options=default_if_no_exception
72; construction=taddhita relation=place_founded_by|place_dwelling_of|place_near|place_exists_at base_affix=matup stem_many_vowels=true; affixes=aY
73; construction=taddhita relation=place_founded_by|place_dwelling_of|place_near|place_exists_at base_many_vowels=true place_kind=well; affixes=aY
74; construction=taddhita relation=place_founded_by|place_dwelling_of|place_near|place_exists_at place_kind=well region=north_of_vipash; affixes=aY
76; construction=taddhita relation=place_founded_by|place_dwelling_of|place_near|place_exists_at gender=Stri region=sauvira|salva|eastern; affixes=aY
80; construction=taddhita relation=place_founded_by|place_dwelling_of|place_near|place_exists_at stem=arIhaRa; affixes=vuY
80; construction=taddhita relation=place_founded_by|place_dwelling_of|place_near|place_exists_at stem=kfSASva; affixes=CaR
81; construction=taddhita relation=place_founded_by|place_dwelling_of|place_near|place_exists_at place_kind=janapada; operation=lup
82; construction=taddhita relation=place_founded_by|place_dwelling_of|place_near|place_exists_at stem=varaRA; operation=lup
83; construction=taddhita relation=place_founded_by|place_dwelling_of|place_near|place_exists_at stem=SarkarA; options=lup|retain
85; construction=taddhita relation=place_founded_by|place_dwelling_of|place_near|place_exists_at place_kind=river; affixes=matup
88; construction=taddhita relation=place_founded_by|place_dwelling_of|place_near|place_exists_at stem=naqa|SAda; affixes=qvalac
89; construction=taddhita relation=place_founded_by|place_dwelling_of|place_near|place_exists_at stem=SiKA; affixes=valac
90; construction=taddhita relation=place_founded_by|place_dwelling_of|place_near|place_exists_at stem=utkara; affixes=Ca
91; construction=taddhita relation=place_founded_by|place_dwelling_of|place_near|place_exists_at stem=naqa; affixes=Ca augment=kuk
92; construction=taddhita relation=sesa previous_sense_excluded=true default_scope_verified=true; affixes=aR options=default_if_no_exception
107; construction=taddhita relation=sesa first_class=direction proper_name=false; affixes=Ya
108; construction=taddhita relation=sesa stem=madra first_class=direction; affixes=aY
109; construction=taddhita relation=sesa base_class=village region=northern base_many_vowels=true final_accent=udatta; affixes=aY
110; construction=taddhita relation=sesa ending=prasTa; affixes=aR
111; construction=taddhita relation=sesa base_type=gotra stem=kaRva; affixes=aR
112; construction=taddhita relation=sesa base_type=gotra base_affix=iY; affixes=aR
113; construction=taddhita relation=sesa base_type=gotra base_affix=iY base_two_vowels=true region=eastern|bharata; exclude=aR
118; construction=taddhita relation=sesa base_class=place base_vrddha=true region=usinara; affixes=WaY|YiWa options=apply|omit
119; construction=taddhita relation=sesa ending=u base_class=place; affixes=WaY
120; construction=taddhita relation=sesa ending=u base_class=place base_vrddha=true region=eastern; affixes=WaY
121; construction=taddhita relation=sesa base_class=desert base_vrddha=true; affixes=vuY
122; construction=taddhita relation=sesa base_class=place base_vrddha=true ending=prasTa|pura|vaha; affixes=vuY
123; construction=taddhita relation=sesa base_class=place base_vrddha=true region=eastern penultimate=r; affixes=vuY
125; construction=taddhita relation=sesa base_class=country plural_only=true base_vrddha=false; affixes=vuY
126; construction=taddhita relation=sesa base_class=place ending=kacCa|agni|vaktra|varta; affixes=vuY
127; construction=taddhita relation=sesa stem=DUma; affixes=vuY
128; construction=taddhita relation=sesa stem=nagara sense=contempt|skill; affixes=vuY
129; construction=taddhita relation=sesa stem=araRya target_class=human; affixes=vuY
130; construction=taddhita relation=sesa stem=kuru|yuganDara; affixes=vuY options=apply|omit
134; construction=taddhita relation=sesa stem=kacCa target_class=human|related_to_human; affixes=vuY
135; construction=taddhita relation=sesa stem=sAlva target_class=human foot_soldier=false; affixes=vuY
136; construction=taddhita relation=sesa stem=sAlva target_class=cow|rice_gruel; affixes=vuY
137; construction=taddhita relation=sesa ending=garta; affixes=Ca
139; construction=taddhita relation=sesa first=kawa school=eastern base_class=place; affixes=Ca
144; construction=taddhita relation=sesa stem=parvata target_class=nonhuman; affixes=Ca options=apply|omit
145; construction=taddhita relation=sesa stem=kfkaRa|parRa region=bharadvaja base_class=place; affixes=Ca
''')
T43=compile_rows('3','''
3; construction=taddhita stem=yuzmad relation=sesa number=Eka suffix_candidate=KaY|aR; substitution=tavaka
3; construction=taddhita stem=asmad relation=sesa number=Eka suffix_candidate=KaY|aR; substitution=mamaka
6; construction=taddhita relation=sesa ending=arDa first_class=direction; affixes=yat|WaY
7; construction=taddhita relation=sesa ending=arDa first_class=direction target_class=part_of_village|part_of_country; affixes=aY|WaY
9; construction=taddhita relation=sesa stem=maDya current_time=false; affixes=ma
10; construction=taddhita relation=sesa stem=dvIpa location=along_sea; affixes=yaY
11; construction=taddhita relation=sesa base_class=time; affixes=WaY
12; construction=taddhita relation=sesa stem=Sarad sense=sraddha; affixes=WaY
13; construction=taddhita relation=sesa stem=Sarad sense=disease|heat; affixes=WaY options=apply|omit
15; construction=taddhita relation=sesa stem=Svas; affixes=WaY options=apply|omit augment=tuw
19; construction=taddhita relation=sesa stem=varzA register=Vedic; affixes=WaY
20; construction=taddhita relation=sesa stem=vasanta register=Vedic; affixes=WaY
21; construction=taddhita relation=sesa stem=hemanta register=Vedic; affixes=WaY
29; construction=taddhita relation=being_there stem=paTin; affixes=vun substitution=panTa
43; construction=taddhita relation=good_at_time|flowering_at_time|ripening_at_time base_class=time default_scope_verified=true; affixes=aR options=default_if_no_exception
44; construction=taddhita relation=sown_at_time base_class=time default_scope_verified=true; affixes=aR options=default_if_no_exception
47; construction=taddhita relation=debt_due_at_time base_class=time default_scope_verified=true; affixes=aR options=default_if_no_exception
48; construction=taddhita relation=debt_due_at_time stem=kalApin|aSvatTa|yavabusa; affixes=vun
49; construction=taddhita relation=debt_due_at_time stem=grIzma|avarasamA; affixes=vuY
50; construction=taddhita relation=debt_due_at_time stem=saMvatsara|AgrahAyaRI; affixes=WaY|vuY
51; construction=taddhita relation=cries_at_time base_class=time target_class=wild_animal default_scope_verified=true; affixes=aR options=default_if_no_exception
52; construction=taddhita relation=endured_time base_class=time default_scope_verified=true; affixes=aR options=default_if_no_exception
55; construction=taddhita relation=being_there base_class=body_part; affixes=yat
59; construction=taddhita relation=being_there compound=avyayibhava; affixes=Yya
60; construction=taddhita relation=being_there compound=avyayibhava first=antar; affixes=WaY
64; construction=taddhita relation=being_there ending=varga target_class=non_sound; affixes=yat|Ka options=apply|omit
66; construction=taddhita relation=explanation_of base_class=explainable_name default_scope_verified=true; affixes=aR options=default_if_no_exception
67; construction=taddhita relation=explanation_of|being_there base_class=explainable_name base_many_vowels=true final_accent=udatta; affixes=WaY
68; construction=taddhita relation=explanation_of|being_there base_class=kratu|yajna; affixes=WaY
69; construction=taddhita relation=explanation_of|being_there base_class=rsi target_class=chapter; affixes=WaY
70; construction=taddhita relation=explanation_of|being_there stem=pOroqASa|puroqASa; affixes=zWan
71; construction=taddhita relation=explanation_of|being_there stem=Candas; affixes=yat|aR
72; construction=taddhita relation=explanation_of|being_there stem=brAhmaRa|fc|praTama|aDvara|puraScaraRa|nAman|AKyAta; affixes=Wak
81; construction=taddhita relation=originating_from base_class=cause|human; affixes=rUpya options=apply|omit
82; construction=taddhita relation=originating_from base_class=cause|human; affixes=mayaw
83; construction=taddhita relation=first_appears_from default_scope_verified=true; affixes=aR options=default_if_no_exception
84; construction=taddhita relation=first_appears_from stem=vidUra; affixes=Yya
85; construction=taddhita relation=goes_to target_class=road|messenger default_scope_verified=true; affixes=aR options=default_if_no_exception
86; construction=taddhita relation=opens_towards target_class=gate default_scope_verified=true; affixes=aR options=default_if_no_exception
87; construction=taddhita relation=book_about target_class=book default_scope_verified=true; affixes=aR options=default_if_no_exception
88; construction=taddhita relation=book_about stem=SiSukranda|yamasaBa|indrajanana; affixes=Ca
90; construction=taddhita relation=ancestral_home default_scope_verified=true; affixes=aR options=default_if_no_exception
91; construction=taddhita relation=ancestral_home people_class=weapon_livelihood target_class=mountain; affixes=Ca
96; construction=taddhita relation=devotion_to base_class=inanimate is_place=false is_time=false; affixes=Wak
99; construction=taddhita relation=devotion_to base_class=gotra|ksatriya stem=Opagava|nakula; affixes=vuY options=bounded
100; construction=taddhita relation=devotion_to base_class=ruling_people same_as_country=true number=Bahu; operation=treat_as_country
104; construction=taddhita relation=taught_by base_class=pupil_of_kalapin|pupil_of_vaisampayana; affixes=Rini
105; construction=taddhita relation=taught_by teacher_class=ancient target_class=brahmana_text|kalpa_text; affixes=Rini
106; construction=taddhita relation=taught_by stem=SOnaka register=Vedic; affixes=Rini
112; construction=taddhita relation=same_direction base_case=3 default_scope_verified=true; affixes=aR options=default_if_no_exception
113; construction=taddhita relation=same_direction base_case=3; affixes=tasi
114; construction=taddhita relation=same_direction stem=uras base_case=3; affixes=yat|tasi
115; construction=taddhita relation=discovered_by base_case=3 default_scope_verified=true; affixes=aR options=default_if_no_exception
116; construction=taddhita relation=authored_by target_class=book base_case=3 default_scope_verified=true; affixes=aR options=default_if_no_exception
117; construction=taddhita relation=made_by proper_name=true base_case=3 default_scope_verified=true; affixes=aR options=default_if_no_exception
125; construction=taddhita relation=feud|marriage_alliance compound=dvandva; affixes=vun
126; construction=taddhita relation=belonging_to base_class=gotra|vedic_school; affixes=vuY
127; construction=taddhita relation=collection|mark|sign base_affix=aY|yaY|iY; affixes=aR
128; construction=taddhita relation=collection|mark|sign stem=SAkala; affixes=aR options=apply|omit
130; construction=taddhita relation=belonging_to base_class=gotra target_class=staff_bearing_boys|pupils; exclude=vuY
133; construction=taddhita relation=belonging_to stem=ATarvaRika; affixes=aR elide=ika
140; construction=taddhita relation=product_of initial_accent=anudatta; affixes=aY
143; construction=taddhita relation=product_of|made_of register=classical target_class=nonfood_nonclothing; affixes=mayaw options=apply|omit
148; construction=taddhita relation=made_of stem=vrIhi target_class=purodasa; affixes=mayaw
149; construction=taddhita relation=made_of stem=tila|yava proper_name=false; affixes=mayaw
150; construction=taddhita relation=made_of base_two_vowels=true register=Vedic; affixes=mayaw
151; construction=taddhita relation=made_of stem=varDra|bilva register=Vedic; exclude=mayaw
152; construction=taddhita relation=made_of stem=tAla; affixes=aR
153; construction=taddhita relation=made_of base_class=gold target_class=measure; affixes=aR
155; construction=taddhita relation=product_of|made_of base_affix_marker=Y same_sense=true; affixes=aY
156; construction=taddhita relation=product_of|made_of base_class=measure; inherit=bought_for
166; construction=taddhita relation=fruit_of stem=jambU; options=lup|retain
167; construction=taddhita relation=fruit_of stem=harItakI; operation=lup
168; construction=taddhita relation=product_of stem=kaMsIya; affixes=yaY operation=prior_affix_luk
168; construction=taddhita relation=product_of stem=paraSavya; affixes=aY operation=prior_affix_luk
''')
T44=compile_rows('4','''
64; construction=taddhita relation=recitation_errors compound=true first_many_vowels=true ending=anya; affixes=Wac
71; construction=taddhita relation=studies_at base_class=unfit_study_place|unfit_study_time; affixes=Wak
79; construction=taddhita relation=carries stem=ekaDura; affixes=Ka options=luk|retain
89; construction=taddhita relation=pledge stem=Denu proper_name=true; surface=DenuzyA
91; construction=taddhita relation=to_be_crossed stem=nO; affixes=yat
91; construction=taddhita relation=equal_age stem=vayas; affixes=yat
91; construction=taddhita relation=to_be_gained stem=Darma; affixes=yat
91; construction=taddhita relation=to_be_killed stem=viza; affixes=yat
91; construction=taddhita relation=to_be_uprooted stem=mUla; affixes=yat
94; construction=taddhita relation=born_from stem=uras target_class=son base_case=3; affixes=aR|yat
96; construction=taddhita relation=binding stem=hfdaya target_class=vedic_verse; affixes=yat
97; construction=taddhita relation=means_of stem=mata; affixes=yat
97; construction=taddhita relation=talk_among stem=jana; affixes=yat
97; construction=taddhita relation=ploughing_with stem=hala; affixes=yat
108; construction=taddhita relation=same_womb stem=samAnodara; affixes=yat accent=o_udatta
109; construction=taddhita relation=same_womb stem=sodara; affixes=ya
110; construction=taddhita relation=being_there register=Vedic; affixes=yat
113; construction=taddhita relation=being_there stem=srotas register=Vedic; affixes=qyat|qya options=apply|omit
114; construction=taddhita relation=being_there stem=sagarBa|sayUTa|sanuta register=Vedic; affixes=yan
119; construction=taddhita relation=offered_on stem=barhis register=Vedic; affixes=yat
120; construction=taddhita relation=messenger_share|messenger_errand stem=dUta register=Vedic; affixes=yat
121; construction=taddhita relation=slayer_of stem=rakzas|yAtu register=Vedic; affixes=yat
122; construction=taddhita relation=worthy_of_praise stem=revatI|jagatI|havizyA register=Vedic; affixes=yat
123; construction=taddhita relation=belonging_to stem=asura register=Vedic; affixes=yat
124; construction=taddhita relation=magic_of stem=asura register=Vedic; affixes=aR
125; construction=taddhita relation=brick_laid_with_mantra base_affix=matup register=Vedic; affixes=yat operation=prior_affix_luk
126; construction=taddhita relation=brick_laid_with_mantra stem=aSvimat register=Vedic; affixes=aR operation=prior_affix_luk
127; construction=taddhita relation=brick_called_vayasya stem=mUrDan register=Vedic; affixes=matup
128; construction=taddhita relation=possessing target_class=month|body register=Vedic; affixes=yat
129; construction=taddhita relation=possessing stem=maDu target_class=month|body register=Vedic; affixes=Ya|yat
130; construction=taddhita relation=possessing stem=ojas target_class=day register=Vedic; affixes=yat|Ka
131; construction=taddhita relation=possessing ending=Baga first=veSas|yaSas register=Vedic; affixes=yal
132; construction=taddhita relation=possessing ending=Baga first=veSas|yaSas register=Vedic; affixes=Ka
133; construction=taddhita relation=made_by_ancients stem=pUrva register=Vedic; affixes=ina|ya
134; construction=taddhita relation=purified_with stem=ap register=Vedic; affixes=yat
135; construction=taddhita relation=equal_to stem=sahasra register=Vedic; affixes=Ga
136; construction=taddhita relation=possessing stem=sahasra register=Vedic; affixes=Ga
137; construction=taddhita relation=worthy_of stem=soma register=Vedic; affixes=ya
138; construction=taddhita relation=made_of stem=soma register=Vedic; affixes=ya
139; construction=taddhita relation=made_of stem=maDu register=Vedic; affixes=ya
140; construction=taddhita relation=made_of|collection stem=vasu register=Vedic; affixes=ya
141; construction=taddhita relation=same_meaning stem=nakzatra register=Vedic; affixes=Ga
142; construction=taddhita relation=same_meaning stem=sarva|deva register=Vedic; affixes=tAtil
143; construction=taddhita relation=brings_about stem=Siva|Sam|arizwa register=Vedic; affixes=tAtil
144; construction=taddhita relation=state_of stem=Siva|Sam|arizwa register=Vedic; affixes=tAtil
''')
EXTRA=compile_rows('3','''
78; construction=taddhita relation=originating_from stem=ftu; affixes=WaY
80; construction=taddhita relation=originating_from base_class=gotra; inherit=mark_of
122; construction=taddhita relation=belonging_to ending=raTa first_class=draught_animal; affixes=aY
''')
TABLE=FEM+LINEAGE+T42+T43+T44+EXTRA

def derive(**facts):
    r=_licenses('nominal_derivation',facts,[row for row in TABLE if 'inherit' not in row[2]])
    ids={t['rule_id'] for t in r['trace']}
    precedence={'4.1.29':('4.1.28',),'4.1.53':('4.1.52',),'4.1.56':('4.1.54','4.1.55'),'4.1.57':('4.1.54','4.1.55'),'4.1.58':('4.1.54','4.1.55'),'4.1.109':('4.1.108',),'4.1.178':('4.1.176','4.1.177'),'4.1.91':('4.1.90',),'4.2.113':('4.2.112',),'4.3.151':('4.3.150',),'4.3.130':('4.3.126',),'4.3.7':('4.3.6',)}
    blocked=ids&{i for k,vs in precedence.items() if k in ids for i in vs}
    r['blocked']=sorted(blocked)
    r['trace']=[t for t in r['trace'] if t['rule_id'] not in blocked]
    if r['value']:r['value']=[t for t in r['value'] if t['rule_id'] not in blocked]
    r.pop('digest');r['digest']=fingerprint(r)
    return r
