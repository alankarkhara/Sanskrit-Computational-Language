import unittest
from rc5.e22 import alternatives,Trie,run
from rc5.e2 import manifest
from rc5.canonical import canonical
from rc5.e2_comparison import messages
class TestE22(unittest.TestCase):
    def test_oracle_in_domain(self):
        for c in manifest(): self.assertIn(canonical(c['expected']),alternatives(c),c['id'])
    def test_no_gold(self):
        for c in manifest(): self.assertEqual(alternatives(c),alternatives(dict(c,expected={'fake':True})))
    def test_controls(self):
        for c in manifest():self.assertEqual(messages(c,'rc5'),messages(c,'json_equivalent_tools'))
    def test_trie(self):
        t=Trie([[1,2],[1,3],[4]],99);self.assertEqual(t.allowed([]),[1,4]);self.assertEqual(t.allowed([1]),[2,3]);self.assertEqual(t.allowed([1,2]),[99]);self.assertRaises(ValueError,t.allowed,[9])
    def test_missing(self):
        r=run(manifest());self.assertEqual(len(r['rows']),700);self.assertTrue(all(x['correct'] is None for x in r['rows']))
    def test_wrong_valid_not_correct(self):
        c=manifest()[0];wrong=next(x for x in alternatives(c) if x!=canonical(c['expected']));r=run([c],lambda m,a:dict(text=wrong,usage={}));self.assertTrue(all(x['outcome']=='wrong_decision' for x in r['rows']))
    def test_invalid(self):
        r=run(manifest()[:1],lambda m,a:dict(text='{}',usage={}));self.assertTrue(all(x['correct'] is False for x in r['rows']))
