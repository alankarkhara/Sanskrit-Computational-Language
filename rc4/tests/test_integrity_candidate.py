import unittest,json,copy
from pathlib import Path
from grammar.panini import analyse_sentence
from grammar.assurance import validate_policies,RuleConflictError,grammar_bundle,verify_bundle
from scl import compile_source

ROOT=Path(__file__).resolve().parents[1]
class AssuranceTests(unittest.TestCase):
 def test_corpus(self):
  corpus=json.loads((ROOT/'grammar/review_corpus.json').read_text(encoding='utf8'))
  for case in corpus['cases']:
   with self.subTest(case=case['id']):
    cert=analyse_sentence(case['tokens'],case['predicate'])
    actual=[{'karaka':a['karaka'],'vibhakti':a['vibhakti']} for token in cert['payload']['tokens'] for a in token['candidates']]
    self.assertEqual(actual,case['expected'])
    self.assertEqual(case['review']['status'],'PENDING_EXTERNAL_SANSKRIT_EXPERT')
 def test_nonconflicting_overrides(self):
  policies=[dict(id='general',predicate='gacchati',role='karma',case='dvitīyā',priority=0,decision=False),dict(id='exception',predicate='gacchati',role='karma',case='dvitīyā',priority=10,decision=True,depends_on=['general'])]
  report=validate_policies(policies);self.assertEqual(len(report['shadowed']),1)
 def test_conflict(self):
  with self.assertRaises(RuleConflictError):validate_policies([dict(id=str(i),predicate='p',role='r',case='c',priority=1,decision=bool(i)) for i in (0,1)])
 def test_dependency_cycle(self):
  with self.assertRaises(RuleConflictError):validate_policies([dict(id='a',predicate='p',role='r',case='c',priority=0,decision=True,depends_on=['b']),dict(id='b',predicate='p',role='r',case='c',priority=0,decision=True,depends_on=['a'])])
 def test_bundle_replay_and_tampering(self):
  source=(ROOT/'examples/namaste.scl').read_text(encoding='utf8')
  compilefn=lambda s:compile_source(s,rewrite_policy='certified')
  b=grammar_bundle(source,compilefn(source),[{'predicate':'paṭhati','tokens':['rāmaḥ','phalam']}])
  self.assertTrue(verify_bundle(source,b,compilefn))
  self.assertFalse(verify_bundle(source+' ',b,compilefn))
  c=copy.deepcopy(b);c['payload']['grammar'][0]['certificate']['payload']['predicate']='dadāti';self.assertFalse(verify_bundle(source,c,compilefn))
  d=copy.deepcopy(b);d['payload']['ir_sha256']='0'*64
  from grammar.panini import digest
  d['sha256']=digest(d['payload']);self.assertFalse(verify_bundle(source,d,compilefn))
 def test_empty_rules(self):self.assertEqual(validate_policies([])['rules'],0)
