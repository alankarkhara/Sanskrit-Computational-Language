import unittest
from grammar.panini import *
class GrammarStableTests(unittest.TestCase):
 def test_registry(self):self.assertTrue(validate_registry());self.assertEqual(REGISTRY['AST-1.4.42']['defines'],'karaṇa')
 def test_dependency_cycle(self):
  with self.assertRaises(GrammarIntegrityError):validate_registry({'A':{'depends_on':['B']},'B':{'depends_on':['A']}})
 def test_missing_dependency(self):
  with self.assertRaises(GrammarIntegrityError):validate_registry({'A':{'depends_on':['X']}})
 def test_sentence(self):
  c=analyse_sentence(['rāmaḥ','phalam'],'paṭhati');self.assertEqual([r['candidates'][0]['karaka'] for r in c['payload']['tokens']],['kartā','karma']);self.assertTrue(verify_certificate(c))
 def test_ambiguity(self):
  c=analyse_sentence(['rāmābhyām'],'dadāti');self.assertEqual(len(c['payload']['tokens'][0]['candidates']),1)
 def test_exception(self):
  c=analyse_sentence(['grāmam'],'gacchati') if False else analyse_sentence(['rāmam'],'gacchati')
  self.assertEqual(c['payload']['tokens'][0]['candidates'][0]['rules'][-2],'CTX-AMBIG-01')
 def test_tamper_hash(self):
  c=analyse_sentence(['rāmaḥ'],'paṭhati');c['payload']['tokens'][0]['candidates'][0]['karaka']='karma';self.assertFalse(verify_certificate(c))
 def test_replay_not_just_hash(self):
  c=analyse_sentence(['rāmaḥ'],'paṭhati');c['payload']['tokens'][0]['candidates'][0]['karaka']='karma';c['sha256']=digest(c['payload']);self.assertFalse(verify_certificate(c))
 def test_conflict(self):
  with self.assertRaises(GrammarIntegrityError):audit_precedence([{'rule':'CTX-FRAME-01','specificity':1,'result':1},{'rule':'CTX-LICENSE-01','specificity':1,'result':2}])
 def test_precedence(self):
  p=audit_precedence([{'rule':'CTX-FRAME-01','specificity':0,'result':1},{'rule':'CTX-EXCEPTION-01','specificity':1,'result':2}]);self.assertEqual(p['result'],2)
 def test_case_not_role(self):
  c=analyse_sentence(['rāmābhyām'],'karoti');self.assertEqual(c['payload']['tokens'][0]['candidates'][0]['karaka'],'karaṇa')
 def test_unknown(self):
  with self.assertRaises(ContextError):analyse_sentence(['rāmaḥ'],'unknown')
if __name__=='__main__':unittest.main()
