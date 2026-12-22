"""Specification-derived diagnostics; not independent philological adjudication."""
import json, os, unittest
from rc6 import panini_taddhita29 as t, panini_recitation29 as r, panini_phonology29 as p
W=[]
def first(c):return {k:v[0] if isinstance(v,tuple) else v for k,v in c.items()}
class Cert29(unittest.TestCase):
 def check(self,fn,rid,f,change,expected=None):
    a=fn(**f); b=fn(**dict(f,**change))
    self.assertIn(rid,[x['rule_id'] for x in a['trace']],(f,a))
    self.assertNotIn(rid,[x['rule_id'] for x in b['trace']],(f,change,b))
    v=next(x['license'] for x in a['value'] if x['rule_id']==rid)
    self.assertTrue(v);self.assertFalse(a['authorized']);self.assertFalse(a['executed']);self.assertFalse(a['exhaustive'])
    if expected is not None:self.assertEqual(v,expected)
    W.append(dict(report=a,negative=b,tested_rule=rid,implementation=fn.__module__,test=self._testMethodName))
 def test_nominal_table(self):
    for rid,c,e in t.TABLE:
      if 'inherit' in e:continue
      f=first(c);k=next((k for k in reversed(f) if k!='construction'),'construction')
      with self.subTest(rid=rid,f=f):self.check(t.derive,rid,f,{k:None},e)
 def test_dup(self):
    for rid,c,e in r.DUP:
      f=dict(word='rAma',**{})|first(c)
      with self.subTest(rid=rid):self.check(r.duplicate,rid,f,{next(iter(c)):None})
    for rid in ['8.1.1','8.1.3','8.1.11']:
      self.check(r.duplicate,rid,dict(word='Sukla',category='quality',relation='kind_or_degree'),dict(relation=None))
 def test_accent(self):
    for rid,c,e in r.ACC:
      f=dict(word='pacati',initial_foot=False)|first(c)
      with self.subTest(rid=rid):self.check(r.accent,rid,f,{list(c)[-1]:None})
    self.check(r.accent,'8.1.18',dict(word='pacati',initial_foot=False,category='finite',after_nonfinite_word=True),dict(after_nonfinite_word=None))
 def test_pluta(self):
    for rid,c,e in r.PLUTA:
      f=dict(word='rAma',target_index=1,sentence_final=True)|first(c)
      with self.subTest(rid=rid):self.check(r.pluta,rid,f,{list(c)[-1]:None})
    self.check(r.pluta,'8.2.82',dict(word='rAma',relation='distant_call',sentence_final=True),dict(sentence_final=False))
 def test_phonology(self):
    words={
      '8.3.1':'vidvas','8.3.9':'rAjAn','8.3.18':'aya','8.3.20':'oya','8.3.21':'aya','8.3.26':'kim','8.3.27':'kim','8.3.44':'sarpiH','8.3.45':'sarpiH','8.3.49':'rAmaH','8.3.50':'rAmaH','8.3.53':'agnEH','8.3.86':'stan','8.3.89':'snAta','8.3.100':'se','8.3.103':'rAmas','8.3.104':'rAmas','8.3.106':'sa','8.3.108':'san','8.3.109':'sah','8.3.116':'stamB','8.3.119':'sa',
      '8.4.3':'nagara','8.4.13':'kAmin','8.4.20':'prAn','8.4.26':'nara','8.4.38':'nara','8.4.57':'daDi',
      '8.2.11':'gomat','8.2.15':'girmat','8.2.16':'rAjanmat','8.2.17':'rAjantara','8.2.47':'SyAta'}
    for domain,rows in [('pada83',p.PHON3),('pada84',p.PHON4),('pada82',p.PHON2)]:
      for rid,c,e in rows:
        f=dict(domain=domain,word=words.get(rid,'Siva'))|first(c)
        with self.subTest(rid=rid):self.check(p.derive,rid,f,{list(c)[-1]:None})
 def test_concrete_and_precedence(self):
    self.check(r.duplicate,'8.1.4',dict(word='nara',relation='distributive'),dict(relation=None),dict(tokens=['nara','nara'],second_designation='amredita',second_accent='anudatta'))
    self.check(r.accent,'8.1.28',dict(word='pacati',category='finite',initial_foot=False,after_nonfinite_word=True),dict(particle='hi'),dict(accent_by_vowel=['anudatta']*3,gati_included=False))
    self.check(r.pluta,'8.2.87',dict(word='om',relation='recitation_start'),dict(relation=None),dict(vowel_index=0,morae=3,accent='udatta'))
    self.check(p.derive,'8.3.43',dict(domain='pada83',word='dviH',relation='frequency',next_class='velar_or_labial',next_word='karoti'),dict(next_class=None),dict(forms=['dviH','dviz'],intermediate=True))
    self.check(p.derive,'8.3.45',dict(domain='pada83',word='sarpiH',affix='is',compound=True,first_member=True,next_class='velar_or_labial'),dict(compound=False),dict(forms=['sarpiz'],intermediate=True))
    self.check(p.derive,'8.4.3',dict(domain='pada84',word='nagara',compound=True,relation='proper_name',first_has_retroflex_trigger=True,first_ends_g=False),dict(first_ends_g=True),dict(forms=['Ragara'],intermediate=True))
    f=dict(construction='feminine',compound='bahuvrihi',ending='an',penultimate_a_elided=True,register='Vedic')
    a=t.derive(**f);self.assertIn('4.1.28',a['blocked']);self.assertNotIn('4.1.28',[x['rule_id'] for x in a['trace']])
class Clause29(unittest.TestCase):
 def bridge(self,constructor):
    g=constructor(nouns=(('rāma','Pum','basic','human','noun','Prathama'),),verbs=(('01.0001',(),'become',(),()),))
    f=dict(construction='taddhita',relation='seen_saman',stem='kali')
    a=g.derive_typed_nominal(f,stem='kali')
    self.assertTrue(a['semantic_constraint_unverified']);self.assertFalse(a['exhaustive']);self.assertFalse(a['authorized'])
    obj=next(x for x in a['branches'] if x['rule_id']=='4.2.8')
    self.assertEqual(obj['status'],'derived',obj)
    self.assertIn('kAleya',[x['surface_slp1'] for x in obj['derivation']['variants']])
    b=g.derive_typed_nominal(f,stem='nara')
    self.assertTrue(all(x['derivation'] is None for x in b['branches']))
    c=g.derive_typed_nominal(dict(f,relation=None),stem='kali')
    self.assertFalse(c['branches']);self.assertIn('4.2.8',c['license']['pending'])
    d=g.license_typed_recitation('accent',word='pacati',category='finite',initial_foot=False,after_nonfinite_word=True,particle='hi')
    self.assertIn('8.1.28',d['blocked']);self.assertFalse(d['authorized'])
 def test_compat_nominal_bridge(self):
    from rc6.g3_clause import Grammar
    self.bridge(Grammar)
 @unittest.skipUnless(os.getenv('SCL_NATIVE_BINARY'),'native research binary not configured')
 def test_native_nominal_bridge(self):
    from rc6.g3_clause import Grammar
    self.bridge(lambda **kw:Grammar.with_native(os.environ['SCL_NATIVE_BINARY'],**kw))
def tearDownModule():
 if os.getenv('CERT29_WITNESSES'):
    with open(os.environ['CERT29_WITNESSES'],'w') as f:json.dump(W,f,ensure_ascii=False,indent=2)
