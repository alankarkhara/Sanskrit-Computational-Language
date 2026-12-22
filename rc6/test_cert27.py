"""Diagnostic specifications, independently stated expected outputs.
Pairs exercise licensed scope versus disqualifying/unknown conditions."""
import unittest,json,os
from rc6.panini_compounds27 import compound,order,compound_gender,collective,AB,TP,BV,D
from rc6.panini_structure27 import number,retention,concord,accent,metagrammar,recitation
W=[]
# Explicit fixture-only negatives for all non-applicable semantic alternatives.
BASE={'adverbial':dict(particle='none',case=1,meaning='ordinary',left_class='noun',right_class='noun'),
'case_link':dict(case=1,left_class='noun',right_affix='none',meaning='ordinary'),
'same_reference':dict(left='nara',right='nara',left_class='noun',right_class='noun',meaning='ordinary',common_property_explicit=True,left_negated=False,right_negated=False,left_affix='none',right_affix='none'),
'part_whole':dict(left='nara',left_gender='Pum',case=1),
'measure':dict(left_class='noun',meaning='ordinary'),
'genitive':dict(case=6,right_class='noun',right_affix='none',meaning='ordinary'),
'upapada':dict(right_class='noun',right_affix='none',case=1),
'external':dict(left_class='noun',right_class='noun',meaning='ordinary',identical=False,case=1)}
class Cert27(unittest.TestCase):
 def test_compound(self):
    rows=[
    ('2.1.12','adverbial',dict(particle='bahis',case=5),AB),
    ('2.1.16','adverbial',dict(particle='anu',meaning='length_along'),AB),
    ('2.1.18','adverbial',dict(particle='maDye',case=6),AB),
    ('2.1.20','adverbial',dict(left_class='numeral',right_class='river_name'),AB),
    ('2.1.21','adverbial',dict(right_class='river_name',meaning='external_proper_name'),AB),
    ('2.1.29','case_link',dict(case=2,left_class='time',meaning='continuous_duration'),TP),
    ('2.1.35','case_link',dict(case=3,meaning='ingredient_mixed_with_food'),TP),
    ('2.1.43','case_link',dict(case=7,right_affix='krtya',meaning='debt'),TP),
    ('2.1.45','case_link',dict(case=7,right_affix='kta',left_class='day_night_part'),TP),
    ('2.1.47','case_link',dict(case=7,right_affix='kta',meaning='contempt'),TP),
    ('2.1.50','same_reference',dict(left_class='direction',meaning='proper_name'),TP),
    ('2.1.53','same_reference',dict(left_class='condemned',right_class='condemning_word'),TP),
    ('2.1.55','same_reference',dict(left_class='comparison_standard',right_class='common_property'),TP),
    ('2.1.56','same_reference',dict(left_class='compared_entity',right='vyAGra',common_property_explicit=False),TP),
    ('2.1.58','same_reference',dict(left='praTama'),TP),
    ('2.1.59','same_reference',dict(left='SreRI',right='kfta',meaning='made_into_group'),TP),
    ('2.1.60','same_reference',dict(left_affix='kta',right_affix='kta',right_negated=True),TP),
    ('2.1.66','same_reference',dict(left_class='class_noun',right_class='commendatory'),TP),
    ('2.1.69','same_reference',dict(left_class='color',right_class='color'),TP),
    ('2.1.71','same_reference',dict(left_class='quadruped',right='garBiRI'),TP),
    ('2.2.2','part_whole',dict(left='arDa',left_gender='Napumsaka'),TP),
    ('2.2.3','part_whole',dict(left='tftIya'),TP),
    ('2.2.4','part_whole',dict(left='prApta',case=2),TP),
    ('2.2.5','measure',dict(left_class='time',meaning='measured_by_time'),TP),
    ('2.2.17','genitive',dict(right_affix='aka',meaning='game'),TP),
    ('2.2.20','upapada',dict(right_class='indeclinable',right_affix='Ramul',case=2),TP),
    ('2.2.21','upapada',dict(right_class='indeclinable',right_affix='Ramul',case=3),TP),
    ('2.2.22','upapada',dict(right_class='indeclinable',right_affix='ktvA',case=3),TP),
    ('2.2.25','external',dict(left_class='near',right_class='numeral',meaning='approximate_count'),BV),
    ('2.2.26','external',dict(left_class='direction',right_class='direction',meaning='intermediate_direction'),BV),
    ('2.2.27','external',dict(identical=True,case=3,meaning='reciprocal_action'),BV)]
    for rid,frame,c,kind in rows:
      with self.subTest(rid=rid):
        f=dict(BASE[frame],connected=True);f.update(c)
        r=compound(frame,f)
        expected=[kind] if rid in ('2.2.17','2.2.20') else sorted([kind,'uncompounded'])
        self.assertEqual(r['value'],expected)
        self.assertIn(rid,[t['rule_id'] for t in r['trace']])
        n=compound(frame,dict(f,connected=False));self.assertFalse(n['trace'])
        W.append(dict(report=r,negative=n))
    for rid,c in [('2.2.10',dict(meaning='selection_from_group')),('2.2.11',dict(right_class='ordinal')),('2.2.12',dict(right_affix='kta',meaning='respect')),('2.2.13',dict(right_affix='kta',meaning='place')),('2.2.14',dict(meaning='object_under_2_3_66')),('2.2.15',dict(right_affix='aka',meaning='genitive_agent')),('2.2.16',dict(right_affix='tfc',meaning='agent_derivative'))]:
      f=dict(BASE['genitive'],connected=True);f.update(c);r=compound('genitive',f);n=compound('genitive',dict(BASE['genitive'],connected=True))
      self.assertEqual(r['value'],['uncompounded']);self.assertEqual([t['rule_id'] for t in r['trace']],[rid]);self.assertIn(TP,n['value'])
      W.append(dict(report=r,negative=n))
    f=dict(BASE['same_reference'],connected=True,left_class='numeral',meaning='collection')
    r=compound('same_reference',f);self.assertEqual(r['value'],['dvigu_tatpurusha','uncompounded']);W.append(dict(report=r,negative=compound('same_reference',dict(f,connected=False))))
    self.assertIsNone(compound('genitive',dict(case=6,connected=True))['value'])
 def test_order_number(self):
    cases=[
    (order,(TP,['putra','rAjan']),dict(upasarjana=1,exception=False),[['rAjan','putra']],'2.2.30'),
    (order,(TP,['danta','rAjan']),dict(exception='rAjadanta'),[['rAjan','danta']],'2.2.31'),
    (order,(D,['hari','rAma']),dict(ghi=0),[['hari','rAma']],'2.2.32'),
    (order,(D,['rAma','indra']),dict(ghi='neither'),[['indra','rAma']],'2.2.33'),
    (order,(D,['rAma','go']),dict(ghi='neither'),[['go','rAma']],'2.2.34'),
    (order,(BV,['putra','mahA']),dict(adjective=1),[['mahA','putra']],'2.2.35'),
    (order,(BV,['agni','Ahita']),dict(nistha=1),[['Ahita','agni']],'2.2.36'),
    (order,(BV,['agni','Ahita']),dict(exception='AhitAgni'),[['agni','Ahita'],['Ahita','agni']],'2.2.37'),
    (order,('karmadharaya',['kaqAra','nara']),{},[['kaqAra','nara'],['nara','kaqAra']],'2.2.38'),
    (compound_gender,(AB,'grAma','Pum'),{},['Napumsaka'],'2.4.18'),
    (compound_gender,(TP,'upajYA','Stri'),dict(sense='first_initiator'),['Napumsaka'],'2.4.21'),
    (compound_gender,(TP,'CAyA','Stri'),dict(sense='mass_of_shade'),['Napumsaka'],'2.4.22'),
    (compound_gender,(TP,'putra','Pum'),dict(exception=False),['Pum'],'2.4.26'),
    (collective,(['pARi','pAda'],),dict(category='body_parts'),['Eka'],'2.4.2'),
    (collective,(['maSaka','makzikA'],),dict(category='small_creatures'),['Eka'],'2.4.8'),
    (collective,(['sarpa','nakula'],),dict(category='permanent_enemies'),['Eka'],'2.4.9'),
    (collective,(['go','aSva'],),dict(category='domestic_animals'),['Eka'],'2.4.11'),
    (collective,(['plakza','nyagroDa'],),dict(category='trees'),['Eka','Dvi'],'2.4.12'),
    (collective,(['SIta','uzRa'],),dict(category='other',opposed=True,substance=False),['Eka','Dvi'],'2.4.13'),
    (collective,(['daDi','payas'],),dict(category='condiments'),['Dvi'],'2.4.14'),
    (collective,(['go','aSva'],),dict(category='domestic_animals',exact_count=True),['Dvi'],'2.4.15'),
    (collective,(['go','aSva'],),dict(category='domestic_animals',approximate=True),['Eka','Dvi'],'2.4.16'),
    (number,('go',),dict(count=1,generic=True),['Eka','Bahu'],'1.2.58'),
    (number,('asmad',),dict(count=2),['Dvi','Bahu'],'1.2.59'),
    (number,('PalgunI',),dict(count=2,nakshatra=True),['Dvi','Bahu'],'1.2.60'),
    (number,('punarvasu',),dict(count=2,nakshatra=True,vedic=True),['Eka','Dvi'],'1.2.61'),
    (number,('viSAKA',),dict(count=2,nakshatra=True,vedic=True),['Eka','Dvi'],'1.2.62'),
    (number,('tizya',),dict(count=3,nakshatra=True,pair=['tizya','punarvasu']),['Dvi'],'1.2.63'),
    (retention,([('rAma','Pum'),('rAma','Pum')],),dict(same_case=True),dict(stem='rAma',gender='Pum',number='Dvi'),'1.2.64'),
    (retention,([('gArgya','elder'),('gArgyAyaRa','junior')],),dict(same_case=True,descent_only=True),dict(stem='gArgya',number='Dvi'),'1.2.65'),
    (retention,([('haMsa','Pum'),('haMsI','Stri')],),dict(same_case=True,only_gender_diff=True),dict(stem='haMsa',gender='Pum',number='Dvi'),'1.2.67'),
    (retention,([('BrAtf','Pum'),('svasf','Stri')],),dict(same_case=True),dict(stem='BrAtf',gender='Pum',number='Dvi'),'1.2.68'),
    (retention,([('pitf','Pum'),('mAtf','Stri')],),dict(same_case=True),dict(stem='pitf',gender='Pum',number='Dvi'),'1.2.70'),
    (retention,([('SvaSura','Pum'),('SvaSrU','Stri')],),dict(same_case=True),dict(stem='SvaSura',gender='Pum',number='Dvi'),'1.2.71'),
    (concord,('aNga','Pum','Bahu'),dict(elision='lup'),dict(gender='Pum',number='Bahu'),'1.2.51'),
    (concord,('aNga','Pum','Bahu'),dict(elision='lup',adjective=True),dict(gender='Pum',number='Bahu'),'1.2.52')]
    for fn,args,kwargs,expected,rid in cases:
      with self.subTest(rid=rid):
        a=fn(*args,**kwargs);self.assertEqual(a['value'],expected);self.assertIn(rid,[x['rule_id'] for x in a['trace']])
        if fn==order:n=order('other',args[1])
        elif fn==compound_gender:n=compound_gender('other',*args[1:])
        elif fn==collective:n=collective(['nara'],category='other')
        elif fn==number:n=number(args[0],count=0)
        elif fn==retention:n=retention(args[0],same_case=False)
        else:n=concord(*args,elision='luk')
        self.assertFalse(n['trace']);W.append(dict(report=a,negative=n))
 def test_meta_accent(self):
    rows=[
    ('genitive_target',dict(case=6,explicit_relation=False,term='ik'),dict(substitute_for='ik'),'1.1.49'),
    ('first_of_following',dict(following='kta',replacement='t'),'tta','1.1.54'),
    ('context_target',dict(words=['i','a'],index=1,case=7),dict(index=0,target='i'),'1.1.66'),
    ('context_target',dict(words=['i','a'],index=0,case=5),dict(index=1,target='a'),'1.1.67'),
    ('substitution_inheritance',dict(original_features=['pada'],phoneme_specific=False,exception=False),['pada'],'1.1.56'),
    ('affix_inheritance',dict(features=['sup'],elision='lopa',anga_operation=True),['sup'],'1.1.62'),
    ('affix_inheritance',dict(features=['sup'],elision='luk',anga_operation=True),[],'1.1.63'),
    ('literal_or_designation',dict(word='go',technical_designation=False),'go','1.1.68'),
    ('ending_scope',dict(word='devadatta',ending='datta'),True,'1.1.72'),
    ('ordered_correspondence',dict(left=['i','u'],right=['y','v']),[['i','y'],['u','v']],'1.3.10'),
    ('conflict',dict(rule_a='1.2.1',rule_b='1.2.2',equal_strength=True,simultaneous=True,other_priority=False),'1.2.2','1.4.2'),
    ('upasarjana',dict(compound=True,case_in_rule=1,fixed_case=False,order_only=False),dict(upasarjana=True,first_position_licensed=True),'1.2.43'),
    ('upasarjana',dict(compound=True,case_in_rule=6,fixed_case=True,order_only=False),dict(upasarjana=True,first_position_licensed=False),'1.2.44'),
    ('feminine_luk',dict(base='kumArI',feminine_affix='I',subordinate=True,taddhita_elision='luk'),'kumAr','1.2.49'),
    ('feminine_luk',dict(base='goRI',feminine_affix='I',subordinate=True,taddhita_elision='luk'),'goRi','1.2.50'),
    ('vowel_duration_scope',dict(form='a',vowel='a',tapar=True),True,'1.1.70'),
    ('vrddha_eastern',dict(stem='oqa',place_name=True,eastern_school=True),'vrddha','1.1.75')]
    for op,f,expected,rid in rows:
      a=metagrammar(op,**f);self.assertEqual(a['value'],expected);self.assertIn(rid,[t['rule_id'] for t in a['trace']])
      n=metagrammar(op);self.assertFalse(n['trace']);W.append(dict(report=a,negative=n))
    for f,expected,rid in [(dict(contour='high',morae=1),'udatta','1.2.29'),(dict(contour='low',morae=1),'anudatta','1.2.30'),(dict(contour='high_then_low',morae=2),dict(label='svarita',initial_high_morae=.5),'1.2.32'),(dict(contour='anudatta',morae=1,vedic=True,preceding='svarita',following='anudatta',continuous=True),'ekasruti','1.2.39'),(dict(contour='anudatta',morae=1,vedic=True,following='udatta',continuous=True),'sannatara','1.2.40')]:
      a=accent(**f);self.assertEqual(a['value'],expected);self.assertIn(rid,[t['rule_id'] for t in a['trace']]);n=accent(**dict(f,morae=0));self.assertFalse(n['trace']);W.append(dict(report=a,negative=n))
    for setting,utterance,orig,kwargs,expected,rid in [
    ('address','deva','udatta',dict(distant=True),['ekasruti'],'1.2.33'),
    ('sacrifice','agni','udatta',{},['ekasruti'],'1.2.34'),
    ('sacrifice','vazaw','udatta',{},['ekasruti','higher'],'1.2.35'),
    ('ordinary_vedic','agni','udatta',dict(vedic=True),['ekasruti','udatta'],'1.2.36'),
    ('subrahmanya','indra','svarita',dict(vedic=True),['udatta'],'1.2.37'),
    ('subrahmanya','deva','svarita',dict(vedic=True),['anudatta'],'1.2.38')]:
      f=dict(setting=setting,utterance=utterance,original_accent=orig,**kwargs);a=recitation(**f);self.assertEqual(a['value'],expected);self.assertIn(rid,[t['rule_id'] for t in a['trace']]);n=recitation(**dict(f,original_accent='unknown'));W.append(dict(report=a,negative=n))
    self.assertFalse(metagrammar('vowel_duration_scope',form='A',vowel='a',tapar=True)['value'])
    self.assertIsNone(metagrammar('conflict',rule_a='1.2.1',rule_b='1.2.2',equal_strength=True,simultaneous=True,other_priority=True)['value'])
 @classmethod
 def tearDownClass(cls):
    if os.getenv('SCL_CERT27_WITNESSES'):
      with open(os.environ['SCL_CERT27_WITNESSES'],'w') as f:json.dump(W,f,indent=2,sort_keys=True)
