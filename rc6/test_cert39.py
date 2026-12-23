"""Native integration tests on explicit phonological facts."""
import os,unittest
@unittest.skipUnless(os.getenv('SCL_NATIVE_BINARY'),'native research binary not configured')
class Cert39(unittest.TestCase):
    def test_native_phonology_bridge(self):
        from rc6.g3_clause import Grammar
        from rc6.native_clause_deriver import NativeClauseDeriver
        g=Grammar.__new__(Grammar);g.d=NativeClauseDeriver(os.environ['SCL_NATIVE_BINARY'])
        a=g.analyze_typed_phonology('pada83',dict(word='dviH',relation='frequency',next_class='velar_or_labial',next_word='karoti'))
        self.assertEqual(a['backend'],'native')
        self.assertEqual(next(x['license']['forms'] for x in a['value'] if x['rule_id']=='8.3.43'),['dviH','dviz'])
        self.assertFalse(a['authorized']);self.assertFalse(a['executed'])
        a=g.analyze_typed_phonology('tadraja',dict(base='paYcAla',affix='aY',sense='descent',historical_lexical_class='janapada_ksatriya'))
        self.assertEqual(a['value'][0]['license']['designation'],'tadraja')
        self.assertEqual(a['trace'][0]['canonical_rule_id'],'4.1.174')
    def test_pending_rule_and_malformed_request(self):
        from rc6.native_clause_deriver import NativeClauseDeriver
        d=NativeClauseDeriver(os.environ['SCL_NATIVE_BINARY'])
        a=d.analyze_typed_phonology('pada83',dict(word='sarpiH',affix='is',first_member=True,next_class='velar_or_labial'))
        self.assertIn('8.3.45',a['pending'])
        self.assertNotIn('8.3.45',[x['rule_id'] for x in a['trace']])
        self.assertEqual(d.analyze_typed_phonology('pada83',dict(rule_id='8.3.45'))['status'],'unsupported_request')
