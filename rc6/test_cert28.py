"""Bounded developer diagnostic evidence; each fixture has a changed/unknown premise."""
import json,os,unittest
from rc6 import panini_clause28 as c,panini_meta28 as m,panini_nominal28 as n,panini_predicate28 as p,panini_vedic28 as v
W=[]
class Cert28(unittest.TestCase):
 def check(self,fn,rid,f,expected,change,op=None):
    args=(op,) if op else ()
    r=fn(*args,**f); neg=fn(*args,**dict(f,**change))
    self.assertIn(rid,[t['rule_id'] for t in r['trace']],(rid,r))
    self.assertNotIn(rid,[t['rule_id'] for t in neg['trace']],(rid,neg))
    self.assertFalse(r['authorized']);self.assertFalse(r['executed'])
    if isinstance(r['value'],list) and r['value'] and isinstance(r['value'][0],dict) and 'rule_id' in r['value'][0]:
      self.assertEqual(next(b['license'] for b in r['value'] if b['rule_id']==rid),expected)
    else:self.assertEqual(r['value'],expected)
    W.append(dict(report=r,negative=neg,tested_rule=rid,implementation=fn.__module__,test=self._testMethodName))
 def test_context(self):
    rows=[
    (8,dict(vedic=True,relation='fear'),{'lakara':['lew']}),
    (9,dict(vedic=True,relation='infinitival'),{'affixes':['se','sen','ase','asen','kse','kasen','aDyE','aDyEn','kaDyE','kaDyEn','SaDyE','SaDyEn','tavE','taveN','taven']}),
    (13,dict(vedic=True,relation='infinitival',governor='ISvara'),{'affixes':['tosun','kasun']}),
    (16,dict(vedic=True,relation='event_marks_time',root='sTA'),{'affixes':['tosun']}),
    (18,dict(relation='prohibition',particle='alam',school='eastern'),{'affixes':['ktvA']}),
    (19,dict(relation='exchange',root='mA',school='northern'),{'affixes':['ktvA']}),
    (20,dict(relation='earlier_later',particle='para'),{'affixes':['ktvA']}),
    (24,dict(same_agent=True,earlier=True,particle='agre'),{'affixes':['ktvA','Ramul'],'ordinary_alternative':True}),
    (25,dict(same_agent=True,earlier=True,root='kf',role='karman',relation='insult'),{'affixes':['KamuY']}),
    (26,dict(same_agent=True,earlier=True,root='kf',governor='svAdu'),None),
    (27,dict(root='kf',particle='evam',redundant_kr=True),None),
    (28,dict(root='kf',particle='yaTA',relation='irritated_reply',redundant_kr=True),None),
    (29,dict(root='dfS',role='karman',relation='totality'),None),
    (30,dict(root='jIv',role='karman',governor='yAvat'),None),
    (31,dict(root='pUr',role='karman',governor='udara'),None),
    (32,dict(root='pUr',role='karman',relation='rain_measure'),{'affixes':['Ramul'],'u_elision':['apply','omit']}),
    (33,dict(root='knop',role='karman',governor='cela',relation='rain_measure'),None),
    (34,dict(root='kaz',role='karman',governor='samUla'),None),
    (35,dict(root='piz',role='karman',governor='Suzka'),None),
    (36,dict(root='han',role='karman',governor='samUla'),None),
    (37,dict(root='han',role='karana'),None),
    (38,dict(root='piz',role='karana',relation='moistening'),None),
    (39,dict(root='grah',role='karana',governor='hasta'),None),
    (40,dict(root='puz',role='karana',relation='own_property'),None),
    (41,dict(root='banD',role='adhikarana'),None),
    (42,dict(root='banD',relation='proper_name'),None),
    (43,dict(root='naS',role='karta',governor='jIva'),None),
    (44,dict(root='Suz',role='karta',governor='UrDva'),None),
    (45,dict(role='karta',relation='comparison_standard'),None),
    (47,dict(root='daMS',prefix='upa',case=3),None),
    (48,dict(case=3,root_class='injury',same_object=True),None),
    (49,dict(case=7,root='ruD',prefix='upa'),None),
    (50,dict(case=3,relation='close_contact'),None),
    (51,dict(case=7,relation='measure'),None),
    (52,dict(role='apadana',relation='haste'),None),
    (53,dict(case=2,relation='haste'),None),
    (54,dict(case=2,governor_class='own_body_part',nonvital=True),None),
    (55,dict(case=2,governor_class='own_body_part',relation='affected_part'),None),
    (56,dict(case=2,root='viS',relation='pervasion'),None),
    (57,dict(case=2,root='as',governor_class='time',relation='interval_between_actions'),None),
    (58,dict(case=2,root='diS',prefix='A',governor='nAman'),None),
    (59,dict(root='kf',governor_class='indeclinable',relation='unwanted_report'),{'affixes':['ktvA','Ramul']}),
    (60,dict(root='kf',governor='tiryak',relation='completion'),{'affixes':['ktvA','Ramul']}),
    (61,dict(root='BU',governor_class='own_body_part',governor_affix='tas'),{'affixes':['ktvA','Ramul']}),
    (62,dict(root='kf',governor_affix='DA',relation='change_of_state'),{'affixes':['ktvA','Ramul']}),
    (63,dict(root='BU',governor='tUznIm'),{'affixes':['ktvA','Ramul']}),
    (64,dict(root='BU',governor='anvak',relation='conformity'),{'affixes':['ktvA','Ramul']}),
    (65,dict(relation='complement',governor_sense='able'),{'affixes':['tumun']}),
    (66,dict(relation='complement',governor_sense='sufficiency'),{'affixes':['tumun']})]
    for i,f,e in rows:
      with self.subTest(rule=i):self.check(c.contextual_affixes,'3.4.'+str(i),f,e or {'affixes':['Ramul']},{next(iter(f)):None})
 def test_linked(self):
    f=dict(linked_verbs=True,relation='repeated_action',root='kf')
    for i,e in [(1,{'time_override':True}),(2,{'lakara':'low','endings':['hi','sva'],'ta_dhvam_optional':True}),(4,{'following_root':'kf','ordinary_inflection':True})]:self.check(c.linked_predicate,'3.4.'+str(i),f,e,dict(linked_verbs=False))
    f=dict(linked_verbs=True,relation='coordinated_actions')
    for i,e in [(3,{'lakara':['low','ordinary']}),(5,{'following_root_class':'general_action'})]:self.check(c.linked_predicate,'3.4.'+str(i),f,e,dict(linked_verbs=False))
    self.check(c.linked_predicate,'3.4.6',dict(linked_verbs=True,vedic=True,relation='time_expression'),{'lakara':['luN','laN','liw'],'time_not_determined_by_lakara':True},dict(vedic=False))
    self.check(c.linked_predicate,'3.4.23',dict(relation='earlier_action',same_agent=True,earlier=True,particle='yad',sentence_complete=True,repetition=True),{'exclude':['ktvA','Ramul'],'only_this_construction':True},dict(repetition=False))
    self.check(c.linked_predicate,'3.4.46',dict(construction='Ramul',root='han',role='karana'),{'following_root':'han','ordinary_inflection':True},dict(role='karta'))
    for i,f,e in [(67,dict(affix='krt',other_role_rule=False),['karta']),(68,dict(affix='krtya',word='geya'),['karman','karta']),(69,dict(affix='lakara'),['karman','karta']),(70,dict(affix='krtya'),['karman']),(71,dict(affix='kta',beginning=True),['karman','karta']),(72,dict(affix='kta',motion=True),['karman','karta']),(73,dict(affix='lexical_krt',word='goGna'),['sampradana']),(74,dict(affix='lexical_krt',word='BIma'),['apadana']),(76,dict(affix='kta',root_sense='eat'),['adhikarana','karman'])]:
      self.check(c.suffix_roles,'3.4.'+str(i),dict(f,transitive=True),e,dict(transitive=None))
 def test_vedic(self):
    for rid,f,e,neg in [
    ('7.1.103',dict(root='tF',stem='tatF',affix='kin',corpus='Vedic'),dict(intermediates=['tatur'],pending_affix='kin',not_exhaustive=True),dict(stem='tF')),
    ('7.2.69',dict(root='san',stem='san',affix='kvasu_accusative_singular_masculine',preceding='sanim',corpus='Maitrayani_Srauta'),dict(surface='sasanivAMsam',retain_reduplication=True,it_augment=True),dict(preceding=None)),
    ('7.4.39',dict(root=None,stem='kavi',affix='kyac',corpus='Rgveda'),dict(intermediate_stem='kav',pending_affix='kyac'),dict(corpus='Vedic')),
    ('7.4.65',dict(root='BU',stem='BU',affix='yaN_luk+low',corpus='Rgveda',number='Eka',person='Prathama',pada='Parasmaipada'),dict(surface='boBUtu',block_guna=True),dict(number='Dvi')),
    ('7.4.65',dict(root='F',stem='F',affix='law',corpus='Rgveda',number='Eka',person='Madhyama',pada='Parasmaipada'),dict(surface='alarzi',irregular_abhyasa=True),dict(person='Prathama'))]:
      self.check(v.derive,rid,f,e,neg)
 def test_meta(self):
    self.check(m.pratyahara,'1.1.71',dict(start='a',marker='c'),list('aiufxeoEO'),dict(marker='b'))
    rows=[
    (m.phonology,'1.1.16','pragrhya',dict(form='vAyo',vocative_singular=True,next='iti',vedic=False,school='Sakalya'),['pragrhya','ordinary']),
    (m.phonology,'1.1.19','pragrhya',dict(form='somI',case_sense=7,vedic=True),['pragrhya']),
    (m.phonology,'1.1.21','edge',dict(items=['a']),dict(first='a',last='a')),
    (m.phonology,'1.1.50','closest',dict(original='i',candidates=['I','U']),['I']),
    (m.phonology,'1.1.57','substitution_memory',dict(original='i',following_trigger=True,prior_operation=True,operation='other_verified'),dict(use_original=True)),
    (m.phonology,'1.1.58','substitution_memory',dict(original='i',following_trigger=True,prior_operation=True,operation='accent'),dict(use_original=False)),
    (m.phonology,'1.1.59','substitution_memory',dict(original='i',following_trigger=True,prior_operation=True,operation='doubling',following_vowel=True),dict(use_original=True)),
    (m.phonology,'1.1.69','savarna_scope',dict(suffix_part=False,sound='i',designation='an'),dict(simple_vowels=['i','I'],accent_nasality_not_enumerated=True)),
    (m.phonology,'1.2.28','duration_target',dict(explicit_target=False,duration='pluta',sounds='rAma'),[1,3]),
    (m.designation,'1.1.25','numeral',dict(affix='qati',numeral=True),'zat'),
    (m.designation,'1.1.28','pronoun',dict(sarva_list=True,compound='bahuvrihi',direction=True),['sarvanaman','ordinary']),
    (m.designation,'1.1.32','pronoun',dict(sarva_list=True,compound='dvandva',affix='jas'),['sarvanaman','ordinary']),
    (m.designation,'1.1.35','pronoun',dict(affix='jas',stem='sva',sense='own'),['sarvanaman','ordinary']),
    (m.designation,'1.1.36','pronoun',dict(affix='jas',stem='antara',sense='outside'),['sarvanaman','ordinary']),
    (m.designation,'1.2.6','kit',dict(root='BU',affix='liw',pit=False),['kit']),
    (m.designation,'1.2.16','kit',dict(root='yam',sense='marry',affix='sic',pada='Atmanepada'),['kit','ordinary']),
    (m.designation,'1.2.21','kit',dict(affix='kta',root='bud',it=True,sense='bhava'),['kit','akit']),
    (m.designation,'1.3.11','heading',dict(teaching_accent='svarita',term='pratyaya'),dict(governing_heading='pratyaya',scope_end_unresolved=True)),
    (m.designation,'1.4.9','ghi',dict(stem='pati',governed_case=6,vedic=True),['ghi','ordinary']),
    (m.designation,'1.4.20','bha',dict(word='ayasmaya',vedic=True),'bha'),
    (m.designation,'1.4.62','gati',dict(verb_link=True,imitative=True,followed_iti=False),'gati'),
    (m.designation,'1.4.67','gati',dict(verb_link=True,word='puras',indeclinable=True),'gati'),
    (m.designation,'1.4.68','gati',dict(verb_link=True,word='astam',indeclinable=True),'gati'),
    (m.designation,'1.4.69','gati',dict(verb_link=True,word='acCa',verb_sense='speech'),'gati'),
    (m.designation,'1.4.81','prefix_order',dict(designation='gati',vedic=True,position='after',interposed=False),'allowed'),
    (m.designation,'1.4.82','prefix_order',dict(designation='upasarga',vedic=True,interposed=True),'allowed'),
    (m.designation,'1.4.106','jest',dict(root='man',sense='jest',other_person='Madhyama'),dict(man_person='Uttama',man_number='Eka',other_person='Madhyama'))]
    for fn,rid,op,f,e in rows:
      with self.subTest(rule=rid):self.check(fn,rid,f,e,{next(iter(f)):None},op)
    for rid,f,e in [
      ('1.2.66',dict(elder_feminine='gArgI',junior='gArgyAyaRa',descent_only_difference=True),dict(retained='gArgI',masculine_treatment=True)),
      ('1.2.69',dict(neuter='Suklam',nonneuter='Sukla',gender_only_difference=True),dict(retained='Suklam',gender='Napumsaka',number=['Eka','Dvi'])),
      ('1.2.72',dict(pronoun='tad',other_nonpronoun='nara'),dict(retained='tad',number='Dvi')),
      ('1.2.73',dict(female_term='go',male_term='vfza',domestic_animal_group=True,young=False),dict(retained='go',gender='Stri',number='Bahu'))]:
      self.check(m.nominal_retention,rid,dict(f,same_case=True),e,dict(same_case=False))
 def test_nominal(self):
    for i,f,e in [(27,dict(members=['aSva','vaqavA'],kind='dvandva',first_gender='Pum'),['Pum']),(28,dict(members=['hemanta','SiSira'],kind='dvandva',vedic=True,first_gender='Pum'),['Pum']),(29,dict(members=['tri','rAtra'],kind='tatpurusha'),['Pum']),(30,dict(members=['a','paTa'],kind='tatpurusha'),['Napumsaka']),(31,dict(members=['arDa','fc'],kind='tatpurusha',ardharca_list=True),['Pum','Napumsaka'])]:
      self.check(n.compound_gender,'2.4.'+str(i),f,e,dict(kind='other'))
    for i,stem,af,e in [(32,'idam','Bis',dict(replacement='a',accent='anudatta')),(33,'etad','tra',dict(replacement='a',suffix='tra',accent='anudatta',suffix_accent='anudatta')),(34,'idam','am',dict(replacement='ena',accent='anudatta'))]:
      self.check(n.anaphoric,'2.4.'+str(i),dict(stem=stem,affix=af,anaphora=True,distinct_referent=False),e,dict(distinct_referent=True))
    base=dict(stem='garga',affix='aR',relation='yuvan',number='Bahu',gender='Pum',same_suffixed_word=True)
    for i,f,e in [(58,dict(base_class='ksatriya_clan'),['luk']),(59,dict(stem='pEla'),['luk']),(60,dict(base_affix='iY',school='eastern'),['luk']),(61,dict(stem='tOlvali'),['retain_affix']),(63,dict(relation='gotra',stem='yaska'),['luk']),(64,dict(relation='gotra',affix='yaY'),['luk']),(65,dict(relation='gotra',stem='atri'),['luk']),(66,dict(relation='gotra',affix='iY',region='eastern',stem='garga'),['luk']),(67,dict(relation='gotra',stem='gopavana'),['retain_affix']),(68,dict(relation='gotra',stem='tikakitava',compound='dvandva'),['luk']),(69,dict(relation='gotra',stem='upaka',compound='none'),['luk','retain_affix']),(70,dict(relation='gotra',stem='kORqinya'),[dict(replacement='kuRqinac')])]:
      self.check(n.lineage,'2.4.'+str(i),dict(base,**f),e,dict(relation='other'))
    for i,f in [(69,dict(affix='ktvA',exception=False)),(70,dict(affix='aka',sense='future'))]:
      self.check(n.case_scope,'2.3.'+str(i),dict(relation='krt_dependent',expressed=False,role='karta',**f),dict(exclude=['Sasthi'],only_krt_dependency=True),dict(expressed=True),'case')
    self.check(n.case_scope,'1.4.23',dict(relation='independent_agent',event_relation=True),dict(values=['karta'],dependent_rules=['1.4.54']),dict(event_relation=False),'karaka')
    self.check(n.case_scope,'1.4.83',dict(particle='anu',sense='sign',verb_prefix=False),dict(values=['karmapravacaniya'],dependent_rules=['1.4.84','1.4.90']),dict(verb_prefix=True),'particle')
    self.check(n.case_scope,'2.3.1',dict(relation='verbal_role',role='karana',expressed=False,lemma='daRqa',root='han'),dict(values=['Trtiya'],dependent_rules=['2.3.18']),dict(expressed=True),'case')
    for i,f,e in [(39,dict(root='ad',affix='laN',register='Vedic',ending='tAm'),dict(intermediate_roots=['Gas','ad'],not_exhaustive=True)),(73,dict(root='trE',affix='Sap',register='Vedic',ending='Dvam'),dict(elision='luk',attested_surface='trADvam')),(76,dict(root='dA',affix='Sap',register='Vedic',ending='tip'),dict(block_slu=True,attested_surface='dAti')),(80,dict(root='Gas',affix='cli',register='mantra'),dict(elision='luk')),(81,dict(root='eD',affix='liw_after_Am',register='classical'),dict(elision='luk',retained='eDAm',auxiliary_required=True)),(84,dict(root=None,affix='sup',register='classical',compound='avyayibhava',stem='upakfzRa',case=3),dict(alternatives=['am','ordinary'],not_exhaustive=True))]:
      self.check(n.special_morphology,'2.4.'+str(i),f,e,dict(affix='other'))
    self.check(n.accent_group,'2.1.2',dict(first='rAmaH',first_category='subanta',next_word='deva',next_vocative=True,connected=True),dict(accent_group=['rAmaH','deva'],first_treated_as_part_of_second=True),dict(connected=False))
    for i,mem,meaning,word,kind in [(17,['tizWat','go'],'milking_time','tizWadgu','avyayibhava'),(48,['pAtre','samita'],'censure','pAtresamita','tatpurusha'),(72,['mayUra','vyaMsaka'],'cunning_comparison','mayUravyaMsaka','tatpurusha')]:
      self.check(n.lexical_compound,'2.1.'+str(i),dict(members=mem,meaning=meaning,connected=True),dict(surface=word,kind=kind),dict(connected=False))
 def test_predicate(self):
    base=dict(time='past',particle='none',not_today=True,perceived=False,context='ordinary')
    for rid,f,e in [
      ('3.2.112',dict(context='remembering'),['lfw']),('3.2.113',dict(context='remembering',particle='yad',expects_clause=False),['ordinary_past']),('3.2.114',dict(context='remembering',particle='yad',expects_clause=True),['lfw','ordinary_past']),('3.2.116',dict(particle='ha'),['laN','liw']),('3.2.117',dict(context='question',recent=True),['laN','liw']),('3.2.118',dict(particle='sma'),['law']),('3.2.119',dict(particle='sma',perceived=True),['law']),('3.2.120',dict(context='answer',particle='nanu'),['law']),('3.2.121',dict(context='answer',particle='nu'),['law','ordinary_past']),('3.2.122',dict(particle='purA'),['law','luN','ordinary_past']),
      ('3.3.4',dict(time='future',particle='purA'),['law']),('3.3.5',dict(time='future',particle='kadA'),['law','ordinary_future']),('3.3.6',dict(time='future',context='wish_to_obtain',interrogative=True),['law','ordinary_future']),('3.3.7',dict(time='future',context='obtaining_wished_object'),['law','ordinary_future']),('3.3.8',dict(time='future',context='imperative_sense',later_muhurta=False),['law','ordinary_future']),('3.3.9',dict(time='future',context='imperative_sense',later_muhurta=True),['law','liN','ordinary_future'])]:
      self.check(p.temporal,rid,dict(base,**f),e,dict(time='unknown'))
    for i,ctx in [(125,'vocative'),(126,'action_cause')]:self.check(p.participle,'3.2.'+str(i),dict(lakara='law',context=ctx),dict(affixes=['Satf','SAnac']),dict(lakara='liw'))
    for i,f,e in [(11,dict(time='future',relation='purpose',denotation='bhava'),['BAva_affix']),(12,dict(time='future',relation='purpose',object_present=True),['aR']),(20,dict(sense='measure_name',denotation='bhava'),['GaY']),(82,dict(root='han',upapada='ayas',denotation='karana'),['ap']),(83,dict(root='han',upapada='stamba',denotation='karana'),['ka','ap']),(84,dict(root='han',prefix='pari',denotation='karana'),dict(affixes=['ap'],root_replacement='Ga')),(110,dict(gender='Stri',sense='question'),['iY','Rvul']),(111,dict(gender='Stri',sense='debt'),['Rvuc']),(112,dict(gender='Stri',sense='curse',prefix='naY'),['ani']),(114,dict(gender='Napumsaka',denotation='bhava'),['kta']),(116,dict(gender='Napumsaka',denotation='bhava',object_present=True,body_pleasure=True),['lyuw']),(127,dict(root='kf',particle='su',sense='easy',upapada_role='karman'),['Kal']),(128,dict(root_final='A',particle='dus',sense='difficult'),['yuc']),(129,dict(vedic=True,root_class='motion',particle='su',sense='easy'),['yuc'])]:
      self.check(p.nominalize,'3.3.'+str(i),f,dict(affixes=e) if isinstance(e,list) else e,{next(iter(f)):None})
    for i,root,prefix,sense,forms in [(68,'mad','pra','joy',['pramada']),(70,'glah','','dice_stake',['glaha']),(74,'hve','A','watering_trough',['AhAva']),(79,'han','pra','porch',['praGaRa','praGARa']),(80,'han','ud','striking_block',['udGana']),(81,'han','apa','body_part',['apaGana']),(85,'han','upa','support',['upaGna']),(86,'han','sam','group',['saMGa']),(87,'han','ni','evenly_measured',['niGa']),(124,'nI','A','net',['AnAya'])]:
      self.check(p.lexical_nominal,'3.3.'+str(i),dict(root=root,prefix=prefix,sense=sense),dict(forms=forms,lexical_exception=True),dict(sense='other'))
