"""Quote-boundary and provenance controls for bounded contextual review."""
import unittest
from core080.clause_interpretation_rc4 import interpret, verify_report


class QuoteContextTests(unittest.TestCase):
    def report(self, text):
        r=interpret(text)
        self.assertTrue(verify_report(r))
        self.assertFalse(r["executable_candidates"])
        self.assertFalse(r["speaker_reference_review"]["executable_candidates"])
        for x in r["speaker_reference_review"]["items"]:
            self.assertFalse(x["authority_inferred"] or x["verified"])
        return r

    def candidates(self, text):
        return self.report(text)["speaker_reference_review"]["items"]

    def test_spaced_clitics_do_not_capture_the_enclosing_quote(self):
        text = '“I  ’ll stay,” Rosa said. "You \'re welcome," Milo replied.'
        r = self.report(text)
        self.assertEqual([q["source_span"]["text"] for q in r["quotes"]],
                         ['“I  ’ll stay,”', '"You \'re welcome,"'])
        self.assertTrue(all(q["complete"] for q in r["quotes"]))
        self.assertEqual([a["speaker"]["text"] for n in r["clause_hypotheses"]
                          for a in n["attributions"]], ["Rosa","Milo"])

    def test_soft_wrap_not_a_dialogue_boundary(self):
        text = '''"I think you\n'll stay," said Rosa. "Fine," said Ben.'''
        r = self.report(text)
        self.assertEqual(len(r["quotes"]), 2)
        self.assertTrue(all(q["complete"] for q in r["quotes"]))
        self.assertEqual(r["quotes"][0]["source_span"]["text"], '''"I think you\n'll stay,"''')
        untouched = self.report("It is something you.\n\n'll' appears.")
        self.assertEqual(untouched["quotes"][0]["source_span"]["text"], "'ll'")

    def test_nested_quoted_letter_and_unclosed_quote(self):
        text = '''"It is 's' here," said Rosalie. "Keep going'''
        r=self.report(text)
        self.assertEqual([q["complete"] for q in r["quotes"]],[True,False])
        self.assertEqual(r["issues"][0]["code"],"quote_continues_beyond_excerpt")
        a = next(a for n in r["clause_hypotheses"] for a in n["attributions"])
        self.assertFalse(a["direct_scope_complete"])

    def test_interrupted_quote_keeps_local_descriptive_role(self):
        r=self.report('"I see," said the guide, making a note; "the south trail."')
        att=next(a for n in r["clause_hypotheses"] for a in n["attributions"])
        self.assertEqual(att["speaker_candidates"][0]["text"],"the guide")
        self.assertIsNone(att["speaker"])
        self.assertFalse(r["speaker_reference_review"]["items"])

    def test_adjacent_contrast_supplies_candidate_not_assertion(self):
        a,=self.candidates('Nora waved and stood to go. Elias did not stand.\n\n"Stay," he said.')
        self.assertEqual(a["speaker"]["text"],"Elias")
        self.assertEqual(a["rule"],"adjacent_contrast_topic")

    def test_topic_switch_and_unmatched_contrast_abstain(self):
        for t in ('Nora stood to go. Elias did not stand. A man watched.\n\n"Stay," he said.',
                  'Nora stood beside Carl. Elias did not stand.\n\n"Stay," he said.',
                  'Nora did not stand. Elias did not stand.\n\n"Stay," he said.',
                  'Nora stood to go. Elias did not leave.\n\n"Stay," he said.'):
            with self.subTest(text=t):self.assertFalse(self.candidates(t))

    def test_reported_fragment_retains_label_without_direct_speech(self):
        r=self.report('The Captain declared to us that there were circumstances which obliged her to "leave at dawn".')
        a,=r["speaker_reference_review"]["items"]
        self.assertEqual(a["speaker"]["text"],"The Captain")
        self.assertEqual(a["attribution"],"reported_source")
        self.assertIsNone(a["quoted_subject"])
        self.assertFalse(any(n["attributions"] for n in r["clause_hypotheses"]))

    def test_quoted_third_party_and_anonymous_report_not_promoted(self):
        for t in (
                'The Captain said that Maria had written words that obliged her to "leave at dawn".',
                'She admitted to us that several incidents forced her to "leave at dawn".',
                'The Captain declared to us that the storm obliged her to "Leave at dawn!"',
                'The Captain declared that the words obliged her to "leave tomorrow", Mia said.'):
            with self.subTest(text=t):self.assertFalse(self.candidates(t))

    def test_preceding_self_identification_resolves_narrator_candidate(self):
        a,=self.candidates('My name is Usha Rao.\n\nI entered the room.\n\n"What should we do?" I asked.')
        self.assertEqual(a["speaker"]["text"],"Usha Rao")
        self.assertEqual(a["rule"],"explicit_narrator_self_identification")

    def test_context_not_borrowed_across_scene_or_from_quoted_claim(self):
        for t in ('"My name is Usha Rao," she said.\n\n"What should we do?" I asked.',
                  'My name is Usha Rao.\n\nCHAPTER IV\n\n"What should we do?" I asked.',
                  'My name is Usha Rao. My name is Farah.\n\n"What should we do?" I asked.',
                  '"What should we do?" I asked. My name is Usha Rao.'):
            with self.subTest(text=t):self.assertFalse(self.candidates(t))
