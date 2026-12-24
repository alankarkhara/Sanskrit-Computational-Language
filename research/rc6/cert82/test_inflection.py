"""Independent unit cases plus corpus diagnostic and integrity checks."""
import copy,os,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from rc6.vedic_inflection82 import Request,generate,segment_native,generate_nonfinite
from audit import A,P,F,candidate_requests,summarize,run,load

def surfaces(q):return {r["surface_slp1"] for r in generate(q)["variants"]}
def row(lemma="vad",person=3,number=2,target="vadāthaḥ",root="",prefix=""):
    return f"1.1.1.1\t1\t{target}\t{target}\t{lemma}\t{root}\t{prefix}\t{person}\t{number}\tx"

class ParadigmTests(unittest.TestCase):
    def test_18_cells_productive(self):
        # Independently specified paradigms for a new lexical base, not a
        # target row in the residual set.
        expected={
            "active":[["pacAni","pacA"],["pacAva"],["pacAma"],
                      ["pacAsi","pacAs","pacAH"],["pacATas","pacATaH"],["pacATa"],
                      ["pacAti","pacAt"],["pacAtas","pacAtaH"],["pacAn"]],
            "middle":[["pacE"],["pacAvahE","pacAvahe"],["pacAmahE","pacAmahe"],
                      ["pacAse","pacAsE"],["pacETe"],["pacADve","pacADvE"],
                      ["pacAte","pacAtE"],["pacEte"],["pacAnte","pacAnta","pacAntE"]],
        }
        for voice,paradigm in expected.items():
            for i,forms in enumerate(paradigm):
                with self.subTest(voice=voice,person=i//3+1,number=i%3+1):
                    self.assertEqual(surfaces(Request("paca","thematic",i//3+1,i%3+1,voice)),set(forms))
    def test_athematic_short(self):
        self.assertEqual(surfaces(Request("doh","athematic",3,1,"active")),{"dohati","dohat"})
    def test_thematic_precedence(self):
        self.assertNotIn("pacati",surfaces(Request("paca","thematic",3,1,"active")))
    def test_long_a_join(self):
        self.assertIn("gAni",surfaces(Request("gA","root_vowel",1,1,"active")))
    def test_middle_dual(self):
        self.assertIn("DETe",surfaces(Request("DA","root_vowel",2,2,"middle","root_primary_dual")))
    def test_visarga_policy(self):
        self.assertEqual(surfaces(Request("pac","athematic",2,2,"active",terminal_s="visarga")),{"pacaTaH"})
    def test_s_policy(self):
        self.assertEqual(surfaces(Request("pac","athematic",2,2,"active",terminal_s="s")),{"pacaTas"})
    def test_metrical_optin(self):
        q=Request("paca","thematic",1,3,"active")
        self.assertNotIn("pacAmA",surfaces(q))
        self.assertIn("pacAmA",surfaces(Request("paca","thematic",1,3,"active","metrical_subjunctive")))
    def test_no_metrical_for_middle(self):
        self.assertNotIn("pacAmA",surfaces(Request("paca","thematic",1,3,"middle","metrical_subjunctive")))
    def test_optative_distinct(self):
        self.assertEqual(surfaces(Request("s","athematic",1,3,"middle","root_optative_middle")),{"sImahi"})
        self.assertNotIn("sImahi",surfaces(Request("s","athematic",1,3,"middle")))
    def test_si_source_scope(self):
        self.assertEqual(surfaces(Request("ho","athematic",2,1,"active","si_imperative")),{"hozi"})
        with self.assertRaises(ValueError):generate(Request("go","athematic",2,1,"active","si_imperative"))
    def test_si_wrong_cell(self):
        self.assertFalse(surfaces(Request("ho","athematic",3,1,"active","si_imperative")))
    def test_nonfinite_has_no_cell(self):
        r=generate_nonfinite("dfkz","infinitive_ase")
        self.assertIsNone(r["variants"][0]["cell"])
        self.assertEqual(r["variants"][0]["surface_slp1"],"dfkzase")
    def test_prefixed_infinitive(self):
        self.assertEqual(generate_nonfinite("saMBuj","infinitive_am")["variants"][0]["surface_slp1"],"saMBujam")
    def test_nonfinite_unknown_suffix(self):
        with self.assertRaises(ValueError):generate_nonfinite("dfkz","imperative")
    def test_participle(self):
        self.assertEqual(generate_nonfinite("sakz","active_participle_at")["variants"][0]["surface_slp1"],"sakzat")
    def test_unknown_voice(self):
        with self.assertRaises(ValueError):generate(Request("paca","thematic",1,1,"unknown"))
    def test_unknown_profile(self):
        with self.assertRaises(ValueError):generate(Request("paca","thematic",1,1,"active","unknown"))
    def test_bad_stem(self):
        with self.assertRaises(ValueError):generate(Request("paca!","thematic",1,1,"active"))
    def test_wrong_class(self):
        with self.assertRaises(ValueError):generate(Request("pac","thematic",1,1,"active"))
    def test_class_mood_conflict(self):
        with self.assertRaises(ValueError):generate(Request("paca","thematic",2,2,"active","root_primary_dual"))
    def test_boolean_not_person(self):
        with self.assertRaises(ValueError):generate(Request("paca","thematic",True,1,"active"))
    def test_no_unknown_cell(self):
        with self.assertRaises(ValueError):generate(Request("paca","thematic",4,1,"active"))
    def test_native_roundtrip(self):
        self.assertIn(("vada","thematic","active"),segment_native("vadAtaH",3,2))
        for st,k,v in segment_native("vadAtaH",3,2):
            self.assertIn("vadAtaH",surfaces(Request(st,k,3,2,v)))
    def test_no_bad_segmentation(self):
        self.assertEqual(segment_native("not_a_word",3,2),[])
    def test_target_independence(self):
        a=candidate_requests(P,row(),["vadAtaH"])
        b=candidate_requests(P,row(target="not_the_target"),["vadAtaH"])
        self.assertTrue(a);self.assertEqual(a,b)
    def test_scope_prefix(self):
        self.assertEqual(candidate_requests(P,row(prefix="pra"),["vadAtaH"]),[])
    def test_scope_root(self):
        self.assertEqual(candidate_requests(P,row(root="vad"),["vadAtaH"]),[])
    def test_exact_qualified_stem(self):
        q=candidate_requests(P,row("johav",3,3,root="hvā"),[])
        self.assertTrue(q)
        self.assertFalse(candidate_requests(P,row("johav",3,3,root="other"),[]))
    def test_scope_group(self):
        self.assertEqual(candidate_requests(A,row(),["vadAtaH"]),[])
    def test_native_donor_required(self):
        self.assertEqual(candidate_requests(P,row(),[]),[])
    def test_no_authority(self):
        r=generate(Request("paca","thematic",1,1,"active"))
        self.assertIs(r["authorized"],False);self.assertIs(r["executed"],False)
        self.assertIs(r["independently_adjudicated"],False)

class AuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw,cls.alt,cls.proxy=map(load,[os.environ[k] for k in ("CERT82_RAW","CERT82_ALT","CERT82_PROXY")])
        cls.records=list(run(cls.raw,cls.alt,cls.proxy))
    def test_counts(self):
        r=summarize(self.raw,self.alt,self.proxy,self.records)
        self.assertEqual([r[k] for k in ("strict_exact","prior_combined","additional_source_stem_or_nonfinite","additional_native_segmentation_only","remaining")],[1430,1519,55,18,21])
    def test_missing_record(self):
        with self.assertRaises(ValueError):summarize(self.raw,self.alt,self.proxy,self.records[:-1])
    def test_duplicate_record(self):
        with self.assertRaises(ValueError):summarize(self.raw,self.alt,self.proxy,self.records+[self.records[0]])
    def test_no_authority_tamper(self):
        records=copy.deepcopy(self.records);records[0]["production_authorized"]=True
        with self.assertRaises(ValueError):summarize(self.raw,self.alt,self.proxy,records)
    def test_no_match_tamper(self):
        records=copy.deepcopy(self.records);records[0]["matching_lanes"]=["invented"]
        with self.assertRaises(ValueError):summarize(self.raw,self.alt,self.proxy,records)
    def test_parent_counts(self):
        self.assertEqual(len(self.raw),1613);self.assertEqual(len(self.alt),81);self.assertEqual(len(self.proxy),46)
    def test_deterministic_replay(self):
        self.assertEqual(list(run(self.raw,self.alt,self.proxy)),self.records)

if __name__=="__main__":unittest.main()
