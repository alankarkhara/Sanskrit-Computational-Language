from copy import deepcopy
import unittest

from core080.clause_interpretation_rc4 import interpret as english, verify_report as verify_english
from core080.paragraph_rc4 import rule
from grammar.voice_person_rc4 import compare, interpret, verify_report

class VoicePersonRC4(unittest.TestCase):
    def single(self,s,**context):
        r=interpret(s,**context)
        self.assertTrue(verify_report(r))
        self.assertEqual(r["state"],"review_only")
        self.assertFalse(r["executable_candidates"])
        only,=r["readings"]
        self.assertFalse(only["authority_inferred"])
        return only

    def test_active_passive_reordering_preserves_role_tuple(self):
        for a,b,person,thing in (
            ("rāmaḥ pustakaṃ paṭhati","pustakaṃ rāmeṇa paṭhyate","rāma","pustaka"),
            ("sītā patrāṇi likhati","sītayā patrāṇi likhyante","sītā","patra"),
            ("phalaṃ bālaḥ pacati","pacyate bālena phalaṃ","bāla","phala"),
            ("bālaḥ pustake paṭhati","bālena pustake paṭhyete","bāla","pustaka"),
        ):
            with self.subTest(passive=b):
                p=self.single(b)
                self.assertEqual(p["kartā"]["vibhakti"],"tṛtīyā")
                self.assertEqual(p["karma"]["vibhakti"],"prathamā")
                c=compare(interpret(a),interpret(b))
                self.assertEqual([(x["kartā"],x["karma"]) for x in c["matches"]],[(person,thing)])
                self.assertFalse(c["identity_verified"])

    def test_unknown_agent_does_not_equal_named_actor(self):
        p=self.single("pustakaṃ paṭhyate")
        self.assertTrue(p["agent_unknown"])
        self.assertIsNone(p["kartā"])
        self.assertFalse(compare(interpret("rāmaḥ pustakaṃ paṭhati"),
                                 interpret("pustakaṃ paṭhyate"))["role_tuple_matches"])

    def test_person_endings_all_three_numbers(self):
        for s,n in (
            ("ahaṃ pustakaṃ paṭhāmi","ekavacana"),("āvām pustakaṃ paṭhāvaḥ","dvivacana"),
            ("vayam pustakaṃ paṭhāmaḥ","bahuvacana"),("patraṃ likhāmi","ekavacana"),
            ("annaṃ pacāmaḥ","bahuvacana"),
        ):
            with self.subTest(clause=s):
                r=self.single(s,quoted=True,speaker="Sita")
                self.assertEqual(r["verb"]["puruṣa"],"uttama")
                self.assertEqual(r["verb"]["vacana"],n)
                self.assertEqual(r["verb"]["person_witness"]["sutra"],"1.4.107")
                self.assertEqual(r["speaker_binding"]["speaker_candidate"],"Sita")
                self.assertEqual(r["speaker_binding"]["remaining_members_unknown"],n!="ekavacana")
                self.assertFalse(r["speaker_binding"]["identity_verified"])

    def test_wrong_agreement_and_unsupported_middle_abstain(self):
        for words in ("rāmaḥ pustakāni paṭhyate","pustakāni rāmeṇa paṭhyate",
                      "vayam pustakaṃ paṭhāmi","ahaṃ pustakaṃ paṭhati","tvam pustakaṃ paṭhāmi",
                      "pustakaṃ lekhanena paṭhyate","rāmeṇa sītayā paṭhyate",
                      "rāmaḥ pustakaṃ parīkṣate"):
            with self.subTest(clause=words), self.assertRaises(ValueError):interpret(words)

    def test_no_scope_does_not_assign_first_person(self):
        self.assertEqual(self.single("pustakaṃ paṭhāmi")["speaker_binding"]["state"],"unresolved_narrator")
        self.assertEqual(self.single("pustakaṃ paṭhāmi",quoted=True)["speaker_binding"]["state"],"unresolved_quote")

    def test_changed_actor_does_not_match(self):
        self.assertFalse(compare(interpret("rāmaḥ pustakaṃ paṭhati"),
                                 interpret("pustakaṃ sītayā paṭhyate"))["role_tuple_matches"])

    def test_witness_replay_rejects_mutation(self):
        r=interpret("rāmeṇa pustakaṃ paṭhyate")
        bad=deepcopy(r);bad["readings"][0]["kartā"]=None
        self.assertFalse(verify_report(bad))
        with self.assertRaises(ValueError):compare(r,bad)

    def test_scl_binding_logic_native(self):
        for q in (True,False):
            self.assertTrue(rule("first_person_reference",quoted=q,scope_explicit=True,
                                speaker_count=1,singular=True)=="speaker_candidate")
            for n in (0,2,3):
                self.assertEqual(rule("first_person_reference",quoted=q,scope_explicit=True,
                                    speaker_count=n,singular=True),"unresolved")

    def test_english_switches_first_person_by_quote_boundary(self):
        r=english('Mira said: “I read the book.” I slept.')
        self.assertTrue(verify_english(r))
        a,b=[x for n in r["clause_hypotheses"] for x in n["person_references"]]
        self.assertEqual(a["speaker_candidate"]["text"],"Mira")
        self.assertEqual(b["state"],"unresolved_narrator")
        self.assertFalse(r["executable_candidates"])

    def test_english_missing_competing_nested_and_incomplete_tags(self):
        for src in ('“I read it.”','He said: “I read it.”','Mira said: “I read it.',
                    'Mira said: “I read it,” Alan said.','Mira said: “I cited ‘we pray’.”'):
            with self.subTest(text=src):
                r=english(src)
                an=[x for n in r["clause_hypotheses"] for x in n["person_references"]]
                self.assertTrue(an)
                self.assertTrue(all(x["speaker_candidate"] is None for x in an))

    def test_adjacent_postposed_tag_and_plural(self):
        for s,target,state in (('“I read it,” Mira said.',"Mira","speaker_candidate"),
                               ('Mira said: “We read it.”',"Mira","speaker_with_unknown_group")):
            r=english(s)
            x,=[x for n in r["clause_hypotheses"] for x in n["person_references"]]
            self.assertEqual((x["speaker_candidate"]["text"],x["state"]),(target,state))
            self.assertFalse(x["identity_verified"])

if __name__=="__main__":unittest.main()
