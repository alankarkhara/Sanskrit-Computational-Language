import unittest
from copy import deepcopy
from rc5.e433_certification_intake import *
class Tests(unittest.TestCase):
    def setUp(self):
        self.c=dict(id='new',category='grammar',source='fixture only',context={},author_group='a',template_group='t',origin='ai',consent_ref=None,reference={'private':True},answers={'q':'private'})
        self.s=dict(seed=1,question_budget=2,token_budget=1000,model_revision='fixture',adapter_hashes={a:'a'*64 for a in ARMS},rubric_hash='b'*64)
    def test_blinding_and_denominator(self):
        f=freeze([self.c],self.s,[]);p,r=packets(f);self.assertEqual(len(p),4);self.assertEqual(len(r),4);self.assertTrue(all('reference' not in q and 'answers' not in q and 'arm' not in q for q in p));self.assertEqual([x['status'] for x in coverage(f,[])],['missing']*4)
    def test_exclusions_and_integrity(self):
        with self.assertRaises(ValueError):freeze([self.c],self.s,[digest(self.c['source'])])
        f=freeze([self.c],self.s,[]);f['body']['cases'][0]['source']='changed'
        with self.assertRaises(ValueError):packets(f)
    def test_duplicate_and_human_consent(self):
        with self.assertRaises(ValueError):freeze([self.c,self.c],self.s,[])
        c=deepcopy(self.c);c['origin']='human'
        with self.assertRaises(ValueError):freeze([c],self.s,[])
