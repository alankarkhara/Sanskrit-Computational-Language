"""Contrast tests for attaching visible names to the correct quote roles."""
import unittest

from core080.clause_interpretation_rc4 import interpret, verify_report


class TurnContextTests(unittest.TestCase):
    def turns(self, source):
        r=interpret(source)
        self.assertTrue(verify_report(r))
        self.assertFalse(r["executable_candidates"])
        self.assertFalse(r["scene_turn_review"]["executable_candidates"])
        for x in r["scene_turn_review"]["items"]:
            self.assertFalse(x["authority_inferred"] or x["verified"])
            for role in ("speaker","addressee"):
                for p in x[role]["evidence"]:
                    self.assertEqual(p["text"],source[p["start"]:p["end"]])
        return r["scene_turn_review"]["items"]

    def label(self,turn,key):
        return (turn[key]["label"] or {}).get("text")

    def test_direct_interruption_distinguishes_actor_from_interrupted(self):
        a,=self.turns('Danika cut Marcel short with: "I believe you."')
        self.assertEqual(self.label(a,"speaker"),"Danika")
        self.assertEqual(self.label(a,"addressee"),"Marcel")
        self.assertIn("overt_interruption",a["contextual_links"])
        a,=self.turns('Danika interrupted him with: "I believe you."')
        self.assertEqual(self.label(a,"speaker"),"Danika")
        self.assertIsNone(self.label(a,"addressee"))

    def test_possessive_voice_uses_same_person_only(self):
        a,=self.turns('At the last minute Maya opened her own door, and her voice said: "I want to see you, Mr. Beck, please."')
        self.assertEqual(self.label(a,"speaker"),"Maya")
        self.assertEqual(self.label(a,"addressee"),"Mr. Beck")
        self.assertIn("possessive_voice_link",a["contextual_links"])
        for text in ('Maya opened his own door, and her voice said: "I want to see you."',
                     'Maya opened her own door, and Rina’s voice said: "I want to see you."',
                     'Maya opened her own door, and the radio spoke: "I want to see you."'):
            with self.subTest(text=text):
                self.assertFalse(any(self.label(t,"speaker")=="Maya" for t in self.turns(text)))

    def test_named_subject_can_control_coordinated_speech(self):
        a,=self.turns('Ms. Dean turned toward the window, and said with great politeness, "Really, sir?"')
        self.assertEqual(self.label(a,"speaker"),"Ms. Dean")
        self.assertIn("shared_actor_reporting",a["contextual_links"])

    def test_named_topic_meets_distinct_recipient(self):
        a,=self.turns('Excellent Nisha! She had met Raj by chance at the bookshop, asked, "Why did you leave?"')
        self.assertEqual(self.label(a,"speaker"),"Nisha")
        self.assertEqual(self.label(a,"addressee"),"Raj")
        self.assertEqual(a["speaker"]["state"],"contextual_candidate")
        self.assertIn("named_topic_and_meeting",a["contextual_links"])

    def test_no_binding_from_competing_cues_or_scene_break(self):
        for source in ('Excellent Nisha!\n\nShe met Raj at the bookshop, asked, "Why did you leave?"',
                       'Excellent Nisha! She met Raj at the bookshop, asked, "Why did you leave?" Leena replied.',
                       '"Excellent Nisha!" She met Raj at the bookshop, asked, "Why did you leave?"'):
            with self.subTest(source=source):
                self.assertFalse(any(self.label(a,"speaker")=="Nisha" for a in self.turns(source)))

    def test_bystander_not_automatically_recipient(self):
        a,=self.turns('Nisha stepped inside with Raj and asked, "Why did you leave?"')
        self.assertIsNone(self.label(a,"addressee"))

    def test_adjacent_reciprocal_honorific_not_alternation_alone(self):
        good=('Ms. Dean turned to the window, and said with great politeness, "Really, sir?"'
              '\n\n"I spoke to you this morning, ma’am," said Dan.')
        _,a=self.turns(good)
        self.assertEqual(self.label(a,"addressee"),"Ms. Dean")
        self.assertIn("reciprocal_honorific",a["contextual_links"])
        for source in (good.replace("ma’am","sir"), good.replace("Really, sir?","Really?"),
                       good.replace("\n\n","\n\nClara stepped inside.\n\n"),
                       good.replace("\n\n","\n\nCHAPTER II\n\n")):
            with self.subTest(source=source):
                self.assertIsNone(self.label(self.turns(source)[-1],"addressee"))
