"""Native vakya request boundary and compatibility tests (no execution)."""
import os, unittest
from rc6.native_backend import NativeBackend

@unittest.skipUnless(os.environ.get('SCL_NATIVE_BINARY'), 'native research binary not configured')
class Cert36NativeSentence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.native = NativeBackend(os.environ['SCL_NATIVE_BINARY'])
    def request(self, context, words, **kwargs):
        r = self.native.derive(dict(mode='vakya', scl_context=context, words=words, **kwargs))
        self.assertIs(r['authorized'], False)
        self.assertIs(r['executed'], False)
        return r
    def test_optional_exclusion(self):
        r = self.request('exclusion', ['pari'])
        self.assertEqual(r['status'], 'derived')
        self.assertEqual({v['surface_slp1'] for v in r['variants']}, {'paripari','pari'})
        self.assertTrue(any(s['canonical_rule_id']=='8.1.5' for v in r['variants'] for s in v['history']))
    def test_nonmatching_context(self):
        r = self.request('proximity', ['pari'])
        self.assertEqual(r['status'], 'unsupported_request')
        self.assertEqual(r['variants'], [])
    def test_vedic_gate(self):
        self.assertEqual(self.request('vedic_meter_fill',['pra'])['status'],'unsupported_request')
    def test_recitation_variants(self):
        r = self.request('recitation_gemination', ['arka'])
        self.assertEqual(r['status'], 'derived')
        self.assertEqual({v['surface_slp1'] for v in r['variants']}, {'arka','arkka'})
    def test_default_sandhi_unchanged(self):
        r = self.native.derive(dict(mode='sandhi',words=['rAma','iti']))
        self.assertEqual({v['surface_slp1'] for v in r['variants']},{'rAmeti'})
    def test_unscoped_words_rejected(self):
        r = self.native.derive(dict(mode='vakya',words=['pari']))
        self.assertEqual(r['status'],'unsupported_request')
    def test_typed_repeated_action(self):
        r = self.native.derive(dict(mode='vakya',scl_context='frequent_action',
            expression=r'(vAkya (:tiN (:DAtu (qupa\\ca~^z BvAdi)) (Lat kartari praTama eka)) (:sup (:prAtipadika odana) puM dvitIyA eka))'))
        self.assertEqual(r['status'],'derived')
        self.assertTrue(any(s['canonical_rule_id']=='8.1.4' for v in r['variants'] for s in v['history']))
        self.assertIs(r['authorized'],False)
