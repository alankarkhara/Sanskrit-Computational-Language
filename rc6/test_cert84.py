"""Additive release transcript contracts; not a waiver of historical test gates."""
import unittest
from rc6 import release_gates as g
from rc6.test_release_gates import transcript, ci, C, status
from pathlib import Path

def add_suite(text,name,fail=False):
    ids=g.read(g.ADDITIVE)[name]
    extra=''.join(x+' ... '+('FAIL' if fail and i==0 else 'ok')+'\n' for i,x in enumerate(ids))
    extra+=f'Ran {len(ids)} tests in 1s\n'+('FAILED (failures=1)\n' if fail else 'OK\n')
    return text+extra
def job_with(*names):
    run,jobs=ci()
    for n in names:jobs[1]['steps'].append(dict(name=g.ADDITIVE_STEPS[n],status='completed',conclusion='success'))
    return run,jobs

class AdditiveGateTests(unittest.TestCase):
    def test_legacy(self): self.assertEqual(g.parse_ci(transcript())['additive'],{})
    def test_known_additive(self):
        t=add_suite(add_suite(transcript(),'cert71'),'cert72')
        self.assertEqual(set(g.parse_ci(t)['additive']),{'cert71','cert72'})
    def test_extra_failed(self):
        t=add_suite(transcript(),'cert71',True)
        r,j=job_with('cert71');self.assertEqual(status(g.evaluate(C,t,r,j))['RG02'],'failed')
    def test_extra_pass(self):
        t=add_suite(transcript(),'cert71')
        r,j=job_with('cert71');self.assertEqual(status(g.evaluate(C,t,r,j))['RG02'],'passed_machine_checks')
    def test_missing_suite(self):
        r,j=job_with('cert71');self.assertEqual(status(g.evaluate(C,transcript(),r,j))['RG02'],'invalid_evidence')
    def test_unreported_suite(self):
        r,j=job_with();self.assertEqual(status(g.evaluate(C,add_suite(transcript(),'cert71'),r,j))['RG02'],'invalid_evidence')
    def test_duplicate(self):
        with self.assertRaises(ValueError):g.parse_ci(add_suite(add_suite(transcript(),'cert71'),'cert71'))
    def test_order(self):
        with self.assertRaises(ValueError):g.parse_ci(add_suite(add_suite(transcript(),'cert72'),'cert71'))
    def test_unknown_identity(self):
        t=add_suite(transcript(),'cert71').replace(g.read(g.ADDITIVE)['cert71'][0],'test_new (Unknown.test_new)')
        with self.assertRaises(ValueError):g.parse_ci(t)
    def test_historical_ignore_limit(self):
        t=transcript().replace('2133 passed; 0 failed; 78 ignored','2210 passed; 0 failed; 81 ignored')
        r,j=job_with();self.assertEqual(status(g.evaluate(C,t,r,j))['RG02'],'failed')
    def test_forced_not_waived(self):
        r,j=job_with('cert71');self.assertEqual(status(g.evaluate(C,add_suite(transcript(),'cert71'),r,j))['RG03'],'failed')
    def test_all_declared_suites(self):
        t=transcript()
        names=list(g.read(g.ADDITIVE))
        for n in names:t=add_suite(t,n)
        r,j=job_with(*names);self.assertEqual(status(g.evaluate(C,t,r,j))['RG02'],'passed_machine_checks')
if __name__=='__main__':unittest.main()
