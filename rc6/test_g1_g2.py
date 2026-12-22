import unittest,tempfile,shutil
from pathlib import Path
from rc6.g1_registry import *
from rc6.g2_backend import Deriver,BackendUnavailable,PIN
from rc6.review import fingerprint
class G1Test(unittest.TestCase):
    def test_textual_crosswalk(self):
        rows=build()
        self.assertEqual(len(rows),3983);self.assertEqual(len({r['canonical_id'] for r in rows}),3983)
        self.assertTrue(all(r["text_slp1"] for r in rows))
        r=next(r for r in rows if r["canonical_id"]=="8.3.119")
        self.assertEqual(r["legacy_sanskrit_library_id"],"8.3.199")
        self.assertEqual(r["text_slp1"],ALIAS_EVIDENCE["legacy_text"])
    def test_no_false_implementation_promotions(self):
        rows=build()
        self.assertEqual(sum(r["native_classification"]!="indexed_only" for r in rows),129)
        self.assertTrue(all(not r["full_rule_certification"] for r in rows))
        self.assertEqual(sum(r["dependency_status"]=="unreviewed" for r in rows),3979)
    def test_byte_pinning_and_tamper(self):
        source_manifest()
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"src";shutil.copytree(DATA,p)
            with (p/"sutrapatha.tsv").open("ab") as f:f.write(b"X")
            with self.assertRaises(ValueError):source_manifest(p)
    def test_root_inventory(self):
        roots=root_inventory();self.assertEqual(len(roots),2259)
        active=[r for r in roots if r['status']=="root_entry"]
        self.assertEqual(len(active),2229)
        self.assertEqual(len({r["gana_code"] for r in active}),10)
        self.assertTrue(all(r["artha_slp1"] for r in active))
    def test_ancillary_inventory(self):
        s=summary(build(),root_inventory())
        self.assertEqual(s["ancillary_rows"],{"dhatupatha-ganasutras.tsv":20,"unadipatha.tsv":748,"linganushasanam.tsv":189,"phit-sutras.tsv":87})
class G2Test(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:cls.d=Deriver()
        except BackendUnavailable as e:raise unittest.SkipTest(str(e))
    def verb(self,root="01.0381",lak="Lat",**kw):
        return dict(mode="tinanta",root_id=root,lakara=lak,prayoga="Kartari",purusha="Prathama",vacana="Eka",**kw)
    def nominal(self,stem="rājan",case="Prathama",n="Eka",**kw):
        return dict(mode="subanta",stem=stem,stem_kind="basic",linga="Pum",vibhakti=case,vacana=n,**kw)
    def forms(self,q):
        r=self.d.derive(q);self.assertEqual(r["status"],"derived",q)
        self.assertFalse(r["authorized"]);self.assertFalse(r["executed"])
        return {v["surface_iast"] for v in r["variants"]}
    def test_imported_engine_and_catalog(self):
        self.assertEqual(len(self.d.roots),2229)
        self.assertEqual(PIN,"0.4.0")
        self.assertEqual(len(self.d.registry),3983)
    def test_verbal_gap_forms(self):
        for q,word in [(self.verb(),"paṭhati"),(self.verb("01.1137"),"gacchati"),(self.verb(lak="Lit"),"papāṭha"),(self.verb(lak="Lun"),"apāṭhīt"),(self.verb("03.0010"),"dadāti")]:
            self.assertIn(word,self.forms(q))
    def test_nominal_pronoun_gap_forms(self):
        for q,word in [(self.nominal(),"rājā"),(self.nominal("tad"),"saḥ"),(self.nominal("asmad","Sasthi"),"mama"),(self.nominal("bāla","Prathama","Bahu"),"bālāḥ")]:
            self.assertIn(word,self.forms(q))
    def test_prefix_and_derivation(self):
        self.assertIn("anugacchati",self.forms(self.verb("01.1137",prefixes=["anu"])))
        self.assertIn("paṭhitavān",self.forms(dict(mode="krdanta_subanta",root_id="01.0381",krt="ktavatu",linga="Pum",vibhakti="Prathama",vacana="Eka")))
        self.assertIn("paṭhitvā",self.forms(dict(mode="krdanta",root_id="01.0381",krt="ktvA")))
        self.assertIn("rāma",self.forms(dict(mode="taddhita",stem="rāma",stem_kind="basic",taddhita="aR")))
    def test_trace_is_external_and_source_linked(self):
        r=self.d.derive(self.verb("01.0001"));q=r["variants"][0]
        self.assertEqual(q["surface_iast"],"bhavati")
        self.assertEqual(q["id"],fingerprint({k:v for k,v in q.items() if k!="id"}))
        self.assertTrue(all(s["source"] for s in q["history"]))
        self.assertIn("3.2.123",{s["canonical_rule_id"] for s in q["history"]})
        self.assertEqual(r["backend"],"vidyut")
    def test_finite_inverse_retains_syncretism(self):
        qs=[self.nominal("hari",case,"Dvi") for case in ("Prathama","Dvitiya","Sambodhana")]
        result=self.d.inverse_finite("harī",qs)
        self.assertEqual(result["status"],"ambiguous")
        self.assertEqual({r["request"]["vibhakti"] for r in result["analyses"]},{"Prathama","Dvitiya","Sambodhana"})
    def test_inverse_does_not_ignore_bad_request(self):
        r=self.d.inverse_finite("paṭhati",[self.verb(),self.verb("01.0933")])
        self.assertEqual(r["status"],"incomplete_request_universe")
        self.assertEqual(r["analyses"],[])
    def test_optional_variants_preserved(self):
        r=self.d.derive(self.verb("03.0010"))
        self.assertIn("dadāti",{v["surface_iast"] for v in r["variants"]})
        self.assertIn("datte",{v["surface_iast"] for v in r["variants"]})
        self.assertEqual(r["status"],"derived")
    def test_fail_closed(self):
        for q in (self.verb("01.0933"),self.verb(lak="Let"),dict(self.verb(),unknown=True),self.nominal("abc!")):
            r=self.d.derive(q);self.assertEqual(r["status"],"unsupported_request");self.assertFalse(r["variants"])
    def test_devanagari_input(self):
        self.assertIn("rājā",self.forms(self.nominal("राजन्",encoding="Devanagari")))
if __name__=="__main__":unittest.main()
