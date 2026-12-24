"""Independent negative gate controls; no native outputs synthesized by the gate."""
import copy
import json
import os
from pathlib import Path
import unittest
from run_gate import HERE, ROOT, evaluate, parse, verify_sources, read

@unittest.skipUnless(os.getenv("CERT76_NATIVE_EVIDENCE"),"fresh CERT76 evidence not configured")
class TestGate(unittest.TestCase):
    def setUp(self):
        d=Path(os.environ["CERT76_NATIVE_EVIDENCE"])
        self.m=read(HERE/"gate-manifest.json")
        self.r=read(HERE.parent/"cert68/reconciliation-register.json")
        self.c=read(HERE.parent/"cert69/adjudication-result.json")
        self.cl=read(d/"cert72-closure.json")
        self.en=parse((d/"enabled.log").read_text())
        self.fo=parse((d/"forced.log").read_text())
        self.p70={r["id"]:r for r in read(d/"cert70-probes.json")["rows"] if r["state"]=="bounded_diagnostic_pass"}
        self.p71={r["id"]:r for r in read(d/"cert71-probes.json")["rows"]}
        self.p72={r["id"]:r for r in read(d/"cert72-probes.json")["rows"]}
    def gate(self): return evaluate(self.m,self.r,self.c,self.cl,self.en,self.fo,self.p70,self.p71,self.p72)
    def test_all_obligations(self):
        result=self.gate()
        self.assertEqual(result["source_scoped_gate_passed"],2291)
        self.assertEqual(result["raw_forced_failed"],47)
        self.assertFalse(result["normative_certification"])
        self.assertFalse(result["release_authorized"])
    def test_frozen_sources(self): verify_sources(ROOT,self.m)
    def test_wrong_hash(self):
        k=next(iter(self.m["frozen_fixture_hashes"]))
        self.m["frozen_fixture_hashes"][k]="0"*64
        with self.assertRaises(ValueError): verify_sources(ROOT,self.m)
    def test_missing_raw_case(self):
        self.fo.pop(next(iter(self.fo)))
        with self.assertRaises(ValueError): self.gate()
    def test_extra_raw_case(self):
        self.fo["new::test"]="ok"
        with self.assertRaises(ValueError): self.gate()
    def test_forced_skip(self):
        self.fo[next(iter(self.fo))]="ignored"
        with self.assertRaises(ValueError): self.gate()
    def test_new_raw_failure(self):
        # Choose a previously ignored, forced-passing test.
        k=next(k for k,v in self.en.items() if v=="ignored" and self.fo[k]=="ok")
        self.fo[k]="FAILED"
        with self.assertRaises(ValueError): self.gate()
    def test_replacement_fails(self):
        k=self.r["rows"][0]["replacement_tests"][0]; self.fo[k]="FAILED"
        with self.assertRaises(ValueError): self.gate()
    def test_recursive_replacement(self):
        self.r["rows"][0]["replacement_tests"]=[self.r["rows"][0]["id"]]
        with self.assertRaises(ValueError): self.gate()
    def test_missing_source(self):
        self.c["rows"][0]["sources"]=[]
        with self.assertRaises(ValueError): self.gate()
    def test_unauthorized_approval(self):
        self.cl["rows"][0]["independent_approval"]=True
        with self.assertRaises(ValueError): self.gate()
    def test_missing_context_probe(self):
        row=next(r for r in self.cl["rows"] if r["cert71"]=="bounded_contextual")
        self.p71.pop(row["case_ids"][0])
        with self.assertRaises(ValueError): self.gate()
    def test_failed_profile_probe(self):
        row=next(r for r in self.cl["rows"] if r.get("cert72_cases"))
        self.p72[row["cert72_cases"][0]]["passed"]=False
        with self.assertRaises(ValueError): self.gate()
if __name__=="__main__": unittest.main()
