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
        self.rows = [{"group":"g","source_row":f"{i}\t0\t0\t0\troot",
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
    def test_exact_lexical_scope(self):
        self.assertEqual(len(candidate_suffix("लट्-stem", ["","","","","āvivās","van","ā"])),1)
        self.assertEqual(candidate_suffix("लुङ्-stem", ["","","","","āvivās","van","ā"]),[])
        self.assertEqual(candidate_suffix("लट्-stem", ["","","","","āvivās","van","pra"]),[])
    def test_authorized_append(self):
        r=self.rows[0]
        r.update(group="लट्-stem",source_row="0\t0\t0\t0\tāvivās\tvan\tā")
        self.write(self.before,self.rows)
        r["candidates"] += candidate_suffix(r["group"],r["source_row"].split("\t"))
        self.write(self.after,self.rows)
        self.assertEqual(verify(self.before,self.after)["after_exact"],1613)
        r["candidates"].append("unauthorized")
        self.write(self.after,self.rows)
        with self.assertRaises(ValueError): verify(self.before,self.after)
if __name__ == "__main__": unittest.main()
