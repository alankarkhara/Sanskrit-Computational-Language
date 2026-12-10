"""Evidence recovery from ordinary and interrupted speech tags."""
import unittest

from core080.english_attribution_links_rc4 import review_links


class QuoteRoleAnchorTests(unittest.TestCase):
    def report(self,t,q=None):
        a=t.index('"') if q is None else t.index(q)
        b=t.index('"',a+1)+1 if q is None else a+len(q)
        x=review_links(t,(a,b),(0,len(t)))
        self.assertFalse(x["authority_inferred"] or x["executable_candidates"])
        return x["roles"]

    def test_inverted_reporting_with_manner_is_not_lost(self):
        for t in ('"Do come!" said Lena, in a coaxing tone, and she took a seat.',
                  '"Do come," said Lena, very warmly.',
                  '"Do come!" Lena replied with a tender sigh, as she took a seat.'):
            with self.subTest(text=t):
                r=self.report(t)
                self.assertEqual((r["speaker"]["label"] or {}).get("text"),"Lena")

    def test_hypothetical_and_distant_reporting_not_an_anchor(self):
        for t in ('"Do come!" She might have said Lena was kind.',
                  '"Do come!"\n\nSaid Lena to Ada.',
                  '"Do come!" If Lena said something, Ada left.'):
            with self.subTest(text=t):self.assertIsNone(self.report(t)["speaker"]["label"])

    def test_temporal_reporting_subject_not_person_in_first_clause(self):
        r=self.report('No sooner had Maya gone, than Tessa exclaimed,\n\n"Oh, what a day!"')
        self.assertEqual(r["speaker"]["label"]["text"],"Tessa")

    def test_continuation_keeps_pronoun_without_guessing_identity(self):
        q='"You must remember this."'
        r=self.report('"I can explain," Rina said.\n\nShe paused, and then, with a sigh, went on.\n\n'+q,q)
        s=r["speaker"]
        self.assertEqual(s["state"],"unresolved_identity")
        self.assertEqual([x["text"] for x in s["role_mentions"]],["She"])

    def test_vocative_in_question_resolves_only_the_addressee(self):
        r=self.report('"It matters very much. Elise, have you considered that?"')
        self.assertEqual(r["addressee"]["label"]["text"],"Elise")
        self.assertIsNone(r["speaker"]["label"])

    def test_reflexive_mention_detected_without_filling_name(self):
        r=self.report('Then, saying to herself "It will work," she went upstairs.')
        self.assertEqual([m["text"] for m in r["addressee"]["role_mentions"]],["herself"])
        self.assertIsNone(r["addressee"]["label"])
