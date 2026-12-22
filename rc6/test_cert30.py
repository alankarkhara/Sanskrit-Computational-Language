"""Developer specification diagnostics, not independent normative certification."""
import json,os,unittest
from rc6 import panini_morph30 as m
W=[]
def first(c):return {k:v[0] if isinstance(v,tuple) else v for k,v in c.items()}
class Cert30(unittest.TestCase):
 def check(self,fn,rid,f,change,expected=None):
    a=fn(**f);b=fn(**dict(f,**change))
    self.assertIn(rid,[x['rule_id'] for x in a['trace']],(f,a))
    self.assertNotIn(rid,[x['rule_id'] for x in b['trace']],(f,change,b))
    v=next(x['license'] for x in a['value'] if x['rule_id']==rid)
    self.assertTrue(v);self.assertFalse(a['authorized']);self.assertFalse(a['executed']);self.assertFalse(a['exhaustive'])
    if expected is not None:self.assertEqual(v,expected)
    W.append(dict(report=a,negative=b,tested_rule=rid,implementation=fn.__module__,test=self._testMethodName))
 def test_morph(self):
    words={
      '6.3.34':'sundarI','6.3.35':'sundarI','6.3.36':'sundarI','6.3.37':'pAcikA','6.3.38':'sundarI','6.3.39':'sundarI','6.3.40':'sundarI','6.3.41':'sundarI','6.3.42':'sundarI','6.3.44':'strI','6.3.45':'viduzI','6.3.61':'nadU','6.3.63':'mAlA','6.3.64':'mAlA','6.3.115':'kfzRa','6.3.119':'kumAra','6.3.121':'agni','6.3.134':'agni','6.3.135':'vada','6.3.136':'uta','6.3.139':'kArIzaganDi','6.4.9':'vazran','6.4.150':'gArgya','6.4.151':'gArgya','6.4.152':'gArgya'}
    for domain,rows in [('compound',m.C3),('anga',m.C4)]:
      for rid,c,e in rows:
        f=dict(domain=domain,word=words.get(rid,'rAma'),masculine_stem='sundara')|first(c)
        with self.subTest(rid=rid,f=f):self.check(m.morph,rid,f,{list(c)[-1]:None})
 def test_sound(self):
    words={'6.1.76':'rAmA','6.1.115':'te','6.1.116':'te','6.1.119':'te','6.1.120':'te','6.1.127':'nadI','6.1.128':'rAmA','6.1.151':'hari'}
    for rid,c,e in m.C1:
      f=dict(word=words.get(rid,'rAma'))|first(c)
      with self.subTest(rid=rid,f=f):self.check(m.sound_change,rid,f,{list(c)[-1]:None})
    self.check(m.sound_change,'6.1.72',dict(word='A',particle='AN',samhitA=True,following_initial='C'),dict(samhitA=False))
    for rid in ('6.1.135','6.1.136'):
      self.check(m.sound_change,rid,dict(word='kf',prefix='sam',relation='coming_together',intervening='aw'),dict(relation=None))
 def test_accent(self):
    for rid,c,e in m.ACC:
      f=dict(word='pacati',suffix_vowel_index=5,target_index=1,it_index=3)|first(c)
      with self.subTest(rid=rid,f=f):self.check(m.accent,rid,f,{list(c)[-1]:None})
 def test_redup(self):
    for rid,w in [('6.1.1','pac'),('6.1.2','awi'),('6.1.3','arci')]:
      self.check(m.reduplicate,rid,dict(word=w,trigger='Lit',already_reduplicated=False),dict(already_reduplicated=True))
 def test_affixes(self):
    from rc6 import panini_affix30 as a
    for rid,c,e in a.ROWS:
      f=first(c)
      with self.subTest(rid=rid,f=f):self.check(a.derive,rid,f,{list(c)[-1]:None})
    f=dict(root='grah',prefix='prati',register='Vedic',base_kind='dhatu')
    for rid in ('3.1.1','3.1.2','3.1.91','3.1.93','3.1.95'):
      self.check(a.derive,rid,f,dict(base_kind=None))
    f=dict(construction='feminine',stem='rAtri',register='Vedic',following_affix_not_jas=True,subordinate=False,base_kind='pratipadika',gender='Stri')
    for rid in ('4.1.1','4.1.3','4.1.14'):self.check(a.derive,rid,f,dict(base_kind=None))
    f=dict(construction='taddhita',stem='SarAva',relation='leftover_in_vessel',base_case='7',base_kind='pratipadika',connected=True,first_semantic_term=True,default_scope_verified=True)
    for rid in ('4.1.76','4.1.82','4.1.83'):self.check(a.derive,rid,f,dict(base_kind=None))
 def test_grammar_bridge(self):
    from rc6.g3_clause import Grammar
    r=Grammar.license_typed_extended_grammar('morphology',domain='compound',word='tri',construction='compound',next_word='daSa',numeral=True,bahuvrihi=False)
    self.assertIn('6.3.48',[x['rule_id'] for x in r['trace']])
    self.assertFalse(r['authorized']);self.assertFalse(r['executed'])
    r=Grammar.license_typed_extended_grammar('morphology',domain='compound',word='tri')
    self.assertNotIn('6.3.48',[x['rule_id'] for x in r['trace']])
 def test_scopes(self):
    from rc6 import panini_affix30 as a
    f=dict(root='kruS',base_kind='dhatu',upapada='uzwra',upapada_role='karta',relation='comparison_agent')
    self.check(a.derive,'3.1.92',f,dict(base_kind=None))
    f=dict(root='han',upapada='mAtf',register='Vedic',time='past')
    self.check(a.derive,'3.2.84',f,dict(time=None))
    f=dict(word='viSva',next_word='mitra',relation='sage',construction='compound',samhitA=True,domain='compound')
    self.check(m.morph,'6.3.114',f,dict(samhitA=False))
    f=dict(word='yu',following_affix='lyap',register='Vedic',base_kind='anga',following_affix_class='ardhadhatuka',domain='anga')
    self.check(m.morph,'6.4.1',f,dict(base_kind=None))
    self.check(m.morph,'6.4.46',f,dict(following_affix_class=None))
    f=dict(word='viMSati',following_affix_marker='q',domain='anga',base_kind='anga',bha=True,following_affix_initial_class='vowel',strong_case=False)
    self.check(m.morph,'6.4.129',f,dict(bha=False))
 def test_residual_operations(self):
    from rc6 import panini_residual30 as r
    for ids,f,change in [
      ('1.4.1',dict(operation='syllable_weight',word='akta'),dict(word='aka')),
      ('1.4.56',dict(operation='particle',word='ca',substance=False),dict(substance=True)),
      ('2.3.62',dict(operation='vedic_case',register='Vedic',role='sampradana'),dict(register='Classical')),
      ('2.4.35',dict(operation='root_replacement',word='han',suffix_class='ardhadhatuka',lakara='Lin',meaning='benedictive'),dict(lakara='Lat')),
      ('3.4.75',dict(operation='unadi_role',word='kfzi',suffix='unadi',role='karman'),dict(role='apadana')),
      ('3.4.77',dict(operation='finite_ending',word='pac',lakara='Lat',pada='Parasmaipada',person='Prathama',number='Eka'),dict(number='Dvi')),
      ('6.1.84 6.1.85 6.1.86',dict(operation='ekadesha',left='a',right='i',samhitA=True,subsequent_operation='tuk'),dict(samhitA=False)),
      ('6.3.1',dict(operation='aluk',word='stokAt',next_word='mukta',compound='tatpurusha',case='Pancami'),dict(case='Sasthi')),
      ('8.1.16 8.1.17',dict(operation='vocative_accent',word='rAma',prior_word='he',word_is_pada=True,prior_is_pada=True,initial_foot=False,category='vocative'),dict(prior_is_pada=False)),
      ('8.2.106',dict(operation='pluta',word='E',duration=3,distance_call=True),dict(distance_call=False)),
      ('8.2.107',dict(operation='pluta',word='e',duration=3,distance_call=False,pragrhya=False),dict(pragrhya=True)),
      ('8.2.108',dict(operation='pluta_junction',word='i',from_pluta=True,samhitA=True,next_initial='a'),dict(samhitA=False)),
      ('8.3.3',dict(operation='ru_nasalization',word='rAmA',ru_follows=True,next_initial='a'),dict(ru_follows=False)),
      ('8.3.8',dict(operation='ru_option',word='tAn',register='Rgveda',next_initial='c',am_follows=True),dict(register='Classical')),
      ('8.3.51',dict(operation='visarga',word='divaH',register='Vedic',case='Pancami',next_word='pari',relation='over'),dict(relation='around')),
      ('8.3.52',dict(operation='visarga',word='divaH',register='Vedic',case='Pancami',next_root='pA',relation='protect'),dict(register='Classical')),
      ('8.3.55 8.3.57',dict(operation='satva',word='agnisu',samhitA=True,locative_plural=True),dict(locative_plural=False)),
      ('8.3.63',dict(operation='satva_augment',word='sunoti',prefix='aBi',augment='aw',samhitA=True),dict(augment=None)),
      ('8.4.46',dict(operation='doubling',word='arka',target_index=2),dict(target_index=1)),
      ('8.4.47',dict(operation='doubling',word='akta',target_index=1),dict(word='aka')),
      ('8.4.66',dict(operation='accent_sequence',accents=['udatta','anudatta']),dict(accents=['anudatta','anudatta'])),
      ('8.4.67',dict(operation='accent_sequence',accents=['udatta','anudatta','udatta'],school='Panini'),dict(school='Gargya')),
    ]:
      for rid in ids.split():
        with self.subTest(rid=rid):self.check(r.derive,rid,f,change)
 def test_interaction(self):
    self.check(m.morph,'6.3.48',dict(domain='compound',word='tri',construction='compound',next_word='daSa',numeral=True,bahuvrihi=False),dict(bahuvrihi=True),dict(forms=['trayas'],intermediate=True))
    self.check(m.morph,'6.3.60',dict(domain='compound',word='udaka',construction='compound',next_word='bindu'),dict(next_word='nara'),dict(forms=['udaka','uda'],intermediate=True))
    self.check(m.sound_change,'6.1.74',dict(word='A',particle='AN',following_initial='C',samhitA=True),dict(samhitA=False),dict(forms=['At'],intermediate=True))
    self.check(m.accent,'6.1.185',dict(word='pacati',affix_marker='t',suffix_vowel_index=5),dict(affix_marker=None),dict(svarita_indices=[5]))
    f=dict(domain='compound',word='pAcikA',masculine_stem='pAcaka',construction='compound',gender='Stri',same_referent=True,later_gender='Stri',homologous_masculine=True,ung=False,later_ordinal=False,later_priyadi=False,penultimate_k=True)
    self.assertIn('6.3.34',m.morph(**f)['blocked'])
    self.assertNotIn('6.3.34',[x['rule_id'] for x in m.morph(**f)['trace']])
def tearDownModule():
 if os.getenv('CERT30_WITNESSES'):
    with open(os.environ['CERT30_WITNESSES'],'w') as f:json.dump(W,f,ensure_ascii=False,indent=2)
