import unittest
from reconcile93 import plan,read,HERE
class Test93(unittest.TestCase):
    def test_all_residual_identities_bound(self):
        p,inv=plan()
        self.assertEqual(len(inv),183)
        self.assertEqual((len(p['requests']),len(p['native_alternates'])),(333,70))
    def test_original_empty_roots_retained(self):
        b=read(HERE.parent/'cert92/fixture-plans.json')['blocked']
        self.assertEqual(len(b),5)
        self.assertTrue(all('""' in r['source_tokens'] and 'request' not in r for r in b))
    def test_counterfactual_not_strict(self):
        p,_=plan()
        q=[r for r in p['requests'] if r.get('counterfactual')]
        self.assertEqual(len(q),1)
        self.assertFalse(q[0]['counterfactual']['raw_exact'])
        self.assertFalse(q[0]['counterfactual']['source_correction_authorized'])
    def test_no_expected_surface_in_request(self):
        p,_=plan()
        for r in p['requests']:
            self.assertFalse(set(r['request'])&{'expected','target','source_row'})
            self.assertFalse(set(r['request'].get('frame',{}))&{'expected','target','source_row','expected_surface'})
