"""CERT26 developer-designed diagnostic witnesses; not independent gold labels."""
import json, os, unittest
from rc6.panini_relations import derive, role_to_cases
from rc6.panini_primitives import derive as primitive

# Fixed expected results and explicitly stipulated context. The context is
# test evidence, not defaults inserted into actual grammar requests.
def k(rel,**c):
    return dict(event_relation=True,relation=rel,**dict(dict(root='pac',event='cook',prefix='',prefixed=False),**c))
def p(particle,sense,**c):
    return dict(particle=particle,sense=sense,verb_prefix=False,**dict(dict(root='pac'),**c))
def v(rel,**c):
    return dict(relation=rel,**dict(dict(expressed=False),**c))
def vr(role,**c):
    return v('verbal_role',role=role,**dict(dict(root='pac',event='cook',register='classical',
        route=False,contempt=False,animate=False,prefix='',lemma='anna',material=True,
        abstract_agent=False,prefixed=False,governor='',offering=False,deity_recipient=False,
        measure='none',frequency_affix=''),**c))
def cause(**c):
    return v('cause',**dict(dict(debt=False,agent=False,quality=False,gender='Pum',governor='',pronoun=False),**c))
def kr(**c):
    return v('krt_dependent',**dict(dict(role='karta',ordinary_krt=True,both_agent_object=False,affix='lyuw',present_sense=False,locative_participle=False,krtya=False),**c))
def particle_case(**c):
    return v('particle_government',**dict(dict(particle_class='karmapravacaniya',particle='anu',sense='sign'),**c))
