"""CERT37 independent native execution versus prior developer fixtures.
No independent linguistic adjudication is claimed."""
import os, unittest
from rc6.test_cert26 import K,P,V,k,vr
from rc6.panini_relations import derive

@unittest.skipUnless(os.environ.get('SCL_NATIVE_BINARY'),'native research binary not configured')
class Cert37(unittest.TestCase):
    def test_native_python_profile_parity(self):
        from rc6.native_backend import NativeBackend
        from rc6.native_clause_deriver import NativeClauseDeriver
        d=NativeClauseDeriver(os.environ['SCL_NATIVE_BINARY'])
        for domain,rows in [('karaka',K),('particle',P),('case',V)]:
            for n,f,expect in rows:
                with self.subTest(domain=domain,rule=n):
                    old=derive(domain,f)
                    new=d.analyze_typed_relation(domain,f)
                    self.assertEqual(new['values'],sorted(expect.split('|')))
                    for field in ('status','values','missing'):
                        self.assertEqual(old[field],new[field],(field,new))
                    self.assertEqual({t['rule_id'] for t in old['trace']},
                                     {t['canonical_rule_id'] for t in new['trace']})
                    self.assertFalse(new['authorized']);self.assertFalse(new['executed'])
        a=d.analyze_typed_relation('karaka',dict(event_relation=True,relation='principal_means'))
        self.assertEqual(a['status'],'needs_evidence')
        self.assertTrue(a['missing']);self.assertFalse(a['values'])
        bad=d.analyze_typed_relation('karaka',dict(event_relation=True,relation='causee',causative='yes'))
        self.assertEqual(bad['status'],'unsupported_request')
    def test_g3_routes_native_roles_and_cases(self):
        from rc6.g3_clause import Grammar
        # Avoid rebuilding the full lexicon; this entry point does not use it.
        from rc6.native_clause_deriver import NativeClauseDeriver
        g=Grammar.__new__(Grammar)
        g.d=NativeClauseDeriver(os.environ['SCL_NATIVE_BINARY']);g.profile='test-profile'
        a=g.analyze_typed_relation('karaka',k('principal_means',root='div',event='play'))
        self.assertEqual(a['backend'],'native');self.assertEqual(a['status'],'ambiguous')
        context=vr('karman');context.pop('relation');context.pop('role')
        out=g.derive_typed_relation(k('principal_means',root='div',event='play'),context,
                     stem='rāma',stem_kind='basic',gender='Pum',number='Eka')
        self.assertEqual(out['roles']['backend'],'native')
        self.assertTrue(all(b['case']['backend']=='native' for b in out['branches']))
        self.assertEqual({b['role']:{v['surface_slp1'] for r in b['realizations']
                                    for v in r['derivation']['variants']} for b in out['branches']},
                         {'karana':{'rAmeRa'},'karman':{'rAmam'}})
        pending=g.derive_typed_relation(dict(event_relation=True,relation='principal_means'),context,
                     stem='rāma',stem_kind='basic',gender='Pum',number='Eka')
        self.assertEqual(pending['roles']['status'],'needs_evidence')
        self.assertFalse(pending['complete']);self.assertEqual(pending['branches'],[])
        self.assertFalse(out['authorized']);self.assertFalse(out['executed'])