def tearDownModule():
 if os.environ.get('CERT28_WITNESSES'):
    with open(os.environ['CERT28_WITNESSES'],'w') as w:json.dump(W,w,ensure_ascii=False,indent=2,sort_keys=True)

class Lexical28(unittest.TestCase):
 # Do not inherit/re-run base diagnostics.
 check=Cert28.check
 def test_extra(self):
    from rc6 import panini_lexical28 as l
    rows=[
     ('3.3.93',dict(root_class='ghu',object_present=True,denotation='adhikarana',proper_name=True),dict(affixes=['ki'])),
     ('3.3.96',dict(register='mantra',root='pac',gender='Stri',denotation='bhava'),dict(affixes=['ktin'],accent='udatta')),
     ('3.3.97',dict(register='mantra',word='Uti',gender='Stri'),dict(affix='ktin',accent='udatta')),
     ('3.3.100',dict(root='kf',gender='Stri',denotation='bhava'),dict(affixes=['Sa','kyap'],accent='udatta')),
     ('3.3.105',dict(root='cinti',gender='Stri',denotation='bhava'),dict(affixes=['aN'])),
     ('3.3.108',dict(prefix='pra',root='Card',sense='disease_name',gender='Stri'),dict(affixes=['Rvul'],surface='pracCardikA',not_exhaustive=True)),
     ('3.3.109',dict(root='BaYj',object='SAla',sense='game_name',gender='Stri'),dict(affixes=['Rvul'],surface='SAlaBaYjikA')),
     ('3.3.113',dict(root='snA',affix='anIyar',denotation='karana',governor='cUrRa'),dict(surface='snAnIya',role='karana',not_exhaustive=True)),
     ('3.3.119',dict(root='car',object='go',denotation='adhikarana',gender='Pum',proper_name=True),dict(affixes=['Ga'],surface='gocara')),
     ('3.3.122',dict(root='i',prefix='aDi',denotation='adhikarana',gender='Pum',proper_name=True),dict(affixes=['GaY'],surface='aDyAya')),
     ('3.3.123',dict(root='aYc',prefix='ud',object='tEla',denotation='karana',gender='Pum'),dict(affixes=['GaY'],surface='tElodaNka')),
     ('3.3.130',dict(root='duh',particle='su',register='Vedic',sense='easy'),dict(affixes=['yuc'],surface='sudohana',not_exhaustive=True)),
     ('3.3.141',dict(time='past',relation='censure',particle='api',optative_ground=True,failed_action=True),dict(lakaras=['lfN','law'],not_exhaustive=True)),
     ('3.4.10',dict(root='yA',prefix='pra',register='Vedic',sense='infinitival'),dict(affixes=['kE'],surface='prayE')),
     ('3.4.11',dict(root='dfS',register='Vedic',sense='infinitival'),dict(affixes=['ke'],surface='dfSe')),
     ('3.4.15',dict(root='cakz',prefix='ava',register='Vedic',sense='gerundive'),dict(affixes=['eS'],surface='avacakze'))]
    for rid,f,e in rows:
      self.check(l.derive,rid,f,e,{next(iter(f)):None})
    self.check(l.imperative_endings,'3.4.85',dict(lakara='low',ending='tas',pada='Parasmaipada'),dict(ending='tAm',inherit_lan_ending=True,past_augment=False),dict(lakara='law'))

