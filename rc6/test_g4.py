import unittest
from rc6.g4_ground import analyze
from rc6.g3_clause import Grammar
from rc6.g2_backend import BackendUnavailable
def e(id,kind,alias,members=None):return dict(id=id,kind=kind,aliases=[alias],provenance="fictional:"+id,members=members or [])
C=[e("r","person","rāma"),e("s","person","sītā"),e("book","document","pustaka"),e("fruit","food","phala"),e("r2","person","rāma-two"),e("group","person","rāma",["r","r2"])]
class G4Test(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:cls.g=Grammar()
        except BackendUnavailable as ex:raise unittest.SkipTest(str(ex))
    def analyze(self,s,cat=C,**kw):
        r=analyze(s,cat,session="test",snapshot="fixture",grammar=self.g,**kw)
        self.assertFalse(r["authorized"]);self.assertFalse(r["executed"]);self.assertFalse(r["truth_verified"])
        return r
    def test_grounded(self):
        r=self.analyze("rāmaḥ sītāyai pustakam dadāti")
        self.assertEqual(r["status"],"grounded_single")
        self.assertEqual({k:v["id"] for k,v in r["candidates"][0]["meaning"]["entity_roles"].items()},{"karta":"r","karman":"book","sampradana":"s"})
    def test_type_and_alias_ambiguity(self):
        r=self.analyze("rāmaḥ pustakam paṭhati",C+[e("book2","document","pustaka"),e("wrong","location","pustaka")])
        self.assertEqual(r["status"],"needs_confirmation");self.assertEqual(len(r["candidates"]),2)
    def test_missing_does_not_erase(self):
        r=self.analyze("rāmaḥ pustakam paṭhati",[x for x in C if x["id"]!="book"])
        self.assertEqual(r["status"],"needs_evidence");self.assertEqual(len(r["candidates"]),1)
        self.assertIn("role:karman",r["candidates"][0]["meaning"]["unresolved"])
    def test_pronoun(self):
        self.assertEqual(self.analyze("saḥ pustakam paṭhati")["status"],"needs_evidence")
        self.assertEqual(self.analyze("saḥ pustakam paṭhati",antecedents={"0":"r"})["status"],"grounded_single")
        self.assertEqual(self.analyze("saḥ pustakam paṭhati",antecedents={"0":"unknown-id"})["status"],"needs_evidence")
    def test_speaker(self):
        self.assertEqual(self.analyze("pustakam paṭhāmi",participants={"speaker":"r"})["status"],"grounded_single")
    def test_group(self):
        r=self.analyze("rāmau pustakam paṭhataḥ")
        self.assertEqual(r["status"],"grounded_single");self.assertEqual(r["candidates"][0]["meaning"]["entity_roles"]["karta"]["id"],"group")
        self.assertEqual(self.analyze("rāmau pustakam paṭhataḥ",C[:-1])["status"],"needs_evidence")
    def test_genitive_ambiguity_not_dropped(self):
        r=self.analyze("rāmaḥ sītāyāḥ pustakam paṭhati")
        self.assertEqual(r["status"],"needs_evidence");self.assertEqual(len(r["candidates"]),2)
        self.assertTrue(all("genitive_relation" in c["meaning"]["unresolved"] for c in r["candidates"]))
    def test_send_and_modality(self):
        for s in ["rāmaḥ pustakam paṭhet","rāmaḥ sītāyai pustakam preṣayati","pustakam paṭhyate"]:
            self.assertEqual(self.analyze(s)["status"],"needs_evidence")
    def test_invalid_group(self):
        self.assertEqual(self.analyze("rāmau pustakam paṭhataḥ",C[:-1]+[e("group","person","rāma",["r","book"])])["status"],"unsupported")
    def test_non_document_patient(self):
        self.assertEqual(self.analyze("rāmaḥ phalam khādati")["status"],"grounded_single")
    def test_structural_rejection(self):
        self.assertEqual(self.analyze("rāmaḥ pustakam paṭhanti")["status"],"unsupported")
if __name__=="__main__":unittest.main()
