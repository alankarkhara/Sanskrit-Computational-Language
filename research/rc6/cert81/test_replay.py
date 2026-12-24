"""Dependency-free scope, authority and regression tests."""
import copy
import json
import os
from pathlib import Path
import tempfile
import unittest
from replay import A, P, F, request, run, score, frozen, load

def row(lemma="pṛ",person="3",number="2",target="parṣathaḥ",root="",prefix=""):
    return f"1.1.1.1\t1\t{target}\t{target}\t{lemma}\t{root}\t{prefix}\t{person}\t{number}\tx"

class ScopeTests(unittest.TestCase):
    def test_correction(self):
        self.assertEqual(request(A,row())["alternative_cell"],["2","2"])
    def test_no_target_leakage(self):
        self.assertEqual(request(A,row()),request(A,row(target="invented")))
    def test_group(self):
        self.assertIsNone(request(P,row()))
    def test_cell(self):
        self.assertIsNone(request(A,row(person="1")))
    def test_prefix(self):
        self.assertIsNone(request(A,row(prefix="pra")))
    def test_root(self):
        self.assertIsNone(request(A,row(root="pṛ")))
    def test_lemma(self):
        self.assertIsNone(request(A,row(lemma="gam")))
    def test_source_shape(self):
        self.assertIsNone(request(A,"invalid"))
    def test_middle(self):
        self.assertEqual(request(A,row("vac","1","2"))["native_request"]["dhatu_pada"],"Atmanepada")
    def test_perfect_proxy_not_strict(self):
        self.assertEqual(request(F,row("aś","1","3"))["interpretation"],"preformed_historical_stem_inflection_proxy")
    def test_frozen(self):
        with tempfile.TemporaryDirectory() as d:
            a=Path(d)/"a"; b=Path(d)/"b"
            base={"group":A,"source_row":row(),"status":"exact"}
            a.write_text(json.dumps(base)+"\n")
            b.write_text(json.dumps(base)+"\n")
            frozen(a,b)
            b.write_text(json.dumps(dict(base,status="different"))+"\n")
            with self.assertRaises(ValueError): frozen(a,b)

class EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw=load(os.environ["CERT81_RAW"])
        cls.alt=load(os.environ["CERT81_ALT"])
        cls.replay=load(os.environ["CERT81_REPLAY"])
    def test_counts(self):
        result=score(self.raw,self.alt,self.replay)
        self.assertEqual((result["strict_exact"],result["prior_alternate_additional"],
                          result["new_additional_proxy_matches"],result["remaining_without_match"]),(1430,64,25,94))
    def test_no_missing_scope(self):
        data=dict(self.replay); data.pop(next(iter(data)))
        with self.assertRaises(ValueError): score(self.raw,self.alt,data)
    def test_no_authority(self):
        data=copy.deepcopy(self.replay); data[next(iter(data))]["production_authorized"]=True
        with self.assertRaises(ValueError): score(self.raw,self.alt,data)
    def test_no_automatic_adjudication(self):
        data=copy.deepcopy(self.replay); data[next(iter(data))]["independently_adjudicated"]=True
        with self.assertRaises(ValueError): score(self.raw,self.alt,data)
    def test_no_changed_cell(self):
        data=copy.deepcopy(self.replay); data[next(iter(data))]["alternative_cell"]=["1","3"]
        with self.assertRaises(ValueError): score(self.raw,self.alt,data)
    def test_no_forged_match(self):
        data=copy.deepcopy(self.replay); r=data[next(iter(data))]; r["surface_match"]=not r["surface_match"]
        with self.assertRaises(ValueError): score(self.raw,self.alt,data)
    def test_no_forged_outputs(self):
        data=copy.deepcopy(self.replay); data[next(iter(data))]["outputs"].append("fabricated")
        with self.assertRaises(ValueError): score(self.raw,self.alt,data)
    def test_no_native_authority(self):
        data=copy.deepcopy(self.replay); data[next(iter(data))]["native_response"]["authorized"]=True
        with self.assertRaises(ValueError): score(self.raw,self.alt,data)
    def test_native_repeat(self):
        fresh={(r["group"],r["source_row"]):r for r in run(self.raw,os.environ["CERT81_BINARY"])}
        self.assertEqual(fresh,self.replay)

if __name__=="__main__":
    unittest.main()
