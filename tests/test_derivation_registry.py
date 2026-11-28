import copy,unittest
from grammar.derivation import derive,verify,registry,validate_registry,DerivationError
class TestDerivationRegistry(unittest.TestCase):
    def test_coverage(self):
        r=registry();self.assertEqual(len(r['rules']),4)
        self.assertEqual(len([x for x in r['rules'] if x['implementation']=='bounded_executable']),2)
    def test_yan_i(self):self.assertEqual(derive('dadhi','atra')['payload']['output'],'dadhyatra')
    def test_yan_u(self):self.assertEqual(derive('madhu','asti')['payload']['output'],'madhvasti')
    def test_savarna_i(self):self.assertEqual(derive('dadhi','indraḥ')['payload']['output'],'dadhīndraḥ')
    def test_savarna_a(self):self.assertEqual(derive('rāma','asti')['payload']['output'],'rāmāsti')
    def test_savarna_u(self):self.assertEqual(derive('madhu','udakam')['payload']['output'],'madhūdakam')
    def test_precedence(self):self.assertEqual(derive('dadhi','indraḥ')['payload']['trace'][0]['sutra'],'6.1.101')
    def test_unsupported_fails(self):
        with self.assertRaises(DerivationError):derive('rāma','phalam')
    def test_verify(self):self.assertTrue(verify(derive('madhu','asti')))
    def test_tamper_output(self):
        c=derive('madhu','asti');c['payload']['output']='BAD';self.assertFalse(verify(c))
    def test_tamper_resigned(self):
        from grammar.derivation import sha
        c=derive('madhu','asti');c['payload']['output']='BAD';c['sha256']=sha(c['payload']);self.assertFalse(verify(c))
    def test_missing_dep(self):
        r=copy.deepcopy(registry());r['rules'][2]['dependencies'].append('NOPE')
        with self.assertRaises(DerivationError):validate_registry(r)
    def test_cycle(self):
        r=copy.deepcopy(registry());r['rules'][0]['dependencies']=['6.1.77']
        with self.assertRaises(DerivationError):validate_registry(r)
    def test_normalization(self):self.assertEqual(derive('dadhi','indraḥ'),derive('dadhi','indraḥ'))
    def test_no_empty(self):
        with self.assertRaises(DerivationError):derive('','asti')
if __name__=='__main__':unittest.main()
