import os,json,unittest
from rc6.panini_modality27 import derive
BASE=dict(sense='ordinary_time',particle='none',time='future',same_agent=False,proximity=False,continuous=False,limit='none',unit='days',explicit_hope=False,speed=False,capacity=False,supposition_verb=False,later_muhurta=False,optative_basis=False,action_failed=False)
class Cert27Modality(unittest.TestCase):
 def test_licenses(self):
    rows=[
    (dict(proximity=True),['ordinary_non_anadyatana','present_time'],[131,135]),
    (dict(sense='hope'),['ordinary','past_time','present_time'],[132]),
    (dict(sense='hope',speed=True),['lfw'],[133]),
    (dict(sense='hope',explicit_hope=True),['liN'],[134]),
    (dict(continuous=True),['exclude_anadyatana'],[135]),
    (dict(limit='near'),['exclude_anadyatana'],[136]),
    (dict(limit='near',unit='other_time_division'),['exclude_anadyatana'],[137]),
    (dict(limit='far'),['exclude_anadyatana','ordinary'],[138]),
    (dict(sense='counterfactual',time='past',optative_basis=True,action_failed=True),['lfN'],[140]),
    (dict(sense='censure',particle='api'),['law'],[142]),
    (dict(sense='censure',particle='kaTam'),['law','liN'],[143]),
    (dict(sense='censure',particle='kim_form'),['liN','lfw'],[144]),
    (dict(sense='disbelief'),['liN','lfw'],[145]),
    (dict(sense='intolerance',particle='kiMkila'),['lfw'],[146]),
    (dict(sense='disbelief',particle='jAtu'),['liN'],[147]),
    (dict(sense='disbelief',particle='yatra'),['liN'],[148]),
    (dict(sense='censure',particle='yacca'),['liN'],[149]),
    (dict(sense='wonder',particle='yatra'),['liN'],[150]),
    (dict(sense='wonder'),['lfw'],[151]),
    (dict(sense='certainty',particle='uta'),['liN'],[152]),
    (dict(sense='stated_wish'),['liN'],[153]),
    (dict(sense='supposition',capacity=True),['liN'],[154]),
    (dict(sense='supposition',capacity=True,supposition_verb=True),['liN','ordinary'],[155]),
    (dict(sense='cause_effect'),['liN','ordinary'],[156]),
    (dict(sense='wish_complement'),['liN','low'],[157]),
    (dict(sense='wish_complement',same_agent=True),['tumun','liN'],[158,159]),
    (dict(sense='wish_verb',time='present'),['liN','law'],[160]),
    (dict(sense='permission'),['low','krtya'],[163]),
    (dict(sense='direction',later_muhurta=True),['low','krtya','liN'],[163,164]),
    (dict(sense='direction',later_muhurta=True,particle='sma'),['low'],[165]),
    (dict(sense='respectful_request',particle='sma'),['low'],[166]),
    (dict(sense='time_to_act',particle='velA'),['tumun'],[167]),
    (dict(sense='time_to_act',particle='yad'),['liN'],[168]),
    (dict(sense='worthiness'),['krtya','tfc','liN'],[169]),
    (dict(sense='indebtedness'),['Rini','krtya'],[170,171]),
    (dict(sense='ability'),['krtya','liN'],[172]),
    (dict(sense='prohibition',particle='mA'),['luN'],[175]),
    (dict(sense='prohibition',particle='mA sma'),['luN','laN'],[175,176])]
    w=[]
    for f,expected,ids in rows:
      with self.subTest(ids=ids):
        args=dict(BASE,**f);a=derive(**args)
        self.assertEqual(a['value'],sorted(expected));self.assertEqual([t['rule_id'] for t in a['trace']],['3.3.'+str(x) for x in ids]);self.assertFalse(a['authorized'])
        n=derive(**dict(args,sense=None));self.assertFalse(n['trace']);w.append(dict(report=a,negative=n))
    self.assertIsNone(derive(**dict(BASE,sense='prohibition',particle='none'))['value'])
    self.assertIsNone(derive(**dict(BASE,sense='stated_wish',particle='kaccit'))['value'])
    self.assertIsNone(derive(**dict(BASE,sense='wonder',particle='yadi'))['value'])
    if os.getenv('SCL_CERT27_MODAL_WITNESSES'):
      with open(os.environ['SCL_CERT27_MODAL_WITNESSES'],'w') as f:json.dump(w,f,indent=2,sort_keys=True)

class Cert27Clause(unittest.TestCase):
 def test_alternatives_and_unresolved(self):
    from rc6.g3_clause import Grammar
    class D:
      def derive(self,req):return dict(status='derived',request=req)
    g=Grammar.__new__(Grammar);g.d=D();g.profile='test'
    call=lambda ctx:g.derive_typed_modality(dict(BASE,**ctx),root_id='01.0001',number='Eka',person='Prathama')
    r=call(dict(sense='disbelief'))
    self.assertEqual(set(b['candidate'] for b in r['branches']),{'liN','lfw'})
    self.assertTrue(r['complete']);self.assertFalse(r['authorized'])
    self.assertEqual({b['derivation']['request']['lakara'] for b in r['branches']},{'VidhiLin','Lrt'})
    from rc6.g2_backend import Deriver
    g.d=Deriver();r=call(dict(sense='disbelief'));self.assertTrue(r['complete'])
    r=call(dict(sense='prohibition',particle='mA'))
    self.assertFalse(r['complete']);self.assertEqual(r['branches'][0]['candidate'],'luN');self.assertIsNone(r['branches'][0]['derivation'])
