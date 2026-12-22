"""CERT38 native licensing and G3 routing; developer-profile diagnostics."""
import os,unittest
@unittest.skipUnless(os.getenv('SCL_NATIVE_BINARY'),'native research binary not configured')
class Cert38(unittest.TestCase):
    def grammar(self):
        from rc6.g3_clause import Grammar
        from rc6.native_clause_deriver import NativeClauseDeriver
        g=Grammar.__new__(Grammar)
        g.d=NativeClauseDeriver(os.environ['SCL_NATIVE_BINARY']);g.profile='test-profile'
        return g
    def test_native_nominal_and_nonfinite_realization(self):
        g=self.grammar()
        a=g.derive_typed_nominal(dict(construction='taddhita',relation='seen_saman',stem='kali'),stem='kali')
        self.assertEqual(a['license']['backend'],'native')
        self.assertTrue(any(t['canonical_rule_id']=='4.2.8' for t in a['license']['trace']))
        self.assertTrue(any(v['surface_slp1']=='kAleya' for b in a['branches'] if b['derivation'] for v in b['derivation']['variants']))
        n=g.derive_typed_nonfinite(dict(relation='complement',governor_sense='able'),root_id='01.0001')
        self.assertEqual(n['license']['backend'],'native')
        self.assertTrue(any(t['canonical_rule_id']=='3.4.65' for t in n['license']['trace']))
        self.assertFalse(n['authorized']);self.assertFalse(n['executed'])
    def test_native_affix_scope_uncertainty(self):
        g=self.grammar()
        f=dict(construction='feminine',compound='bahuvrihi',ending='an',penultimate_a_elided=True)
        a=g.analyze_typed_license('nominal',f)
        self.assertEqual(a['status'],'provisional')
        self.assertIn('4.1.29',a['blocking_pending'])
        self.assertIn('register',a['missing'])
        b=g.analyze_typed_license('nominal',dict(f,register='Vedic'))
        self.assertIn('4.1.28',b['blocked'])
        self.assertNotIn('4.1.28',[x['rule_id'] for x in b['trace']])
        self.assertFalse(b['exhaustive']);self.assertFalse(b['authorized'])
        c=g.analyze_typed_license('predicate',dict(time='future',relation='purpose',denotation='bhava'))
        self.assertIn('3.3.11',[x['rule_id'] for x in c['trace']])
        x=g.analyze_typed_license('affix',dict(rule_id='3.1.1'))
        self.assertEqual(x['status'],'unsupported_request')