K=[
(24,k('separation_source',fixed_reference=True),'apadana'),
(25,k('fear_source',event='fear'),'apadana'),
(26,k('unbearable',root='ji',prefix='parA',event='be_weary'),'apadana'),
(27,k('desired_object_prevented',event='prevent'),'apadana'),
(28,k('avoided_observer',event='conceal'),'apadana'),
(29,k('teacher',event='formal_learning'),'apadana'),
(30,k('material_origin',root='jan',event='birth'),'apadana'),
(31,k('origin',root='BU',event='arise'),'apadana'),
(32,k('intended_recipient',event='transfer'),'sampradana'),
(33,k('pleased_experiencer',event='please'),'sampradana'),
(34,k('intended_informee',root='SlAG'),'sampradana'),
(35,k('creditor',root='Df',event='owe'),'sampradana'),
(36,k('desired_object',root='spfha'),'sampradana'),
(37,k('anger_target',event='anger',root='kruD'),'sampradana'),
(38,k('anger_target',event='anger',root='kruD',prefixed=True),'karman'),
(39,k('fortune_subject',root='rAD',event='ask_fortune'),'sampradana'),
(40,k('prior_agent',root='Sru',prefix='prati',event='promise'),'sampradana'),
(41,k('prior_agent',root='gF',prefix='anu',event='encourage'),'sampradana'),
(42,k('principal_means'),'karana'),
(43,k('principal_means',root='div',event='play'),'karana|karman'),
(44,k('principal_means',root='krI',prefix='pari',event='hire'),'karana|sampradana'),
(45,k('substrate'),'adhikarana'),
(46,k('substrate',root='As',prefix='aDi'),'karman'),
(47,k('substrate',root='viS',prefix='aBini'),'karman'),
(48,k('substrate',root='vas',prefix='upa'),'karman'),
(49,k('intended_patient'),'karman'),
(50,k('unintended_patient',similarly_affected=True),'karman'),
(51,k('secondary_patient',other_role_expressed=False),'karman'),
(52,k('causee',causative=True,base_class='motion'),'karman'),
(53,k('causee',causative=True,root='kf',base_class='other_transitive'),'karta|karman'),
(54,k('independent_agent'),'karta'),
(55,k('causer',causative=True),'karta')]
P=[
(84,p('anu','sign'),'karmapravacaniya'),(85,p('anu','instrumental_relation'),'karmapravacaniya'),
(86,p('anu','inferior'),'karmapravacaniya'),(87,p('upa','superior'),'karmapravacaniya'),
(88,p('apa','exclusion'),'karmapravacaniya'),(89,p('A','limit'),'karmapravacaniya'),
(90,p('prati','share'),'karmapravacaniya'),(91,p('aBi','description'),'karmapravacaniya'),
(92,p('prati','exchange'),'karmapravacaniya'),(93,p('pari','expletive'),'karmapravacaniya'),
(94,p('su','respect'),'karmapravacaniya'),(95,p('ati','excess'),'karmapravacaniya'),
(96,p('api','permission'),'karmapravacaniya'),(97,p('aDi','lordship'),'karmapravacaniya'),
(98,p('aDi','make',root='kf'),'gati|karmapravacaniya')]
V=[
(2,vr('karman'),'Dvitiya'),(3,vr('karman',root='hu',register='vedic'),'Dvitiya|Trtiya'),
(4,v('governed',governor='antarA'),'Dvitiya'),
(5,v('extent',measure='time',continuous=True,completion=False),'Dvitiya'),
(6,v('extent',measure='time',continuous=True,completion=True),'Trtiya'),
(7,v('interval',measure='time',between_events=True),'Saptami|Panchami'),
(8,particle_case(),'Dvitiya'),(9,particle_case(particle='upa',sense='superior'),'Saptami'),
(10,particle_case(particle='apa',sense='exclusion'),'Panchami'),
(11,particle_case(particle='prati',sense='exchange'),'Panchami'),
(12,vr('karman',event='physical_motion'),'Dvitiya|Caturthi'),(13,vr('sampradana'),'Caturthi'),
(14,v('omitted_purpose_object',purpose_infinitive_omitted=True),'Caturthi'),
(15,v('purpose_action_noun',infinitival_meaning=True),'Caturthi'),
(16,v('governed',governor='namas'),'Caturthi'),
(17,vr('karman',root='man',contempt=True),'Dvitiya|Caturthi'),
(18,vr('karta'),'Trtiya'),(19,v('accompaniment',governor='saha',principal=False),'Trtiya'),
(20,v('impairment_limb',limb_defective=True),'Trtiya'),(21,v('state_indicator',indicates_state=True),'Trtiya'),
(22,vr('karman',root='jYA',prefix='sam'),'Dvitiya|Trtiya'),(23,cause(),'Trtiya'),
(24,cause(debt=True),'Panchami'),(25,cause(quality=True),'Trtiya|Panchami'),
(26,cause(governor='hetu'),'Sasthi'),(27,cause(governor='hetu',pronoun=True),'Sasthi|Trtiya'),
(28,vr('apadana'),'Panchami'),(29,v('governed',governor='anya'),'Panchami'),
(30,v('directional_government',governor_suffix='atasuc'),'Sasthi'),
(31,v('directional_government',governor_suffix='enap'),'Sasthi|Dvitiya'),
(32,v('governed',governor='vinA'),'Dvitiya|Trtiya|Panchami'),
(33,vr('karana',lemma='stoka',material=False),'Trtiya|Panchami'),
(34,v('distance_reference',governor='dUra'),'Panchami|Sasthi'),
(35,v('distance_expression',lemma='dUra'),'Dvitiya|Trtiya|Panchami|Saptami'),
(36,vr('adhikarana'),'Saptami'),(37,v('absolute_time',another_event=True,disregard=False),'Saptami'),
(38,v('absolute_time',another_event=True,disregard=True),'Saptami|Sasthi'),
(39,v('governed',governor='svAmin'),'Sasthi|Saptami'),(40,v('governed',governor='kuSala',dedicated=True),'Sasthi|Saptami'),
(41,v('selection',member_of_class=True,separate=False),'Sasthi|Saptami'),
(42,v('selection',member_of_class=False,separate=True),'Panchami'),
(43,v('governed',governor='sADu',respect=True,prati_present=False),'Saptami'),
(44,v('governed',governor='utsuka'),'Trtiya|Saptami'),
(45,v('asterism_time',affix_elision='lup'),'Trtiya|Saptami'),
(46,v('nominal_only'),'Prathama'),(47,v('address'),'Sambodhana'),
(51,vr('karana',root='jYA',event='non_cognition'),'Sasthi'),
(52,vr('karman',event='remember'),'Sasthi'),(53,vr('karman',root='kf',event='improve'),'Sasthi'),
(54,vr('karman',root='ruj',event='afflict',abstract_agent=True),'Sasthi'),
(55,vr('karman',root='nAT',event='bless'),'Sasthi'),
(56,vr('karman',root='piz',event='injure'),'Sasthi'),
(57,vr('karman',root='paR',event='stake'),'Sasthi'),
(58,vr('karman',root='div',event='stake'),'Sasthi'),
(59,vr('karman',root='div',event='stake',prefixed=True),'Sasthi|Dvitiya'),
(60,vr('karman',root='div',event='stake',register='brahmana'),'Dvitiya'),
(61,vr('karman',governor='prezya',offering=True,deity_recipient=True),'Sasthi'),
(63,vr('karana',root='yaj',register='vedic'),'Sasthi|Trtiya'),
(64,vr('adhikarana',measure='time',frequency_affix='kftvasuc'),'Sasthi'),
(65,kr(),'Sasthi'),(66,kr(role='karman',both_agent_object=True),'Sasthi'),
(67,kr(ordinary_krt=False,affix='kta',present_sense=True),'Sasthi'),
(68,kr(ordinary_krt=False,affix='kta',locative_participle=True),'Sasthi'),
(71,kr(ordinary_krt=False,affix='tavya',krtya=True),'Trtiya|Sasthi'),
(72,v('comparison',governor='tulya'),'Trtiya|Sasthi'),(73,v('blessing',governor='hita'),'Caturthi|Sasthi')]
Q=[
('grade_class',dict(sound='A'),'vrddhi',['1.1.1']),
('grade_class',dict(sound='e'),'guna',['1.1.2']),
('grade',dict(sound='i',grade='guna'),'e',['1.1.3','1.1.2']),
('cluster',dict(sounds='kt'),'samyoga',['1.1.7']),
('nasality',dict(oral=True,nasal=True),'anunasika',['1.1.8']),
('homorganic',dict(first='k',second='K',place_equal=True,effort_equal=True),True,['1.1.9']),
('optional',dict(operator='vibhasa'),['apply','omit'],['1.1.44']),
('samprasarana',dict(semivowel='v'),'u',['1.1.45']),
('shorten_ec',dict(vowel='E',shortening_licensed=True),'i',['1.1.48']),
('augment',dict(base='gam',augment='a',marker='w'),'agam',['1.1.46']),
('augment',dict(base='gam',augment='n',marker='m'),'ganm',['1.1.47']),
('elision',dict(prior='su',visible='',affix=False,marker=''),'lopa',['1.1.60']),
('elision',dict(prior='su',visible='',affix=True,marker='luk'),'luk',['1.1.60','1.1.61']),
('ti',dict(sounds='rAjan'),'an',['1.1.64']),
('upadha',dict(sounds='gam'),'a',['1.1.65']),
('duration',dict(morae=3),'pluta',['1.2.27']),
('aprikta',dict(affix='s'),'aprikta',['1.2.41']),
('weight',dict(vowel='a',following='t'),'laghu',['1.4.10']),
('weight',dict(vowel='a',following='kt'),'guru',['1.4.11']),
('weight',dict(vowel='A',following='t'),'guru',['1.4.12']),
('affix_index',dict(series='tin',index=4),dict(affix='Tas',person='Madhyama',number='Dvi',designation='vibhakti'),['1.4.101','1.4.102','1.4.104']),
('affix_index',dict(series='sup',index=2),dict(affix='jas',number='Bahu',designation='vibhakti'),['1.4.103','1.4.104']),
('person',dict(same_referent=True,pronoun='yuzmad'),'Madhyama',['1.4.105']),
('person',dict(same_referent=True,pronoun='asmad'),'Uttama',['1.4.107']),
('person',dict(same_referent=True,pronoun='other'),'Prathama',['1.4.108']),
('junction',dict(contact='maximal',pause=False),'samhita',['1.4.109']),
('junction',dict(contact='none',pause=True),'avasana',['1.4.110'])]
WITNESSES=[]
class Cert26(unittest.TestCase):
    def test_relations(self):
        for domain,prefix,rows in [('karaka','1.4.',K),('particle','1.4.',P),('case','2.3.',V)]:
            for n,f,expect in rows:
                with self.subTest(rule=prefix+str(n)):
                    a=derive(domain,f); rid=prefix+str(n)
                    self.assertEqual(set(a['values']),set(expect.split('|')),a)
                    self.assertIn(rid,[t['rule_id'] for t in a['trace']])
                    self.assertFalse(a['authorized']);self.assertFalse(a['executed'])
                    # Each positive witness paired with a scope violation.
                    bad=dict(f)
                    if domain=='karaka':bad['event_relation']=False
                    elif domain=='particle':bad['verb_prefix']=True
                    else:bad['relation']='outside_profile'
                    self.assertNotIn(rid,[t['rule_id'] for t in derive(domain,bad)['trace']])
                    WITNESSES.append(dict(rule_id=rid,report=a,negative=derive(domain,bad)))
    def test_primitives(self):
        for op,f,expect,ids in Q:
            with self.subTest(op=op,premises=f):
                a=primitive(op,**f);self.assertEqual(a['value'],expect)
                self.assertEqual([t['rule_id'] for t in a['trace']],ids)
                self.assertEqual(primitive(op)['trace'],[])
                for rid in ids:WITNESSES.append(dict(rule_id=rid,report=a,negative=primitive(op)))
    def test_uncertainty(self):
        self.assertEqual(derive('karaka',dict(relation='principal_means',event_relation=True))['status'],'needs_evidence')
        self.assertEqual(derive('case',dict(vr('karman'),route=None,event='physical_motion'))['status'],'needs_evidence')
        self.assertEqual(derive('case',dict(vr('karman'),expressed=True))['values'],[])
        self.assertEqual(derive('case',dict(vr('karman'),root='div',event='stake',prefixed=True,register='brahmana'))['values'],['Dvitiya'])
        self.assertEqual(derive('karaka',k('causer',causative=True))['additional_designations'],['hetu'])
        self.assertEqual(set(primitive('optional',operator='vibhasa')['value']),{'apply','omit'})
        self.assertEqual(primitive('homorganic',first='a',second='k',place_equal=True,effort_equal=True)['value'],False)
        with self.assertRaises(ValueError):derive('karaka',dict(k('causer'),causative='false'))
        with self.assertRaises(ValueError):derive('karaka',dict(k('causer'),invented=True))
        context=vr('karman'); context.pop('relation');context.pop('role')
        a=role_to_cases(k('principal_means',root='div',event='play'),context)
        self.assertEqual({x['role']:x['case']['values'] for x in a['branches']},{'karana':['Trtiya'],'karman':['Dvitiya']})
    @classmethod
    def tearDownClass(cls):
        if os.environ.get('SCL_CERT26_WITNESSES'):
            with open(os.environ['SCL_CERT26_WITNESSES'],'w') as f:json.dump(WITNESSES,f,indent=2,sort_keys=True)

