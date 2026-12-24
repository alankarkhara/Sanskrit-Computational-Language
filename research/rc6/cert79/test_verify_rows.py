import json
import tempfile
import unittest
from pathlib import Path
from verify_rows import verify, candidate_suffix

class GateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.before = Path(self.tmp.name)/"before"
        self.after = Path(self.tmp.name)/"after"
        self.rows = [{"group":"g","source_row":f"{i}\t0\t0\tform\troot",
                      "candidates":["c"],"candidate_scope":"cert73","status":"exact",
                      "exact_candidates":["c/nic=false"],"unique_output_count":1,
                      "new_route_outputs":["form"]} for i in range(1613)]
        self.write(self.before, self.rows)
    def write(self, path, rows):
        path.write_text("\n".join(map(json.dumps,rows)))
    def test_legacy_preserved(self):
        self.write(self.after,self.rows)
        self.assertEqual(verify(self.before,self.after)["after_exact"],1613)
    def test_missing_row(self):
        self.write(self.after,self.rows[:-1])
        with self.assertRaises(ValueError): verify(self.before,self.after)
    def test_duplicate_row(self):
        self.write(self.after,self.rows+[self.rows[0]])
        with self.assertRaises(ValueError): verify(self.before,self.after)
    def test_candidate_change(self):
        self.rows[0]["candidates"]=["different"]
        self.write(self.after,self.rows)
        with self.assertRaises(ValueError): verify(self.before,self.after)
    def test_loss_of_outputs(self):
        self.rows[0]["new_route_outputs"]=["different"]
        self.write(self.after,self.rows)
        with self.assertRaises(ValueError): verify(self.before,self.after)
    def test_exact_regression(self):
        self.rows[0]["status"]="mismatch"
        self.rows[0]["exact_candidates"]=[]
        self.write(self.after,self.rows)
        with self.assertRaises(ValueError): verify(self.before,self.after)
    def test_raw_exact_target_must_be_in_outputs(self):
        self.rows[0]["new_route_outputs"].append("extra")
        self.rows[0]["unique_output_count"]=2
        self.rows[0]["source_row"]=self.rows[0]["source_row"].replace("form", "missing")
        self.write(self.before,self.rows)
        self.write(self.after,self.rows)
        with self.assertRaisesRegex(ValueError, "raw exact flag"): verify(self.before,self.after)
    def test_exact_lexical_scope(self):
        self.assertEqual(len(candidate_suffix("लट्-stem", ["","","","","carkṛṣ","kṛṣ",""])),1)
        self.assertEqual(candidate_suffix("लुङ्-stem", ["","","","","carkṛṣ","kṛṣ",""]),[])
        self.assertEqual(candidate_suffix("लट्-stem", ["","","","","carkṛṣ","kṛṣ","pra"]),[])
    def test_authorized_append(self):
        r=self.rows[0]
        r.update(group="लट्-stem",source_row="0\t0\t0\tform\tcarkṛṣ\tkṛṣ\t")
        self.write(self.before,self.rows)
        r["candidates"] += candidate_suffix(r["group"],r["source_row"].split("\t"))
        self.write(self.after,self.rows)
        self.assertEqual(verify(self.before,self.after)["after_exact"],1613)
        r["candidates"].append("unauthorized")
        self.write(self.after,self.rows)
        with self.assertRaises(ValueError): verify(self.before,self.after)
if __name__ == "__main__": unittest.main()
