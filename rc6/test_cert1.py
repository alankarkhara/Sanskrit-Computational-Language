import json,tempfile,unittest
from pathlib import Path
from rc6.vedic_probe import VedicProbe,PROFILE
from rc6.g2_backend import Deriver,BackendUnavailable
from rc6.panini_source_cert import read_pinned,order,SOURCE_TYPE
class Cert1Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:cls.d=Deriver();cls.v=VedicProbe(cls.d)
        except BackendUnavailable as e:raise unittest.SkipTest(str(e))
        cls.q=dict(root_id="01.0001",lakara="Let",purusha="Prathama",vacana="Eka",prefixes=[])
    def test_vedic_explicit_separation(self):
        r=self.v.derive(self.q);self.assertEqual(r["status"],"derived");self.assertFalse(r["authorized"]);self.assertFalse(r["executed"])
        classic=dict(self.q,mode="tinanta",prayoga="Kartari")
        self.assertEqual(self.d.derive(classic)["status"],"unsupported_request")
    def test_vedic_witness_replay(self):
        v=self.v.derive(self.q)["variants"][0]
        i,s=next((i,x) for i,x in enumerate(v["history"]) if x["canonical_rule_id"])
        c=dict(profile=PROFILE,rule_id=s["canonical_rule_id"],request=self.q,surface_slp1=v["surface_slp1"],variant_id=v["id"],step_index=i,step_result_slp1=s["result_slp1"],previous_result_slp1=v["history"][i-1]["result_slp1"] if i else None)
        self.assertTrue(self.v.verify(c));self.assertFalse(self.v.verify(dict(c,profile="classical")));self.assertFalse(self.v.verify(dict(c,step_index=-1)))
    def test_bad_input(self):
        self.assertEqual(self.v.derive(dict(self.q,prefixes=["xyz"]))["status"],"unsupported")
        self.assertEqual(self.v.derive(dict(self.q,extra="field"))["status"],"unsupported")
    def test_extract_tamper(self):
        with tempfile.TemporaryDirectory() as t:
            (Path(t)/"ashtadhyayi-metadata.jsonl").write_text("{}\n")
            with self.assertRaises(ValueError):read_pinned(t,"ashtadhyayi-metadata.jsonl")
    def test_numeric_order_not_lexical(self):
        self.assertLess(order("1.1.9"),order("1.1.10"))
        self.assertEqual(len(SOURCE_TYPE),5)
if __name__=="__main__":unittest.main()