@unittest.skipUnless(os.environ.get('SCL_NATIVE_BINARY'),'native research binary not configured')
class Cert26NativeClause(unittest.TestCase):
    def test_native_clause(self):
        from rc6.g3_clause import Grammar
        nouns=(('rāma','Pum','basic','human','noun','Prathama'),)
        verbs=(('01.0001',(),'become',(),()),)
        g=Grammar.with_native(os.environ['SCL_NATIVE_BINARY'],nouns=nouns,verbs=verbs)
        self.assertFalse(g.failures,g.failures)
        self.assertIn('rAmaH',g.nom)
        self.assertIn('Bavati',g.pred)
        a=g.analyze('rAmaH Bavati',encoding='SLP1')
        self.assertTrue(a['candidates'],a)
        self.assertFalse(a['authorized'])
        context=vr('karman');context.pop('relation');context.pop('role')
        a=g.derive_typed_relation(k('principal_means',root='div',event='play'),context,
             stem='rāma',stem_kind='basic',gender='Pum',number='Eka')
        self.assertTrue(a['complete'],a)
        self.assertEqual({x['role']:{v['surface_slp1'] for r in x['realizations'] for v in r['derivation']['variants']} for x in a['branches']},
                         {'karana':{'rAmeRa'},'karman':{'rAmam'}})
        self.assertFalse(a['authorized'])
        self.assertNotEqual(g.profile,Grammar(nouns=nouns,verbs=verbs).profile)
