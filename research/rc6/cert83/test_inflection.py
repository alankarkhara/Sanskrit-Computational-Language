"""Independent productive cells and explicit audit non-certification checks."""
import copy,os,unittest
from pathlib import Path
from audit import A,P,F,Request,generate_prefixed,requests,run,summarize,load,meta
from rc6.vedic_inflection83 import prefix_stem
from rc6.vedic_inflection82 import generate

def surfaces(q,prefix=None):
    return {v["surface_slp1"] for v in generate_prefixed(q,prefix)["variants"]}

class ProductionTests(unittest.TestCase):
    def test_weak_middle(self):
        self.assertEqual(surfaces(Request("vid","athematic",3,3,"middle","weak_middle_plural")),{"vidate","vidata"})
    def test_middle_wrong_cell(self):
        self.assertFalse(surfaces(Request("vid","athematic",3,2,"middle","weak_middle_plural")))
    def test_middle_wrong_voice(self):
        self.assertFalse(surfaces(Request("vid","athematic",3,3,"active","weak_middle_plural")))
    def test_perfect_dual_second(self):
        self.assertEqual(surfaces(Request("vid","athematic",2,2,"active","perfect_active_dual")),{"vidaTus","vidaTuH"})
    def test_perfect_dual_third(self):
        self.assertEqual(surfaces(Request("vid","athematic",3,2,"active","perfect_active_dual")),{"vidatus","vidatuH"})
    def test_perfect_dual_orthography(self):
        self.assertEqual(surfaces(Request("vid","athematic",3,2,"active","perfect_active_dual","s")),{"vidatus"})
    def test_perfect_not_plural(self):
        self.assertFalse(surfaces(Request("vid","athematic",3,3,"active","perfect_active_dual")))
    def test_metrical(self):
        self.assertEqual(surfaces(Request("paca","thematic",2,3,"active","metrical_imperative")),{"pacata","pacatA"})
    def test_metrical_wrong_voice(self):
        self.assertFalse(surfaces(Request("paca","thematic",2,3,"middle","metrical_imperative")))
    def test_metrical_precedence(self):
        q=Request("paca","thematic",2,3,"active")
        self.assertEqual(surfaces(q),{r["surface_slp1"] for r in generate(q)["variants"]})
        self.assertNotIn("pacatA",surfaces(q))
    def test_assimilation(self):
        self.assertEqual(prefix_stem("ud","nam")["stem"],"unnam")
    def test_prefix_anusvara(self):
        self.assertEqual(prefix_stem("sam","pac")["stem"],"saMpac")
    def test_prefix_no_anusvara_before_vowel(self):
        self.assertEqual(prefix_stem("sam","i")["stem"],"sami")
    def test_prefix_no_d_assimilation(self):
        self.assertEqual(prefix_stem("ud","gam")["stem"],"udgam")
    def test_prefix_before_inflection(self):
        r=generate_prefixed(Request("paca","thematic",3,1,"active"),"anu")
        self.assertEqual({v["surface_slp1"] for v in r["variants"]},{"anupacAti","anupacAt"})
        self.assertEqual(r["prefix_trace"]["unprefixed_stem"],"paca")
    def test_prefix_unknown(self):
        for p in ("pra","",True,[]):
            with self.subTest(p=p),self.assertRaises(ValueError):prefix_stem(p,"pac")
    def test_length_limit(self):
        with self.assertRaises(ValueError):prefix_stem("anu","a"*64)
    def test_invalid_alphabet(self):
        with self.assertRaises(ValueError):prefix_stem("anu","pāc")
    def test_class_incompatible(self):
        with self.assertRaises(ValueError):surfaces(Request("paca","thematic",3,2,"active","perfect_active_dual"))
    def test_invalid_bool_cell(self):
        with self.assertRaises(ValueError):surfaces(Request("vid","athematic",True,2,"active","perfect_active_dual"))
    def test_invalid_request(self):
        with self.assertRaises(ValueError):generate_prefixed({}, "anu")
    def test_unknown_profile(self):
        with self.assertRaises(ValueError):surfaces(Request("vid","athematic",3,2,"active","unknown"))
    def test_no_authorization(self):
        report=generate_prefixed(Request("vid","athematic",3,2,"active","perfect_active_dual"))
        for k in ["independently_adjudicated","authorized","executed"]:self.assertIs(report[k],False)

class AuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw,cls.alt,cls.proxy,cls.prev=map(load,[os.environ[k] for k in ("CERT83_RAW","CERT83_ALT","CERT83_PROXY","CERT83_PREVIOUS")])
        cls.binary=os.environ["CERT83_BINARY"]
        cls.records=list(run(cls.raw,cls.alt,cls.proxy,cls.prev,cls.binary))
    def score(self,records):
        return summarize(self.raw,self.alt,self.proxy,self.prev,records,self.binary)
    def test_counts(self):
        result=self.score(self.records)
        self.assertEqual([result[k] for k in ("total","strict_exact","prior_diagnostic","new_exact_diagnostic","new_encoding_counterfactual","combined_raw_diagnostic","accounted_including_encoding_counterfactual","remaining_raw_diagnostic","remaining_without_explanation")],[1613,1430,1592,20,1,1612,1613,1,0])
        self.assertFalse(result["release_authorized"])
    def test_scope(self):
        for record in self.records:
            g,row=record["group"],record["source_row"]
            self.assertIn((g,row),self.raw)
            self.assertFalse(record["production_authorized"])
            self.assertFalse(record["independently_adjudicated"])
    def test_provenance_target_independence(self):
        for record in self.records:
            g,row=record["group"],record["source_row"]
            f=row.split("\t");f[3]="UNRELATED"
            self.assertEqual(requests(g,row,self.binary),requests(g,"\t".join(f),self.binary))
    def test_other_root(self):
        r=next(r for r in self.records if r["source_row"].split("\t")[4]=="anuseṣidh")
        f=r["source_row"].split("\t");f[5]="unrelated"
        self.assertEqual(requests(r["group"],"\t".join(f),self.binary),[])
    def test_no_pronoun_elsewhere(self):
        r=next(r for r in self.records if "competing_native_nominal" in r["matching_lanes"])
        f=r["source_row"].split("\t");f[0]="other"
        self.assertEqual(requests(r["group"],"\t".join(f),self.binary),[])
    def test_encoding_not_raw(self):
        r=next(r for r in self.records if r["encoding_counterfactual"])
        self.assertFalse(r["matching_lanes"])
        self.assertIn("\uffb1",r["source_row"])
        self.assertFalse(r["encoding_counterfactual"]["raw_exact"])
        self.assertFalse(r["encoding_counterfactual"]["source_correction_authorized"])
    def test_missing_record(self):
        with self.assertRaises(ValueError):self.score(self.records[:-1])
    def test_duplicate_record(self):
        with self.assertRaises(ValueError):self.score(self.records+[self.records[0]])
    def test_authorization_tamper(self):
        rec=copy.deepcopy(self.records);rec[0]["production_authorized"]=True
        with self.assertRaises(ValueError):self.score(rec)
    def test_match_tamper(self):
        rec=copy.deepcopy(self.records);rec[0]["matching_lanes"]=["invented"]
        with self.assertRaises(ValueError):self.score(rec)
    def test_deterministic_replay(self):
        self.assertEqual(list(run(self.raw,self.alt,self.proxy,self.prev,self.binary)),self.records)
if __name__=="__main__":unittest.main()
