import unittest,itertools
from rc6.g3_clause import Grammar,NOUNS,VERBS,MAX_TOKENS
from rc6.g2_backend import BackendUnavailable
class G3Test(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:cls.g=Grammar()
        except BackendUnavailable as e:raise unittest.SkipTest(str(e))
    def parse(self,s,**kw):
        r=self.g.analyze(s,**kw)
        self.assertFalse(r["executed"]);self.assertFalse(r["authorized"]);self.assertFalse(r["world_grounded"])
        return r
    def one(self,s,**kw):
        r=self.parse(s,**kw);self.assertEqual(r["status"],"structural_single",s)
        return r["candidates"][0]["meaning"]
    def test_generated_index_and_replay(self):
        self.assertFalse(self.g.failures)
        self.assertEqual(self.g.stats["requests"],2130)
        r=self.parse("rājā pustakam papāṭha")
        for t in r["lattice"]:
            for a in t["nominals"]+t["predicates"]:
                d=self.g.d.derive(a["request"])
                self.assertEqual(set(a["trace_ids"]),{v["id"] for v in d["variants"] if v["surface_slp1"]==t["normalized_slp1"]})
    def test_word_order_all_permutations(self):
        for xs in itertools.permutations("rāmaḥ pustakam paṭhati".split()):
            m=self.one(" ".join(xs))
            self.assertEqual((m["predicate"],m["roles"]["karta"]["lemma"],m["roles"]["karman"]["lemma"]),("read","rāma","pustaka"))
    def test_lexical_frames(self):
        for s,p in [("rāmaḥ gacchati","go"),("rāmaḥ phalam khādati","eat"),("sītā jalam pibati","drink"),("guruḥ śiṣyam bodhayati","cause_to_understand")]:
            self.assertEqual(self.one(s)["predicate"],p)
    def test_non_action(self):
        for s,p in [("gṛhe pustakam asti","exist"),("guruḥ pustakam jānāti","know")]:
            m=self.one(s);self.assertEqual((m["predicate"],m["predicate_kind"]),(p,"state"))
    def test_tam(self):
        for word,lak in [("papāṭha","Lit"),("apāṭhīt","Lun"),("apaṭhat","Lan"),("paṭhiṣyati","Lrt")]:
            self.assertEqual(self.one("rāmaḥ pustakam "+word)["grammatical_tam"]["lakara"],lak)
    def test_ktavatu_agreement(self):
        self.assertEqual(self.one("rāmaḥ pustakam paṭhitavān")["grammatical_tam"]["category"],"predicative_ktavatu")
        self.assertEqual(self.parse("sītā pustakam paṭhitavān")["status"],"unsupported")
    def test_case_witnesses(self):
        for s,k,lemma in [("rāmaḥ lekhanyā patram likhati","karana","lekhanī"),("rāmaḥ gṛhāt gacchati","apadana","gṛha"),("rāmaḥ pustakam gṛhe paṭhati","adhikarana","gṛha"),("rāmaḥ sītāyai pustakam dadāti","sampradana","sītā"),("rāmaḥ gṛham gacchati","motion_goal","gṛha")]:
            b=self.one(s)["roles"][k];self.assertEqual(b["lemma"],lemma);self.assertTrue(b["case_witness"]["cases"])
    def test_number_negative_and_positive(self):
        self.assertEqual(self.one("rāmau pustakam paṭhataḥ")["roles"]["karta"]["number"],"Dvi")
        self.assertEqual(self.one("bālāḥ pustakam paṭhanti")["roles"]["karta"]["number"],"Bahu")
        self.assertEqual(self.parse("rāmaḥ pustakam paṭhanti")["status"],"unsupported")
    def test_pronoun_not_guessed(self):
        self.assertIn("pronoun_reference:0",self.one("saḥ pustakam paṭhati")["unresolved"])
        self.assertEqual(self.one("saḥ pustakam paṭhati",antecedents={"0":"r"})["roles"]["karta"]["reference"],"r")
    def test_ellipsis_and_passive(self):
        self.assertIn("implicit_speaker_reference",self.one("pustakam paṭhāmi")["unresolved"])
        self.assertEqual(self.one("pustakam paṭhāmi",participants={"speaker":"r"})["roles"]["karta"]["reference"],"r")
        self.assertIn("passive_agent_unspecified",self.one("pustakam paṭhyate")["unresolved"])
        self.assertEqual(self.one("rāmeṇa patram paṭhyate")["roles"]["karta"]["lemma"],"rāma")
    def test_adjective_and_genitive(self):
        self.assertEqual(self.one("rāmaḥ navam pustakam paṭhati")["modifiers"][0]["head_token"],2)
        for s in ("rāmaḥ mama pustakam paṭhati","rāmaḥ sītāyāḥ pustakam paṭhati"):
            r=self.parse(s);self.assertEqual(r["status"],"structural_ambiguous");self.assertEqual(len(r["candidates"]),2)
            self.assertEqual({c["meaning"]["modifiers"][0]["head_token"] for c in r["candidates"]},{0,2})
            self.assertIn("genitive_relation",r["unresolved"])
    def test_morphology_does_not_fix_force(self):
        for s,flag in [("rāmaḥ pustakam paṭhet","speech_act_or_modality"),("kim rāmaḥ pustakam paṭhati","kim_interpretation_and_question_force"),("rāmaḥ sītāyai pustakam preṣayati","send_mode_not_fixed_by_grammar")]:
            self.assertIn(flag,self.one(s)["unresolved"])
    def test_script(self):
        self.assertEqual(self.one("रामः पुस्तकं पठति",encoding="Devanagari")["predicate"],"read")
        self.assertEqual(self.one("rAmaH pustakam paWati",encoding="SLP1")["predicate"],"read")
    def test_connected(self):
        r=self.g.analyze_connected("pustakaṃ rāmo na paṭhati",["pustakam","rāmaḥ","na","paṭhati"])
        self.assertEqual(r["status"],"structural_single");self.assertEqual(r["candidates"][0]["meaning"]["polarity"],"negative")
        self.assertEqual(r["segmentation"]["readings"][0]["replay"],"pustakaṃ rāmo na paṭhati")
    def test_negative_controls(self):
        for s in ("rāmaḥ pustakam paṭhati xyz","rāmaḥ pustakam paṭhati paṭhati","rāmaḥ sītā ca pustakam paṭhataḥ","rāmaḥ paṭhati","pustakam paṭhati"):
            r=self.parse(s);self.assertEqual(r["status"],"unsupported",s);self.assertFalse(r["candidates"])
    def test_bounds(self):
        self.assertEqual(self.parse(" ".join(["rāmaḥ"]*(MAX_TOKENS+1)))["status"],"limit_exceeded")
    def test_extend_nominal_profile(self):
        g=Grammar(nouns=NOUNS+(("deva","Pum","basic","human","noun","Prathama"),))
        self.assertNotEqual(g.profile,self.g.profile)
        self.assertEqual(g.analyze("devaḥ pustakam paṭhati")["status"],"structural_single")
        self.assertEqual(self.parse("devaḥ pustakam paṭhati")["status"],"unsupported")
    def test_explicit_lexical_ambiguity(self):
        g=Grammar(verbs=VERBS+(("01.0381",(),"recite",("karman",),("karana","adhikarana")),))
        r=g.analyze("rāmaḥ pustakam paṭhati");self.assertEqual(r["status"],"structural_ambiguous")
        self.assertEqual({c["meaning"]["predicate"] for c in r["candidates"]},{"read","recite"})
if __name__=="__main__":unittest.main()
