import json,os,unittest
from rc6 import panini_closure31 as c
W=[]
class Cert31(unittest.TestCase):
 def check(self,rid,f,negative,expected):
    a=c.derive(**f);b=c.derive(**dict(f,**negative))
    v=next(x['license'] for x in a['value'] if x['rule_id']==rid)
    for k,x in expected.items():self.assertEqual(v[k],x)
    self.assertIn(rid,[x['rule_id'] for x in a['trace']])
    self.assertNotIn(rid,[x['rule_id'] for x in b['trace']])
    self.assertFalse(a['authorized']);self.assertFalse(a['executed']);self.assertFalse(a['exhaustive'])
    W.append(dict(tested_rule=rid,report=a,negative=b,implementation=c.__name__,test=self._testMethodName))
 def test_usage(self):
    f=dict(operation='conventional_name',word='paYcAlAH',attested_usage=True,derivational_relation_known=False,historical_relation_present=False)
    self.check('1.2.53',f,dict(attested_usage=False),dict(gender='Pum',number='Bahu',meaning='region'))
    self.check('1.2.54',f,dict(derivational_relation_known=True),dict(apply_lup=False))
    self.check('1.2.55',f,dict(historical_relation_present=True),dict(retains_name=True))
    self.check('1.2.56',dict(operation='usage_meaning',word='rAjapuruza',kind='compound_or_suffix',attested_usage=True),dict(attested_usage=False),dict(meaning=dict(head='puruza',qualified_by='rAjan',relation='associated_with')))
    self.check('1.2.57',dict(operation='usage_meaning',word='adya',kind='time',attested_usage=True),dict(kind='compound'),dict(relative_time='today',absolute_time=None))
    self.check('1.2.57',dict(operation='usage_meaning',word='upasarjana',kind='subordination',attested_usage=True),dict(attested_usage=False),dict(meaning='subordinate'))
 def test_historical(self):
    self.check('2.4.10',dict(operation='historical_dvandva',mode='historical_corpus',annotation='traditional_non_excluded_class',members=['takzan','ayaskAra']),dict(mode='modern_workflow'),dict(surface='takzAyaskAram',number='Eka'))
    self.check('8.2.83',dict(operation='historical_greeting',mode='historical_corpus',annotation='traditional_greeting_eligible',phrase='AyuzmAn Bava devadatta'),dict(annotation=None),dict(morae=3,accent='udatta'))
 def test_affix(self):
    f=dict(operation='affix_precedence',root='kzip',prefix='vi',sense='agent',feminine_scope=False)
    self.check('3.1.94',f,dict(feminine_scope=True),dict(affixes=['Rvul','tfc','ka'],optional_exception=True))
    self.check('3.1.94',f,dict(root='dA'),dict(affixes=['Rvul','tfc','ka']))
    self.check('4.1.174',dict(operation='tadraja_designation',base='paYcAla',affix='aY',license_rule='4.1.168',sense='descent',historical_lexical_class='janapada_ksatriya'),dict(license_rule='4.1.92'),dict(designation='tadraja',surface_stem='pAYcAla'))
 def test_visibility(self):
    self.check('6.4.22',dict(operation='anga_visibility',root='han',suffix='hi',same_anga=True),dict(same_anga=False),dict(surface='jahi',actual_deletes_hi=False,without_visibility_rule_deletes_hi=True))
    self.check('8.2.1',dict(operation='tripadi_visibility',left='asmAv',right='udDara',school='Sakalya',samhita=True),dict(samhita=False),dict(surface='asmA udDara',guna_applies=False))
    self.check('8.2.2',dict(operation='nalopa_visibility',stem='rAjan',suffix='Bis',pada=True,observer='sup'),dict(observer='other'),dict(surface='rAjaBis',affix='Bis',observer_base='rAjan'))
    self.check('8.2.3',dict(operation='mu_visibility',stem='adas',suffix='wA',case='Trtiya',number='Eka'),dict(number='Bahu'),dict(surface='amunA',affix='nA'))
 def test_phonology(self):
    f=dict(operation='name_retroflexion',word='harisena',index=4,proper_name=True)
    self.check('8.3.99',f,dict(proper_name=False),dict(forms=['harizena']))
    self.check('8.3.99',f,dict(word='hargsena'),dict(forms=['harizena']))
    self.check('8.3.99',f,dict(word='harisakTam'),dict(forms=['harizena']))
    self.check('8.3.99',f,dict(word='harasena'),dict(forms=['harizena']))
 def test_bridge(self):
    from rc6.g3_clause import Grammar
    a=Grammar.license_typed_extended_grammar('closure',operation='anga_visibility',root='han',suffix='hi',same_anga=True)
    self.assertEqual(a['value'][0]['license']['surface'],'jahi')
    self.assertFalse(a['authorized'])
def tearDownModule():
    if os.environ.get('CERT31_WITNESSES'):
        with open(os.environ['CERT31_WITNESSES'],'w') as f:json.dump(W,f,indent=2,ensure_ascii=False)
