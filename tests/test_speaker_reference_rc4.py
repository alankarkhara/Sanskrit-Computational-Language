"""Cross-sentence speaker candidates, contrast cases, and authority boundary."""
import unittest
from core080.clause_interpretation_rc4 import interpret, verify_report


class SpeakerReferenceTests(unittest.TestCase):
    def candidates(self, source):
        r = interpret(source)
        self.assertTrue(verify_report(r))
        self.assertFalse(r["executable_candidates"])
        section = r["speaker_reference_review"]
        self.assertFalse(section["executable_candidates"])
        for item in section["items"]:
            self.assertFalse(item["verified"])
            self.assertFalse(item["authority_inferred"])
            for z in [item["speaker"], item["quoted_subject"], item["speech_scope"], *item["evidence"]]:
                self.assertEqual(source[z["start"]:z["end"]], z["text"])
        return r,section["items"]

    def test_posture_gives_candidate_but_no_explicit_identity(self):
        source = 'Elena waited silently. It is hard to wait. With her hand on Moe, she paused for a while and whispered, "I am ready."'
        r, (x,) = self.candidates(source)
        self.assertEqual((x["speaker"]["text"], x["quoted_subject"]["text"]), ("Elena", "she"))
        refs = [p for n in r["clause_hypotheses"] for p in n["person_references"]]
        self.assertTrue(refs)
        self.assertTrue(all(p["speaker_candidate"] is None for p in refs))

    def test_posture_stays_unresolved_with_unlicensed_topic_changes(self):
        sources = (
            'Elena waited quietly. With her hand on Elena, she paused and said, "Go."',
            'Elena waited beside Maria. With her hand on Moe, she paused and said, "Go."',
            'Elena waited quietly.\n\nWith her hand on Moe, she paused and said, "Go."',
            'Elena waited quietly. With his hand on Moe, she paused and said, "Go."',
            'Elena waited quietly. "Go!" she replied.',
            'Elena waited quietly. With her hand on Moe, she paused and said, "I think so," Amira added.',
        )
        for source in sources:
            with self.subTest(source=source):
                self.assertFalse(self.candidates(source)[1])

    def test_explicit_apposition_can_ground_description(self):
        _,(x,) = self.candidates('Farah, the station attendant, waited quietly. "Go!" whispered the station attendant.')
        self.assertEqual(x["speaker"]["text"], "Farah")
        self.assertEqual(x["rule"], "explicit_descriptive_apposition")

    def test_competing_descriptive_aliases_and_quote_tokens_abstain(self):
        for source in (
            'Farah, the station attendant, was present. Nora, the station attendant, approached. "Move!" whispered the station attendant.',
            '"Farah, the station attendant, was there."\n\n"Move!" whispered the station attendant.',
        ):
            with self.subTest(source=source):
                self.assertFalse(self.candidates(source)[1])

    def test_named_vocative_is_candidate_for_reciprocal_reply_only(self):
        _,(x,) = self.candidates('"Mrs. Dawson!" whispered Alex.\n\n"Sir!" replied the older woman.')
        self.assertEqual(x["speaker"]["text"], "Dawson")
        self.assertEqual(x["speech_scope"]["text"], "Sir!")

    def test_reciprocal_rule_needs_visible_pairing(self):
        for source in (
            '"Mrs. Dawson!" whispered Alex.\n\n"Hello!" replied the older woman.',
            '"Mrs. Dawson!" whispered Alex. Pat arrived.\n\n"Sir!" replied the older woman.',
            '"Mrs. Dawson!" whispered Alex.\n\n"Sir!" replied the older man.',
            '"Mrs. Dawson!" whispered Alex.\n\n"Madam!" replied the older woman.',
            '"Mrs. Dawson!" whispered Alex. "Sir!" replied the older woman.',
            '"Mrs. Dawson!" whispered she.\n\n"Sir!" replied the older woman.',
        ):
            with self.subTest(source=source):
                self.assertFalse(self.candidates(source)[1])
