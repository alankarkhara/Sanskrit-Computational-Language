"""Contrast controls for bounded RC4 speaker and discourse extensions."""
import unittest

from core080.clause_interpretation_rc4 import interpret, verify_report


class EnglishSpeechDiscourseTests(unittest.TestCase):
    def review(self, source):
        report = interpret(source)
        self.assertTrue(verify_report(report))
        self.assertEqual(report["executable_candidates"], [])
        for item in report["relation_review"]["items"]:
            self.assertFalse(item["authority_inferred"])
            self.assertFalse(item["verified"])
        return report

    def quote(self, source, target):
        report = self.review(source)
        return next(x for x in report["clause_hypotheses"]
                    if x["context"] == "quoted_data" and x["source_span"]["text"] == target)

    def test_fronted_relative_subject_and_wrapped_reporting_verb(self):
        r = self.quote('And then Nadia, who had been watching Eli, managed to say\nvery softly:\n\n"Wait!"', "Wait!")
        self.assertEqual(r["attributions"][0]["speaker"]["text"], "Nadia")

    def test_inverted_and_direct_manner(self):
        for tag, name in (("whispered Imani cautiously.", "Imani"),
                          ("Imani murmured softly.", "Imani"),
                          ("Milo cried, as though the rain had stopped.", "Milo")):
            with self.subTest(tag=tag):
                x, = self.quote('"Stay!" '+tag, "Stay!")["attributions"]
                self.assertEqual(x["speaker"]["text"], name)

    def test_reporting_tag_does_not_leap_paragraphs(self):
        r = self.quote('"Stay!"\n\nOmar exclaimed.', "Stay!")
        self.assertFalse(r["attributions"])

    def test_past_reporting_clause_does_not_attach_to_next_quote(self):
        r = self.quote('"Stay!" Zara whispered.\n"Absolutely not."', "Absolutely not.")
        self.assertFalse(r["attributions"])

    def test_pronoun_and_description_prompt_without_guessing_names(self):
        for source, expected in (
                ('Maia looked at Lena. With one hand on the railing, she hesitated, and whispered, "Wait!"', "pronoun"),
                ('"Wait!" whispered the younger observer.', "description")):
            with self.subTest(expected=expected):
                r = self.quote(source, "Wait!")
                self.assertTrue(any(expected in s for s in r["questions"]))
                self.assertFalse(any(x["speaker"] and x["speaker"]["text"] in {"Maia", "Lena"}
                                     for x in r["attributions"]))

    def test_vocative_is_not_the_speaker(self):
        r = self.quote('"Dr. Lee!" whispered the visitor.', "Dr. Lee!")
        x, = r["attributions"]
        self.assertIsNone(x["speaker"])
        self.assertEqual(x["speaker_candidates"][0]["text"], "the visitor")

    def test_finite_exception_keeps_both_spans(self):
        r = self.review("The lights are on, except that the hall is dark.")
        x, = r["relation_review"]["items"]
        self.assertEqual(x["kind"], "explicit_exception")
        self.assertEqual(x["base"]["text"], "The lights are on")
        self.assertEqual(x["exception"]["text"], "the hall is dark")

    def test_no_false_exception(self):
        for source in ('The classrooms are open, except the lab.',
                       'There is no money here, except that which the visitors left.',
                       'It works, because there is no heat, except that the boiler is warm.',
                       '"The classrooms are open, except that the lab is closed."',
                       'If the classrooms are open, except that the lab is closed.',
                       'The director said that classrooms are open, except that the lab is closed.',
                       'The classrooms are open, except that the lab is closed?'):
            with self.subTest(source=source):
                self.assertFalse(any(x["kind"]=="explicit_exception"
                                     for x in self.review(source)["relation_review"]["items"]))

    def test_parallel_alternation_preserves_scope_without_xor(self):
        for source in ('They repair the equipment, whether testing the motor or replacing the belt.',
                       'They repair the “equipment,” whether in the form of testing the motor or replacing the belt.'):
            with self.subTest(source=source):
                r, = self.review(source)["relation_review"]["items"]
                self.assertEqual(r["kind"], "explicit_alternation")
                self.assertEqual([x["text"] for x in r["alternatives"]],
                                 ["in the form of testing the motor" if "in the form of" in source
                                  else "testing the motor", "replacing the belt"])
                self.assertEqual(r["exclusivity"], "unspecified")

    def test_alternation_does_not_flatten_questions_negation_or_multiway(self):
        for source in ('They wondered whether testing the motor or replacing the belt was enough.',
                       'They asked, whether testing the motor or replacing the belt?',
                       'They consider the choice, whether or not to replace a belt.',
                       'Choose, whether testing the motor or replacing the belt or tightening it.',
                       '"Stop now,"\n\nwhether testing the motor or replacing the belt.',
                       'They consider the choice, whether testing the motor or the belt.'):
            with self.subTest(source=source):
                self.assertFalse(any(x["kind"]=="explicit_alternation"
                                     for x in self.review(source)["relation_review"]["items"]))
