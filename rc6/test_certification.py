import unittest,copy
from rc6.certification import verify_trace,ledger
from rc6.g2_backend import Deriver,BackendUnavailable
from rc6.native_oracle import run
class CertificationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:cls.d=Deriver()
        except BackendUnavailable as e:raise unittest.SkipTest(str(e))
        q=dict(mode="tinanta",root_id="01.0381",prayoga="Kartari",lakara="Lat",purusha="Prathama",vacana="Eka")
        r=cls.d.derive(q);v=r["variants"][0]
        i,s=next((i,s) for i,s in enumerate(v["history"]) if s["canonical_rule_id"])
        cls.c=dict(rule_id=s["canonical_rule_id"],request=q,surface_slp1=v["surface_slp1"],step_index=i,step_result_slp1=s["result_slp1"],variant_id=v["id"],origin="fixture",previous_result_slp1=v["history"][i-1]["result_slp1"] if i else None)
    def test_exact_trace(self):self.assertTrue(verify_trace(self.c,self.d))
    def test_tamper(self):
        for k,val in [("surface_slp1","bogus"),("step_index",-1),("variant_id","x"),("step_result_slp1",["x"]),("previous_result_slp1",["bad"]),("rule_id","8.4.68")]:
            c=copy.deepcopy(self.c);c[k]=val
            if c!=self.c:self.assertFalse(verify_trace(c,self.d),k)
    def test_native_oracle(self):
        x=run();self.assertEqual(len(x),21);self.assertTrue(all(c["pass"] for cases in x.values() for c in cases))
    def test_no_automatic_full_certification(self):
        rows,s=ledger({self.c["rule_id"]:self.c},run(),self.d)
        self.assertEqual(len(rows),3983);self.assertEqual(s["external_verified_replay"],1)
        self.assertEqual(s["full_certified"],0);self.assertEqual(s["release_gate"],"HOLD")
    def test_forged_oracle_rejected(self):
        x=run();x["1.4.14"][0]["pass"]=False
        with self.assertRaises(ValueError):ledger({},x,self.d)
    def test_unknown_witness_rejected(self):
        with self.assertRaises(ValueError):ledger({"9.9.9":self.c},run(),self.d)
if __name__=="__main__":unittest.main()
