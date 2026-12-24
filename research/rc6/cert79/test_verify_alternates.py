import json, tempfile, unittest
from pathlib import Path
from verify_alternates import verify, scope

class TestAlternates(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.raw=Path(self.tmp.name)/"raw"
        self.alt=Path(self.tmp.name)/"alt"
        self.key=("लिट्-stem","1\t1\tx\tpīpayat\tpyā\t\t\t3\t1\tperfect")
        reason, lakara, stem=scope(self.key)
        self.row={"group":self.key[0],"source_row":self.key[1],"source_reason":reason,
                  "alternative_lakara":lakara,"alternative_stem":stem,"outputs":["pIpayat"],
                  "exact_candidates":["c"],"independently_adjudicated":False,"production_authorized":False}
        self.raw.write_text(json.dumps({"group":self.key[0],"source_row":self.key[1],"status":"mismatch"})+"\n")
    def check(self):
        self.alt.write_text(json.dumps(self.row)+"\n")
        return verify(self.raw,self.alt)
    def test_preserves_raw_result(self):
        r=self.check()
        self.assertEqual(r["additional_surface_matches"],1)
        self.assertEqual(r["raw_exact_unchanged"],0)
    def test_unauthorized_certainty(self):
        self.row["independently_adjudicated"]=True
        with self.assertRaises(ValueError): self.check()
    def test_unauthorized_execution(self):
        self.row["production_authorized"]=True
        with self.assertRaises(ValueError): self.check()
    def test_source_mismatch(self):
        self.row["alternative_lakara"]="Lit"
        with self.assertRaises(ValueError): self.check()
    def test_empty_output(self):
        self.row["outputs"]=[]
        with self.assertRaises(ValueError): self.check()
    def test_false_exact_claim(self):
        self.row["outputs"]=["not_the_target"]
        with self.assertRaises(ValueError): self.check()
    def test_missing_row(self):
        self.alt.write_text("")
        with self.assertRaises(ValueError): verify(self.raw,self.alt)
    def test_no_double_count(self):
        self.raw.write_text(json.dumps({"group":self.key[0],"source_row":self.key[1],"status":"exact"})+"\n")
        r=self.check()
        self.assertEqual(r["additional_surface_matches"],0)
        self.assertEqual(r["raw_exact_unchanged"],1)