class Clause28(unittest.TestCase):
 def test_morphology_bridge(self):
    from rc6.g3_clause import Grammar
    self.bridge(Grammar)
 @unittest.skipUnless(os.environ.get("SCL_NATIVE_BINARY"),"native research binary not configured")
 def test_native_morphology_bridge(self):
    from rc6.g3_clause import Grammar
    self.bridge(lambda **kw:Grammar.with_native(os.environ["SCL_NATIVE_BINARY"],**kw))
 def bridge(self, constructor):
    g=constructor(nouns=(('rāma','Pum','basic','human','noun','Prathama'),),verbs=(('01.0001',(),'become',(),()),))
    r=g.derive_typed_nonfinite(dict(relation='complement',governor_sense='able'),root_id='01.0001')
    self.assertTrue(r['realization_complete'],r)
    self.assertIn('Bavitum',[v['surface_slp1'] for v in r['branches'][0]['derivation']['variants']])
    self.assertFalse(r['exhaustive']);self.assertFalse(r['authorized'])
    r=g.derive_typed_nonfinite(dict(root='han',role='karana'),root_id='01.0001')
    self.assertFalse(r['realization_complete']);self.assertIsNone(r['branches'][0]['derivation'])
    r=g.derive_typed_temporal(dict(time='future',particle='kadA',not_today=True,perceived=False,context='ordinary'),root_id='01.0001',number='Eka',person='Prathama')
    self.assertEqual([x['status'] for x in r['branches']],['derived','unresolved'])
    self.assertFalse(r['realization_complete']);self.assertFalse(r['exhaustive'])
    self.assertEqual(g.license_typed_suffix_roles(affix='kta',transitive=True,motion=True)['value'],['karman','karta'])
