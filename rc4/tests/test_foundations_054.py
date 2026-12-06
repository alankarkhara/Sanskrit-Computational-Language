import unittest
from grammar.foundations import pratyahara,it_marker,GrammarScopeError,Rule,select_rule,local_chain,sandhi_extended
class FoundationsTests(unittest.TestCase):
    def test_ac(self):self.assertEqual(pratyahara('ac'),('a','i','u','ṛ','ḷ','e','o','ai','au'))
    def test_ik(self):self.assertEqual(pratyahara('ik'),('i','u','ṛ','ḷ'))
    def test_yan(self):self.assertEqual(pratyahara('yaṇ'),('y','v','r','l'))
    def test_distinct_an(self):self.assertEqual(pratyahara('aṇ'),('a','i','u'))
    def test_unknown(self):
        with self.assertRaises(GrammarScopeError):pratyahara('foo')
    def test_it_hal(self):
        x=it_marker('tip','affix');self.assertEqual(x['residual'],'ti');self.assertEqual([q['sutra'] for q in x['steps']],['1.3.3','1.3.9'])
    def test_it_exception(self):
        with self.assertRaises(GrammarScopeError):it_marker('sat','affix')
    def test_not_any_word(self):
        with self.assertRaises(GrammarScopeError):it_marker('rāmaḥ','surface')
    def test_exception(self):
        rs=[Rule('general','nom','case','A',2),Rule('specific','nom','case','B',1,'general')]
        self.assertEqual(select_rule(rs,{'general','specific'},'nom').id,'specific')
    def test_conflict(self):
        rs=[Rule('a','x','x','A',1),Rule('b','x','x','B',1)]
        with self.assertRaises(GrammarScopeError):select_rule(rs,{'a','b'},'x')
    def test_asiddha_proxy(self):
        rs=[Rule('a','x','x','A',2,invisible_to=('blocked',)),Rule('b','x','x','B',1)]
        self.assertEqual(select_rule(rs,{'a','b'},'x','blocked').id,'b')
    def test_chain(self):
        x=local_chain([('one','ab'),('two','ac')],'aa')
        self.assertEqual([t['before'] for t in x['trace']],['aa','ab'])
    def test_guna_i(self):self.assertEqual(sandhi_extended('rāma','iti')['output'],'rāmeti')
    def test_guna_u(self):self.assertEqual(sandhi_extended('rāma','udakam')['output'],'rāmodakam')
    def test_vrddhi(self):self.assertEqual(sandhi_extended('rāma','eva')['output'],'rāmaiva')
    def test_original(self):self.assertEqual(sandhi_extended('dadhi','indraḥ')['output'],'dadhīndraḥ')
    def test_unsupported(self):
        with self.assertRaises(GrammarScopeError):sandhi_extended('rāma','phalam')
if __name__=='__main__':unittest.main()
