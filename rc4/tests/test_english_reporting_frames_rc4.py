"""Positive and contrast controls for compositional named dialogue cues."""
import unittest
from core080.clause_interpretation_rc4 import interpret, verify_report


class ReportingFrameTests(unittest.TestCase):
    def turn(self,source):
        r=interpret(source)
        self.assertTrue(verify_report(r))
        self.assertFalse(r["scene_turn_review"]["executable_candidates"])
        self.assertFalse(r["executable_candidates"])
        return r["scene_turn_review"]["items"]

    def test_fronted_clause_does_not_supply_the_speaker(self):
        t,=self.turn('When Lisa had left, Remy said, "Could you stay, Rina?"')
        self.assertEqual(t["speaker"]["label"]["text"],"Remy")
        self.assertEqual(t["addressee"]["label"]["text"],"Rina")

    def test_coordinate_report_handles_negation_in_earlier_clause(self):
        t,=self.turn('The doors were open, the bell had not rung, and Mateo still shouted like a\nguard, "I am here!"')
        self.assertEqual(t["speaker"]["label"]["text"],"Mateo")

    def test_named_comparative_reporting_subject(self):
        t,=self.turn('She changed the subject, as did Dr. Bell, saying quietly: "I heard you."')
        self.assertEqual(t["speaker"]["label"]["text"],"Dr. Bell")
        self.assertIsNone(t["addressee"]["label"])

    def test_sentence_final_vocative_and_explicit_topic(self):
        t,=self.turn('Salma stood waiting patiently. Then she asked:\n\n"Can you meet me later, Isabel?"')
        self.assertEqual(t["speaker"]["label"]["text"],"Salma")
        self.assertEqual(t["speaker"]["state"],"contextual_candidate")
        self.assertEqual(t["addressee"]["label"]["text"],"Isabel")

    def test_earlier_object_of_activity_is_not_unique_speaker_evidence(self):
        for source in ('Salma stood near Marta. Then she asked: "Can you wait?"',
                       'Salma stood patiently.\n\nThen she asked: "Can you wait?"'):
            with self.subTest(source=source):
                t,=self.turn(source)
                self.assertIsNone(t["speaker"]["label"])

    def test_terminal_name_in_a_list_is_not_vocative(self):
        for source in ('"Could you send that to London, Paris?" Remy asked.',
                       '"Do you see any birds, including Robin?" Remy asked.'):
            with self.subTest(source=source):
                t,=self.turn(source)
                self.assertIsNone(t["addressee"]["label"])

    def test_conflicting_tags_are_not_overridden_by_reporting_frame(self):
        t,=self.turn('After Leah had left, Mateo shouted, "I am staying," Nora added.')
        self.assertEqual(t["speaker"]["state"],"ambiguous")
        self.assertIsNone(t["speaker"]["label"])
